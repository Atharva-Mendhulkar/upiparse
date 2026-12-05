#!/usr/bin/env python3
"""Compute teacher-forced completion min-logprob risk-coverage curve on Dev, then evaluate chosen threshold on Test."""

import argparse
import json
import sys
from pathlib import Path

import mlx.core as mx
import mlx.nn as nn
from mlx_lm import load

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eval import compute_metrics, wilson_ci
from eval_adapter_local import build_prompt, merge_peft_lora


def score_min_logprob(model, tok, rows: list[dict], instruction: str) -> list[float]:
    scores = []
    for i, r in enumerate(rows, 1):
        prompt = build_prompt(tok, r["message"], use_system=False, instruction=instruction)
        comp = json.dumps(r["prediction"], ensure_ascii=False)
        p_ids = tok.encode(prompt)
        full_ids = tok.encode(prompt + comp)
        if len(full_ids) <= len(p_ids):
            scores.append(-99.0)
            continue
        x = mx.array([full_ids[:-1]])
        logits = model(x)[0]
        log_probs = nn.log_softmax(logits, axis=-1)
        start = len(p_ids) - 1
        target_ids = mx.array(full_ids[len(p_ids):])
        comp_lp = log_probs[start:start + len(target_ids), :]
        tok_lps = comp_lp[mx.arange(len(target_ids)), target_ids]
        mx.eval(tok_lps)
        scores.append(float(tok_lps.min().item()))
    return scores


def apply_threshold(rows: list[dict], scores: list[float], thr: float) -> list[dict]:
    out = []
    for r, sc in zip(rows, scores):
        pred = dict(r["prediction"])
        if pred.get("result") == "parsed" and sc < thr:
            pred = {
                "result": "uncertain",
                "reason": "low_logprob_abstention",
                "txn_type": None, "amount": None, "currency": None,
                "channel": None, "account_last4": None, "counterparty": None,
                "date": None, "reference_id": None, "balance_after": None,
            }
        out.append({"message": r["message"], "output": r["output"], "prediction": pred})
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--adapter", type=Path, required=True)
    p.add_argument("--dev-preds", type=Path, required=True)
    p.add_argument("--test-preds", type=Path, required=True)
    p.add_argument("--out-test", type=Path, required=True)
    p.add_argument("--instruction", default="Parse bank/UPI SMS to JSON:\n")
    args = p.parse_args()

    model, tok = load("Qwen/Qwen3.5-2B")
    ct = args.adapter / "chat_template.jinja"
    if ct.exists():
        tok.chat_template = ct.read_text()
    merge_peft_lora(model, args.adapter)

    dev_rows = [json.loads(l) for l in open(args.dev_preds)]
    test_rows = [json.loads(l) for l in open(args.test_preds)]
    print("Scoring dev log-probs...")
    dev_scores = score_min_logprob(model, tok, dev_rows, args.instruction)
    print("Scoring test log-probs...")
    test_scores = score_min_logprob(model, tok, test_rows, args.instruction)

    dev_golds = [r["output"] for r in dev_rows]
    test_golds = [r["output"] for r in test_rows]
    thresholds = [-99.0, -1.0, -0.5, -0.3, -0.1, -0.05]

    def eval_split(rows, golds, scores):
        out = []
        for thr in thresholds:
            mod = apply_threshold(rows, scores, thr)
            preds = [x["prediction"] for x in mod]
            m = compute_metrics(preds, golds)
            n_tot = len(mod)
            n_ans = m["parsed_pred_count"]
            k_crit = m["wrong_but_confident_count"]
            k_any = m["any_field_error_count_parsed"]
            k_em = round(m["record_exact_match"] * n_tot)
            out.append({
                "thr": thr,
                "n_tot": n_tot,
                "n_ans": n_ans,
                "cov": n_ans / n_tot if n_tot else 0.0,
                "crit_wbc": m["wrong_but_confident_rate"] or 0.0,
                "crit_ci": wilson_ci(k_crit, n_ans),
                "any_err": m["any_field_error_rate_parsed"] or 0.0,
                "any_ci": wilson_ci(k_any, n_ans),
                "em": m["record_exact_match"],
                "em_ci": wilson_ci(k_em, n_tot),
            })
        return out

    dev_res = eval_split(dev_rows, dev_golds, dev_scores)
    test_res = eval_split(test_rows, test_golds, test_scores)

    def fmt(val, ci):
        return f"{val*100:.1f}% [{ci[0]*100:.1f}%, {ci[1]*100:.1f}%]"

    lines = [
        "# Risk-Coverage Curve (Min Token Log-Probability)\n",
        "| Threshold | Dev Cov (n ans) | Dev Crit-WbC (95% CI) | Dev Any-Field Err (95% CI) | Dev EM (95% CI) | Test Cov (n ans) | Test Crit-WbC (95% CI) | Test Any-Field Err (95% CI) | Test EM (95% CI) |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for d, t in zip(dev_res, test_res):
        thr_s = "none (-99)" if d["thr"] < -50 else f"{d['thr']:.2f}"
        lines.append(
            f"| {thr_s} | {d['cov']*100:.1f}% ({d['n_ans']}/{d['n_tot']}) | {fmt(d['crit_wbc'], d['crit_ci'])} | {fmt(d['any_err'], d['any_ci'])} | {fmt(d['em'], d['em_ci'])} "
            f"| {t['cov']*100:.1f}% ({t['n_ans']}/{t['n_tot']}) | {fmt(t['crit_wbc'], t['crit_ci'])} | {fmt(t['any_err'], t['any_ci'])} | {fmt(t['em'], t['em_ci'])} |"
        )
    md = "\n".join(lines) + "\n"
    print("\n" + md)
    rc_path = args.out_test.parent / "risk_coverage.md"
    rc_path.write_text(md)
    print(f"Wrote {rc_path}")

    # Keep -0.10 export for reference if needed
    test_mod = apply_threshold(test_rows, test_scores, -0.10)
    args.out_test.parent.mkdir(parents=True, exist_ok=True)
    with open(args.out_test, "w") as f:
        for r in test_mod:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Wrote {args.out_test}")


if __name__ == "__main__":
    main()
