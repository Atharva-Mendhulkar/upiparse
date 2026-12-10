#!/usr/bin/env python3
"""One-command final v2 evaluation on test_v2 (and optional private real-SMS set).

DO NOT RUN until test_v2 is finalized and v2-selection-frozen-b is tagged.
Scores v2b at all 3 frozen operating points (grounding-only, balanced, strict)
against untuned base, strong regex, Run A, and v2a with paired bootstrap CIs,
McNemar tests, source/family/language/result-class slices, and risk-coverage curve.
"""

import argparse
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eval import compute_metrics, paired_vs_baseline, record_exact_match, wilson_ci
from regex_baseline import parse_message
from risk_coverage import score_min_logprob
from validate_schema import load_schema
from verify import apply_verify

OPERATING_POINTS = [
    ("grounding-only", -99.00),
    ("balanced", -0.50),
    ("strict", -0.05),
]


def eval_slices(preds: list[dict], rows: list[dict], key_fn) -> dict:
    groups = defaultdict(list)
    for p, r in zip(preds, rows):
        groups[key_fn(r)].append((p, r["output"]))
    out = {}
    for k in sorted(groups.keys()):
        ps, gs = zip(*groups[k])
        m = compute_metrics(list(ps), list(gs))
        out[k] = {
            "n": len(ps),
            "em": m["record_exact_match"],
            "crit_wbc": m["wrong_but_confident_rate"],
            "any_err": m["any_field_error_rate_parsed"],
        }
    return out


def score_dataset(dataset_path: Path, out_dir: Path, adapter: Path, baselines: dict[str, Path]):
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = [json.loads(l) for l in open(dataset_path, encoding="utf-8") if l.strip()]
    golds = [r["output"] for r in rows]
    schema = load_schema()

    # 1. Run enum-constrained inference for v2b and all neural baselines
    preds_map = {}
    v2b_out = out_dir / "v2b_raw_preds.jsonl"
    subprocess.run([
        "python3", "scripts/eval_adapter_local.py",
        "--adapter", str(adapter), "--test", str(dataset_path), "--constrained", "--resume", "--output", str(v2b_out),
    ], check=True)
    preds_map["v2b_raw"] = [json.loads(l) for l in open(v2b_out, encoding="utf-8") if l.strip()]

    # Strong regex baseline
    rx_preds = [parse_message(r["message"], mode="strong") for r in rows]
    preds_map["strong_regex"] = [{"message": r["message"], "output": r["output"], "prediction": p} for r, p in zip(rows, rx_preds)]

    # Neural baselines (Run A, v2a, untuned base)
    for bname, badapter in baselines.items():
        bout = out_dir / f"{bname}_preds.jsonl"
        if badapter is None:
            subprocess.run(["python3", "scripts/eval_base_local.py", "--test", str(dataset_path), "--constrained", "--output", str(bout)], check=True)
        else:
            subprocess.run(["python3", "scripts/eval_adapter_local.py", "--adapter", str(badapter), "--test", str(dataset_path), "--constrained", "--resume", "--output", str(bout)], check=True)
        preds_map[bname] = [json.loads(l) for l in open(bout, encoding="utf-8") if l.strip()]

    # 2. Score min-logprob for v2b and evaluate 3 frozen operating points + risk-coverage curve
    from mlx_lm import load
    from eval_adapter_local import merge_peft_lora
    model, tok = load("Qwen/Qwen3.5-2B")
    ct = adapter / "chat_template.jinja"
    if ct.exists():
        tok.chat_template = ct.read_text()
    merge_peft_lora(model, adapter)
    scores = score_min_logprob(model, tok, preds_map["v2b_raw"], "Parse bank/UPI SMS to JSON:\n")

    md = [f"# Final Evaluation Report: `{dataset_path.name}` (`n={len(rows)}`)\n"]
    md.append("## Operating Points & Baselines\n")
    md.append("| System | EM Overall | EM Answered | Crit-WbC (`parsed` / `all`) | Any-Field Err (`parsed`) | Cov (`n` ans) |")
    md.append("|---|---:|---:|---:|---:|---:|")

    op_preds = {}
    for op_name, thr in OPERATING_POINTS:
        mod = apply_verify(preds_map["v2b_raw"], scores, thr, schema, use_regex_agree=False)
        ps = [x["prediction"] for x in mod]
        op_preds[op_name] = ps
        m = compute_metrics(ps, golds)
        n_ans = m["parsed_pred_count"]
        em_ans = sum(1 for p, g in zip(ps, golds) if p.get("result") == "parsed" and record_exact_match(p, g)) / max(1, n_ans)
        md.append(
            f"| **v2b ({op_name}, `thr={thr:.2f}`)** | {m['record_exact_match']*100:.1f}% | {em_ans*100:.1f}% | "
            f"{(m['wrong_but_confident_rate'] or 0)*100:.1f}% / {m['wrong_but_confident_rate_all']*100:.1f}% | "
            f"{(m['any_field_error_rate_parsed'] or 0)*100:.1f}% | {n_ans/len(rows)*100:.1f}% ({n_ans}/{len(rows)}) |"
        )

    for bname in ("v2b_raw", "v2a", "runA", "untuned_base", "strong_regex"):
        ps = [x["prediction"] for x in preds_map[bname]]
        m = compute_metrics(ps, golds)
        n_ans = m["parsed_pred_count"]
        em_ans = sum(1 for p, g in zip(ps, golds) if p.get("result") == "parsed" and record_exact_match(p, g)) / max(1, n_ans)
        md.append(
            f"| {bname} | {m['record_exact_match']*100:.1f}% | {em_ans*100:.1f}% | "
            f"{(m['wrong_but_confident_rate'] or 0)*100:.1f}% / {m['wrong_but_confident_rate_all']*100:.1f}% | "
            f"{(m['any_field_error_rate_parsed'] or 0)*100:.1f}% | {n_ans/len(rows)*100:.1f}% ({n_ans}/{len(rows)}) |"
        )

    # Paired bootstrap CIs for v2b (grounding-only) vs all baselines
    md.append("\n## Paired Comparisons (`v2b grounding-only` vs. Baselines)\n")
    for bname in ("untuned_base", "strong_regex", "runA", "v2a"):
        paired = paired_vs_baseline(op_preds["grounding-only"], [x["prediction"] for x in preds_map[bname]], golds)
        md.append(
            f"- **vs `{bname}`:** `{paired['delta_em']*100:+.1f}%` EM "
            f"(95% CI `[{paired['ci_lo']*100:+.1f}%, {paired['ci_hi']*100:+.1f}%]`), "
            f"`{paired['wins']}/{paired['losses']}` wins/losses, McNemar `p = {paired['mcnemar_p']:.4g}`"
        )

    # Slices by source, family, language, result class for v2b (grounding-only)
    md.append("\n## Slices (`v2b grounding-only`)\n")
    for title, fn in [
        ("By Source", lambda r: r.get("source", "unknown")),
        ("By Family", lambda r: r.get("family", "unknown")),
        ("By Language", lambda r: r.get("language", "unknown")),
        ("By Result Class", lambda r: r["output"].get("result", "unknown")),
    ]:
        md.append(f"### {title}\n| Slice | `n` | EM | Crit-WbC | Any-Field Err |\n|---|---:|---:|---:|---:|")
        for k, v in eval_slices(op_preds["grounding-only"], rows, fn).items():
            cw = f"{v['crit_wbc']*100:.1f}%" if v["crit_wbc"] is not None else "—"
            ae = f"{v['any_err']*100:.1f}%" if v["any_err"] is not None else "—"
            md.append(f"| `{k}` | {v['n']} | {v['em']*100:.1f}% | {cw} | {ae} |")
        md.append("")

    # Risk-coverage curve
    md.append("\n## Risk-Coverage Curve (`v2b`, `grounding+logprob`)\n")
    md.append("| Threshold | Cov (`n` ans) | Crit-WbC (95% CI) | Any-Field Err (95% CI) | EM Overall |")
    md.append("|---|---|---:|---:|---:|")
    for thr in (-99.0, -1.0, -0.5, -0.3, -0.2, -0.1, -0.05):
        mod = apply_verify(preds_map["v2b_raw"], scores, thr, schema, use_regex_agree=False)
        ps = [x["prediction"] for x in mod]
        m = compute_metrics(ps, golds)
        n_ans = m["parsed_pred_count"]
        c_ci = wilson_ci(m["wrong_but_confident_count"], n_ans)
        a_ci = wilson_ci(m["any_field_error_count_parsed"], n_ans)
        md.append(
            f"| {thr:.2f} | {n_ans/len(rows)*100:.1f}% ({n_ans}/{len(rows)}) | "
            f"{(m['wrong_but_confident_rate'] or 0)*100:.1f}% [{c_ci[0]*100:.1f}%, {c_ci[1]*100:.1f}%] | "
            f"{(m['any_field_error_rate_parsed'] or 0)*100:.1f}% [{a_ci[0]*100:.1f}%, {a_ci[1]*100:.1f}%] | "
            f"{m['record_exact_match']*100:.1f}% |"
        )

    rep_path = out_dir / "final_report.md"
    rep_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {rep_path}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--test-v2", type=Path, default=Path("data/test_v2.jsonl"))
    p.add_argument("--real-set", type=Path, default=Path("data/real_anon_labeled.jsonl"))
    p.add_argument("--adapter", type=Path, default=Path("models/v2b"))
    p.add_argument("--out-dir", type=Path, default=Path("results/v2/final_test_v2"))
    args = p.parse_args()

    baselines = {
        "untuned_base": None,
        "runA": Path("models/clean_v4_fixed_runA"),
        "v2a": Path("models/v2a"),
    }
    score_dataset(args.test_v2, args.out_dir, args.adapter, baselines)
    if args.real_set.exists():
        score_dataset(args.real_set, args.out_dir.parent / "final_real_set", args.adapter, baselines)


if __name__ == "__main__":
    main()
