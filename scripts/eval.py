#!/usr/bin/env python3
"""Evaluation script for UPIParse.

Scores a model (or regex baseline) against the hand-built test set.
Deterministic: greedy decoding, fixed seed, pinned library versions.

Usage:
    python scripts/eval.py --predictions results/model_preds.jsonl --test data/test.jsonl
    python scripts/eval.py --predictions results/regex_results.jsonl --test data/test.jsonl

Outputs:
    - results/results.json   (machine-readable)
    - results/results.md     (paste into model card)
"""

import argparse
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import jsonschema

from validate_schema import load_schema

SEED = 42
N_BOOTSTRAP = 1000
_SCHEMA = load_schema()
_VALIDATOR = jsonschema.Draft7Validator(_SCHEMA)

RESULT_CLASSES = ["parsed", "not_transaction", "uncertain"]
PARSED_FIELDS = ["txn_type", "amount", "currency", "channel", "account_last4", "date", "reference_id", "balance_after"]
STRING_MATCH_FIELDS = {"counterparty"}  # Uses token-F1 instead of exact match


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def load_jsonl(path: Path) -> list[dict]:
    rows = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def tokenize(s: str | None) -> list[str]:
    if not s:
        return []
    return s.lower().split()


def token_f1(pred_str: str | None, gold_str: str | None) -> float:
    pred_tokens = tokenize(pred_str)
    gold_tokens = tokenize(gold_str)
    if not pred_tokens and not gold_tokens:
        return 1.0
    if not pred_tokens or not gold_tokens:
        return 0.0
    common = Counter(pred_tokens) & Counter(gold_tokens)
    num_common = sum(common.values())
    if num_common == 0:
        return 0.0
    precision = num_common / len(pred_tokens)
    recall = num_common / len(gold_tokens)
    return 2 * precision * recall / (precision + recall)


_VALID_CACHE: dict[int, bool] = {}


def is_valid_json_output(output: dict) -> bool:
    oid = id(output)
    if oid not in _VALID_CACHE:
        _VALID_CACHE[oid] = isinstance(output, dict) and _VALIDATOR.is_valid(output)
    return _VALID_CACHE[oid]


def fields_match(pred: dict, gold: dict) -> dict[str, bool]:
    """Return per-field match status for parsed results."""
    matches = {}
    for field in PARSED_FIELDS:
        p = pred.get(field)
        g = gold.get(field)
        if field == "amount" or field == "balance_after":
            if p is None and g is None:
                matches[field] = True
            elif p is None or g is None:
                matches[field] = False
            else:
                matches[field] = abs(float(p) - float(g)) < 0.01
        else:
            matches[field] = (p == g)

    # counterparty uses token-F1
    matches["counterparty"] = token_f1(pred.get("counterparty"), gold.get("counterparty")) >= 0.8

    return matches


def record_exact_match(pred: dict, gold: dict) -> bool:
    if pred.get("result") != gold.get("result"):
        return False
    if gold["result"] != "parsed":
        return True
    fm = fields_match(pred, gold)
    return all(fm.values())


# ---------------------------------------------------------------------------
# Metric computations
# ---------------------------------------------------------------------------

def compute_metrics(predictions: list[dict], golds: list[dict]) -> dict:
    """Compute all metrics. Returns a dict of metric name -> value."""
    n = len(golds)
    assert n == len(predictions), f"Length mismatch: {len(predictions)} predictions vs {n} golds"

    metrics = {}

    # JSON validity
    valid = sum(1 for p in predictions if is_valid_json_output(p))
    metrics["json_validity"] = valid / n if n else 0

    # Result-class confusion
    class_tp = defaultdict(int)
    class_fp = defaultdict(int)
    class_fn = defaultdict(int)

    for p, g in zip(predictions, golds):
        pc = p.get("result", "")
        gc = g.get("result", "")
        if pc == gc:
            class_tp[gc] += 1
        else:
            class_fp[pc] += 1
            class_fn[gc] += 1

    # Macro-F1 for result classes
    f1s = []
    for cls in RESULT_CLASSES:
        tp = class_tp[cls]
        fp = class_fp.get(cls, 0)
        fn = class_fn.get(cls, 0)
        prec = tp / (tp + fp) if (tp + fp) else 0
        rec = tp / (tp + fn) if (tp + fn) else 0
        f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0
        f1s.append(f1)
        metrics[f"f1_{cls}"] = f1
    metrics["macro_f1_result_class"] = sum(f1s) / len(f1s) if f1s else 0

    # Record exact match
    exact = sum(1 for p, g in zip(predictions, golds) if record_exact_match(p, g))
    metrics["record_exact_match"] = exact / n if n else 0

    # Per-field accuracy (parsed rows only)
    parsed_pairs = [(p, g) for p, g in zip(predictions, golds)
                    if g.get("result") == "parsed" and p.get("result") == "parsed"]
    if parsed_pairs:
        field_correct = defaultdict(int)
        for p, g in parsed_pairs:
            fm = fields_match(p, g)
            for field, ok in fm.items():
                if ok:
                    field_correct[field] += 1
        for field in list(PARSED_FIELDS) + ["counterparty"]:
            metrics[f"field_acc_{field}"] = field_correct[field] / len(parsed_pairs)

    # Abstention precision and coverage
    uncertain_preds = [(p, g) for p, g in zip(predictions, golds) if p.get("result") == "uncertain"]
    uncertain_golds = [(p, g) for p, g in zip(predictions, golds) if g.get("result") == "uncertain"]

    if uncertain_preds:
        abstain_prec = sum(1 for p, g in uncertain_preds if g.get("result") == "uncertain") / len(uncertain_preds)
        metrics["abstention_precision"] = abstain_prec
    else:
        metrics["abstention_precision"] = None

    if uncertain_golds:
        abstain_cov = sum(1 for p, g in uncertain_golds if p.get("result") == "uncertain") / len(uncertain_golds)
        metrics["abstention_coverage"] = abstain_cov
    else:
        metrics["abstention_coverage"] = None

    # Wrong-but-confident rate (critical fields: result class, txn_type, amount) & any-field error rate (parsed outputs)
    parsed_preds = [(p, g) for p, g in zip(predictions, golds) if p.get("result") == "parsed"]
    if parsed_preds:
        wrong_confident = 0
        any_field_wrong = 0
        for p, g in parsed_preds:
            if not record_exact_match(p, g):
                any_field_wrong += 1
            if g.get("result") != "parsed":
                wrong_confident += 1
            else:
                p_amt = p.get("amount")
                g_amt = g.get("amount")
                p_type = p.get("txn_type")
                g_type = g.get("txn_type")
                if p_type != g_type:
                    wrong_confident += 1
                elif p_amt is not None and g_amt is not None and abs(float(p_amt) - float(g_amt)) >= 0.01:
                    wrong_confident += 1
        metrics["parsed_pred_count"] = len(parsed_preds)
        metrics["wrong_but_confident_count"] = wrong_confident
        metrics["wrong_but_confident_rate"] = wrong_confident / len(parsed_preds)
        metrics["wrong_but_confident_rate_all"] = wrong_confident / n if n else 0.0
        metrics["any_field_error_count_parsed"] = any_field_wrong
        metrics["any_field_error_rate_parsed"] = any_field_wrong / len(parsed_preds)
    else:
        metrics["parsed_pred_count"] = 0
        metrics["wrong_but_confident_count"] = 0
        metrics["wrong_but_confident_rate"] = None
        metrics["wrong_but_confident_rate_all"] = 0.0
        metrics["any_field_error_count_parsed"] = 0
        metrics["any_field_error_rate_parsed"] = None

    return metrics


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    """Wilson score 95% CI for a binomial proportion (non-zero upper bound when k=0)."""
    if n == 0:
        return 0.0, 0.0
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = (z * ((p * (1.0 - p) + z * z / (4.0 * n)) / n) ** 0.5) / denom
    return max(0.0, center - half), min(1.0, center + half)


def bootstrap_ci(predictions: list[dict], golds: list[dict], metric_fn, alpha: float = 0.05) -> tuple[float, float]:
    """Bootstrap 95% confidence interval for a metric."""
    rng = random.Random(SEED)
    n = len(golds)
    scores = []
    for _ in range(N_BOOTSTRAP):
        indices = [rng.randint(0, n - 1) for _ in range(n)]
        p_sample = [predictions[i] for i in indices]
        g_sample = [golds[i] for i in indices]
        s = metric_fn(p_sample, g_sample)
        scores.append(s)
    scores.sort()
    lo = scores[int(alpha / 2 * N_BOOTSTRAP)]
    hi = scores[int((1 - alpha / 2) * N_BOOTSTRAP)]
    return lo, hi


def paired_vs_baseline(predictions: list[dict], baseline_preds: list[dict], golds: list[dict], alpha: float = 0.05) -> dict:
    """Paired bootstrap CI for EM delta and exact two-sided McNemar test."""
    assert len(baseline_preds) == len(golds), "Baseline length mismatch"
    m_ok = [1 if record_exact_match(p, g) else 0 for p, g in zip(predictions, golds)]
    b_ok = [1 if record_exact_match(p, g) else 0 for p, g in zip(baseline_preds, golds)]
    n = len(golds)
    delta = (sum(m_ok) - sum(b_ok)) / n if n else 0.0

    rng = random.Random(SEED)
    deltas = []
    for _ in range(N_BOOTSTRAP):
        idxs = [rng.randint(0, n - 1) for _ in range(n)]
        deltas.append(sum(m_ok[i] - b_ok[i] for i in idxs) / n)
    deltas.sort()
    ci_lo = deltas[int(alpha / 2 * N_BOOTSTRAP)]
    ci_hi = deltas[int((1 - alpha / 2) * N_BOOTSTRAP)]

    # Discordant pairs: b = model right & base wrong, c = model wrong & base right
    b = sum(1 for m, k in zip(m_ok, b_ok) if m == 1 and k == 0)
    c = sum(1 for m, k in zip(m_ok, b_ok) if m == 0 and k == 1)
    k_total = b + c
    if k_total == 0:
        p_val = 1.0
    else:
        tail = min(b, c)
        p_val = min(1.0, 2.0 * sum(math.comb(k_total, i) for i in range(tail + 1)) * (0.5 ** k_total))
    return {"delta_em": delta, "ci_lo": ci_lo, "ci_hi": ci_hi, "wins": b, "losses": c, "mcnemar_p": p_val}


# ---------------------------------------------------------------------------
# Sliced evaluation
# ---------------------------------------------------------------------------

def evaluate_slice(predictions: list[dict], golds: list[dict], rows: list[dict],
                   key_fn) -> dict[str, dict]:
    """Compute metrics per slice."""
    slices = defaultdict(lambda: ([], []))
    for p, g, r in zip(predictions, golds, rows):
        k = key_fn(r)
        slices[k][0].append(p)
        slices[k][1].append(g)

    results = {}
    for k, (ps, gs) in sorted(slices.items()):
        cnt = len(gs)
        results[str(k)] = {
            "count": cnt,
            "unreliable": cnt < 30,
            "metrics": compute_metrics(ps, gs),
        }
    return results


# ---------------------------------------------------------------------------
# Output formatting
# ---------------------------------------------------------------------------

def format_pct(val: float | None) -> str:
    if val is None:
        return "—"
    return f"{val * 100:.1f}%"


def generate_markdown_table(all_results: dict) -> str:
    """Generate a markdown results table for the model card."""
    lines = []
    lines.append("## Results\n")
    lines.append("| Metric | Value | 95% CI |")
    lines.append("|--------|-------|--------|")

    for name, data in all_results.items():
        metrics = data["metrics"]
        ci = data.get("ci", {})
        val = format_pct(metrics.get(name, metrics.get("record_exact_match")))

        key_metrics = [
            ("json_validity", "JSON Schema Validity"),
            ("record_exact_match", "Record Exact Match"),
            ("macro_f1_result_class", "Result-Class Macro-F1"),
            ("abstention_precision", "Abstention Precision"),
            ("wrong_but_confident_rate", "Wrong-but-Confident Rate"),
        ]
        for key, label in key_metrics:
            v = metrics.get(key)
            ci_str = ""
            if key in ci:
                lo, hi = ci[key]
                ci_str = f"[{format_pct(lo)}, {format_pct(hi)}]"
            lines.append(f"| {label} | {format_pct(v)} | {ci_str} |")
        break  # Only the first system for the main table

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Evaluate UPIParse predictions.")
    parser.add_argument("--predictions", type=Path, required=True, help="Predictions JSONL.")
    parser.add_argument("--test", type=Path, required=True, help="Test set JSONL.")
    parser.add_argument("--output-dir", type=Path, default=Path("results"), help="Output directory.")
    parser.add_argument("--system-name", type=str, default="UPIParse", help="Name for this system.")
    parser.add_argument("--baseline", type=Path, default=None, help="Optional baseline predictions JSONL for paired bootstrap + McNemar.")
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)

    test_rows = load_jsonl(args.test)
    pred_rows = load_jsonl(args.predictions)

    golds = [r.get("output", r) for r in test_rows]
    predictions = [r.get("prediction", r.get("output", r)) for r in pred_rows]
    raw_predictions = [r.get("raw_prediction", r.get("prediction", r.get("output", r))) for r in pred_rows]

    assert len(predictions) == len(golds), (
        f"Mismatch: {len(predictions)} predictions vs {len(golds)} test rows. "
        "Every test row must have a corresponding prediction."
    )

    # Compute metrics
    metrics = compute_metrics(predictions, golds)
    metrics["raw_json_validity"] = sum(1 for p in raw_predictions if is_valid_json_output(p)) / len(golds) if golds else 0.0

    paired = None
    if args.baseline:
        base_rows = load_jsonl(args.baseline)
        base_preds = [r.get("prediction", r.get("output", r)) for r in base_rows]
        paired = paired_vs_baseline(predictions, base_preds, golds)

    # Bootstrap CIs for key metrics
    ci = {}
    for key in ["record_exact_match", "macro_f1_result_class", "wrong_but_confident_rate", "wrong_but_confident_rate_all", "any_field_error_rate_parsed"]:
        def metric_fn(ps, gs, k=key):
            m = compute_metrics(ps, gs)
            v = m.get(k)
            return v if v is not None else 0.0
        ci[key] = bootstrap_ci(predictions, golds, metric_fn)

    # Slices by language, template family, class, txn_type, and gold vs template-synthetic
    slices_lang = evaluate_slice(predictions, golds, test_rows,
                                  lambda r: r.get("language", "unknown"))
    slices_seen = evaluate_slice(predictions, golds, test_rows,
                                  lambda r: "unseen" if r.get("template_family_held_out") else "seen")
    slices_class = evaluate_slice(predictions, golds, test_rows,
                                   lambda r: (r.get("output", r)).get("result", "unknown"))
    slices_txn = evaluate_slice(predictions, golds, test_rows,
                                 lambda r: (r.get("output", r)).get("txn_type") or "none")
    slices_gold = evaluate_slice(predictions, golds, test_rows,
                                  lambda r: "gold" if r.get("gold") else "template_synthetic")

    # Assemble results
    output = {
        "system": args.system_name,
        "test_size": len(golds),
        "metrics": metrics,
        "confidence_intervals": {k: {"lo": lo, "hi": hi} for k, (lo, hi) in ci.items()},
        "paired_vs_baseline": paired,
        "slices": {
            "by_language": slices_lang,
            "by_template_family": slices_seen,
            "by_class": slices_class,
            "by_txn_type": slices_txn,
            "by_gold_subset": slices_gold,
        },
    }

    # Write JSON
    json_path = args.output_dir / "results.json"
    with open(json_path, "w") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    print(f"Wrote {json_path}")

    # Write markdown table
    md_lines = []
    md_lines.append(f"# Evaluation Results: {args.system_name}\n")
    md_lines.append(f"Test set size: {len(golds)}\n")
    md_lines.append("## Key Metrics\n")
    md_lines.append("| Metric | Value | 95% CI |")
    md_lines.append("|--------|-------|--------|")

    key_metrics = [
        ("raw_json_validity", "Raw JSON Schema Validity"),
        ("json_validity", "Constrained/Final JSON Schema Validity"),
        ("record_exact_match", "Record Exact Match"),
        ("macro_f1_result_class", "Result-Class Macro-F1"),
        ("abstention_precision", "Abstention Precision"),
        ("abstention_coverage", "Abstention Coverage"),
        ("wrong_but_confident_rate", "Critical-Field Wrong-but-Confident (% of parsed)"),
        ("wrong_but_confident_rate_all", "Critical-Field Wrong-but-Confident (% of all)"),
        ("any_field_error_rate_parsed", "Any-Field Error Rate (% of parsed)"),
    ]
    for key, label in key_metrics:
        v = metrics.get(key)
        ci_str = ""
        if key in ci:
            lo, hi = ci[key]
            ci_str = f"[{format_pct(lo)}, {format_pct(hi)}]"
        md_lines.append(f"| {label} | {format_pct(v)} | {ci_str} |")

    if paired:
        md_lines.append("\n## Paired Comparison vs Baseline\n")
        md_lines.append(
            f"- **EM Delta:** {paired['delta_em']*100:+.1f}% "
            f"(95% paired bootstrap CI [{paired['ci_lo']*100:+.1f}%, {paired['ci_hi']*100:+.1f}%])\n"
            f"- **Discordant pairs (wins / losses):** {paired['wins']} / {paired['losses']}\n"
            f"- **McNemar exact two-sided p-value:** {paired['mcnemar_p']:.4g}"
        )

    md_lines.append("\n## Per-Field Accuracy (parsed rows)\n")
    md_lines.append("| Field | Accuracy |")
    md_lines.append("|-------|----------|")
    for field in list(PARSED_FIELDS) + ["counterparty"]:
        k = f"field_acc_{field}"
        v = metrics.get(k)
        md_lines.append(f"| {field} | {format_pct(v)} |")

    md_lines.append("\n## By Language\n")
    md_lines.append("| Language | n | Record Exact Match | Note |")
    md_lines.append("|----------|---|--------------------|------|")
    for lang, data in slices_lang.items():
        em = data["metrics"].get("record_exact_match")
        note = "unreliable (n<30)" if data["count"] < 30 else ""
        md_lines.append(f"| {lang} | {data['count']} | {format_pct(em)} | {note} |")

    md_lines.append("\n## Seen vs Unseen Template Families\n")
    md_lines.append("| Slice | n | Record Exact Match | Note |")
    md_lines.append("|-------|---|--------------------|------|")
    for sl, data in slices_seen.items():
        em = data["metrics"].get("record_exact_match")
        note = "unreliable (n<30)" if data["count"] < 30 else ""
        md_lines.append(f"| {sl} | {data['count']} | {format_pct(em)} | {note} |")

    md_lines.append("\n## By Result Class\n")
    md_lines.append("| Class | n | Record Exact Match | Note |")
    md_lines.append("|-------|---|--------------------|------|")
    for sl, data in slices_class.items():
        em = data["metrics"].get("record_exact_match")
        note = "unreliable (n<30)" if data["count"] < 30 else ""
        md_lines.append(f"| {sl} | {data['count']} | {format_pct(em)} | {note} |")

    md_lines.append("\n## By Transaction Type (Gold)\n")
    md_lines.append("| txn_type | n | Record Exact Match | Note |")
    md_lines.append("|----------|---|--------------------|------|")
    for sl, data in slices_txn.items():
        em = data["metrics"].get("record_exact_match")
        note = "unreliable (n<30)" if data["count"] < 30 else ""
        md_lines.append(f"| {sl} | {data['count']} | {format_pct(em)} | {note} |")

    md_lines.append("\n## Gold vs Template-Synthetic Subset\n")
    md_lines.append("| Subset | n | Record Exact Match | Note |")
    md_lines.append("|--------|---|--------------------|------|")
    for sl, data in slices_gold.items():
        em = data["metrics"].get("record_exact_match")
        note = "unreliable (n<30)" if data["count"] < 30 else ""
        md_lines.append(f"| {sl} | {data['count']} | {format_pct(em)} | {note} |")

    md_path = args.output_dir / "results.md"
    with open(md_path, "w") as f:
        f.write("\n".join(md_lines) + "\n")
    print(f"Wrote {md_path}")

    # Print summary
    print(f"\n--- {args.system_name} ---")
    for key, label in key_metrics:
        v = metrics.get(key)
        print(f"  {label}: {format_pct(v)}")


if __name__ == "__main__":
    main()
