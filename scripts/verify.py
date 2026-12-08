#!/usr/bin/env python3
"""Item 8: Reliability layer (grounding checks + min token log-prob + strong regex critical-field agreement)."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_amount import amounts_match, find_amounts_in_text
from check_strings_in_text import check_row as check_str_row
from eval import compute_metrics, wilson_ci
from eval_adapter_local import build_prompt, merge_peft_lora
from normalize_labels import EXPLICIT_YEAR_DATE_RE
from regex_baseline import parse_message
from risk_coverage import score_min_logprob
from validate_schema import load_schema, validate_row


def abstain_pred(reason: str) -> dict:
    return {
        "result": "uncertain", "reason": reason,
        "txn_type": None, "amount": None, "currency": None, "channel": None,
        "account_last4": None, "counterparty": None, "date": None,
        "reference_id": None, "balance_after": None,
    }


def apply_verify(rows: list[dict], scores: list[float], thr: float, schema: dict, use_regex_agree: bool = True) -> list[dict]:
    out = []
    for r, sc in zip(rows, scores):
        msg = r["message"]
        p = dict(r["prediction"])
        if p.get("result") == "parsed":
            # 1. Deterministic grounding checks
            if validate_row(p, schema) != [] or check_str_row(msg, p) != []:
                p = abstain_pred("verify_grounding_fail")
            elif p.get("amount") is not None and not amounts_match(float(p["amount"]), find_amounts_in_text(msg)):
                p = abstain_pred("verify_amount_fail")
            elif p.get("date") is not None and not EXPLICIT_YEAR_DATE_RE.search(msg):
                p = abstain_pred("verify_yearless_date")
            # 2. Min token log-prob threshold
            elif sc < thr:
                p = abstain_pred("verify_low_logprob")
            # 3. Critical-field disagreement with strong regex (when regex is confident)
            elif use_regex_agree:
                rx = parse_message(msg, mode="strong")
                if rx.get("result") != "uncertain":
                    if rx.get("result") != p.get("result"):
                        p = abstain_pred("verify_regex_result_disagree")
                    elif rx.get("txn_type") is not None and rx.get("txn_type") != p.get("txn_type"):
                        p = abstain_pred("verify_regex_txntype_disagree")
                    elif rx.get("amount") is not None and p.get("amount") is not None and abs(float(rx["amount"]) - float(p["amount"])) >= 0.01:
                        p = abstain_pred("verify_regex_amount_disagree")
        out.append({"message": msg, "output": r["output"], "prediction": p})
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--adapter", type=Path, required=True)
    p.add_argument("--preds", type=Path, required=True, help="Selection set predictions JSONL")
    p.add_argument("--out-md", type=Path, default=Path("results/v2/verify_sweep.md"))
    p.add_argument("--instruction", default="Parse bank/UPI SMS to JSON:\n")
    args = p.parse_args()

    from mlx_lm import load
    model, tok = load("Qwen/Qwen3.5-2B")
    ct = args.adapter / "chat_template.jinja"
    if ct.exists():
        tok.chat_template = ct.read_text()
    merge_peft_lora(model, args.adapter)

    schema = load_schema()
    rows = [json.loads(l) for l in open(args.preds, encoding="utf-8") if l.strip()]
    scores = score_min_logprob(model, tok, rows, args.instruction)
    golds = [r["output"] for r in rows]

    lines = [
        f"# Verification Layer Sweep (`{args.adapter.name}`, `n={len(rows)}`)\n",
        "| Config | Threshold | Cov (`n` ans) | Crit-WbC (95% CI) | Any-Field Err (95% CI) | Record EM |",
        "|---|---|---|---:|---:|---:|",
    ]
    best = None
    lowest_wbc = (999.0, None)
    for use_rx in (False, True):
        cfg = "grounding+logprob+regex" if use_rx else "grounding+logprob"
        for thr in (-99.0, -1.0, -0.5, -0.3, -0.2, -0.1, -0.05):
            mod = apply_verify(rows, scores, thr, schema, use_regex_agree=use_rx)
            m = compute_metrics([x["prediction"] for x in mod], golds)
            n_tot = len(mod)
            n_ans = m["parsed_pred_count"]
            k_crit = m["wrong_but_confident_count"]
            k_any = m["any_field_error_count_parsed"]
            wbc = m["wrong_but_confident_rate"] or 0.0
            any_e = m["any_field_error_rate_parsed"] or 0.0
            cov = n_ans / n_tot
            c_ci = wilson_ci(k_crit, n_ans)
            a_ci = wilson_ci(k_any, n_ans)
            lines.append(
                f"| {cfg} | {thr:.2f} | {cov*100:.1f}% ({n_ans}/{n_tot}) | {wbc*100:.1f}% [{c_ci[0]*100:.1f}%, {c_ci[1]*100:.1f}%] | {any_e*100:.1f}% [{a_ci[0]*100:.1f}%, {a_ci[1]*100:.1f}%] | {m['record_exact_match']*100:.1f}% |"
            )
            if wbc <= 0.01:
                cand = (cov, m["record_exact_match"], cfg, thr, wbc)
                if best is None or cand[0] > best[0]:
                    best = cand
            if wbc < lowest_wbc[0] or (wbc == lowest_wbc[0] and cov > lowest_wbc[1]):
                lowest_wbc = (wbc, cov, m["record_exact_match"], cfg, thr)

    md = "\n".join(lines) + "\n"
    if best:
        md += f"\n**Chosen operating point (Crit-WbC <= 1%):** `{best[2]}` at `thr={best[3]:.2f}` → Cov `{best[0]*100:.1f}%`, EM `{best[1]*100:.1f}%`, Crit-WbC `{best[4]*100:.1f}%`.\n"
    else:
        md += f"\n**Lowest Crit-WbC achieved (>1%):** `{lowest_wbc[3]}` at `thr={lowest_wbc[4]:.2f}` → Crit-WbC `{lowest_wbc[0]*100:.1f}%`, Cov `{lowest_wbc[1]*100:.1f}%`, EM `{lowest_wbc[2]*100:.1f}%`.\n"
    args.out_md.write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
