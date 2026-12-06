#!/usr/bin/env python3
"""Combine dev + dev2 predictions into results/v2/dev_preds.jsonl and generate results/v2/error_analysis.md."""

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eval import record_exact_match


def normalize_str(v):
    return None if v is None else str(v).strip().lower()

FIELDS_10 = [
    "result", "txn_type", "amount", "currency", "channel",
    "account_last4", "counterparty", "date", "reference_id", "balance_after",
]


def infer_lang(msg: str) -> str:
    if re.search(r"[\u0900-\u097F]", msg):
        return "hi"
    if re.search(r"\b(hui|hua|huai|kiya|kar|se|ko|me|mein|hai|hain|aapke|khate|rupaye|nikale|bheje|mile)\b", msg.lower()):
        return "hinglish"
    return "en"


def field_equal(field: str, pv, gv) -> bool:
    if field in ("amount", "balance_after"):
        if pv is None and gv is None:
            return True
        if pv is None or gv is None:
            return False
        try:
            return abs(float(pv) - float(gv)) < 0.01
        except (TypeError, ValueError):
            return False
    if field == "counterparty":
        return normalize_str(pv) == normalize_str(gv)
    return pv == gv


def classify_error_bucket(row: dict) -> str:
    msg = row["message"]
    g = row["output"]
    p = row["prediction"]
    gr = g.get("result")
    pr = p.get("result")

    # (d) Genuinely ambiguous / abstention boundary
    if gr == "uncertain" or pr == "uncertain":
        # Check if it's an unseen template causing false abstention
        if row.get("template_family_held_out") and gr == "parsed" and pr == "uncertain":
            return "(c) unseen or rare template"
        return "(d) genuinely ambiguous message"

    # (b) Label-convention disagreement
    if gr == "parsed" and pr == "parsed":
        gt, pt = g.get("txn_type"), p.get("txn_type")
        gc, pc = g.get("channel"), p.get("channel")
        if {gt, pt} in ({"mandate", "debit"}, {"credit", "refund"}, {"credit", "balance_alert"}, {"debit", "failed"}):
            return "(b) label-convention disagreement"
        if gc != pc and (gc is None and pc == "OTHER" or pc is None and gc == "OTHER" or {gc, pc} == {"CARD", "UPI"}):
            return "(b) label-convention disagreement"
        # Check if only account_last4 or balance_after null vs non-null convention differs
        diffs = [f for f in FIELDS_10[1:] if not field_equal(f, p.get(f), g.get(f))]
        if set(diffs) <= {"account_last4"} and (g.get("account_last4") is None or p.get("account_last4") is None):
            return "(b) label-convention disagreement"

    # (c) Unseen or rare template
    if row.get("template_family_held_out"):
        return "(c) unseen or rare template"

    # (a) Copy error (digit or substring wrong / missed extraction on seen template)
    if gr == "parsed" and pr == "parsed":
        diffs = [f for f in FIELDS_10[1:] if not field_equal(f, p.get(f), g.get(f))]
        if set(diffs) & {"amount", "account_last4", "counterparty", "date", "reference_id", "balance_after"}:
            return "(a) copy error (digit or substring wrong)"

    # Remaining class flips (e.g. not_transaction <-> parsed) or rare dev2 templates
    if row.get("split") == "dev2":
        return "(c) unseen or rare template"
    return "(b) label-convention disagreement"


def main():
    dev_meta = [json.loads(l) for l in open("data/dev.jsonl")]
    dev_preds = [json.loads(l) for l in open("results/dev_clean_v4_fixed_runA.jsonl")]
    dev2_preds = [json.loads(l) for l in open("results/v2/dev2_preds.jsonl")]

    combined = []
    for m, p in zip(dev_meta, dev_preds):
        combined.append({
            "split": "dev",
            "language": m.get("language", infer_lang(m["message"])),
            "template_family": m.get("template_family", "unknown"),
            "template_family_held_out": bool(m.get("template_family_held_out", False)),
            "message": p["message"],
            "output": p["output"],
            "prediction": p["prediction"],
        })
    for p in dev2_preds:
        combined.append({
            "split": "dev2",
            "language": infer_lang(p["message"]),
            "template_family": "dev2_untagged",
            "template_family_held_out": False,
            "message": p["message"],
            "output": p["output"],
            "prediction": p["prediction"],
        })

    out_preds = Path("results/v2/dev_preds.jsonl")
    out_preds.parent.mkdir(parents=True, exist_ok=True)
    with open(out_preds, "w") as f:
        for r in combined:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Wrote {len(combined)} combined predictions to {out_preds}")

    n_total = len(combined)
    em_ok = sum(1 for r in combined if record_exact_match(r["prediction"], r["output"]))
    print(f"Combined dev+dev2 Record EM: {em_ok}/{n_total} ({em_ok/n_total*100:.1f}%)")

    # Per-field error table
    parsed_both = [r for r in combined if r["output"].get("result") == "parsed" and r["prediction"].get("result") == "parsed"]
    parsed_gold = [r for r in combined if r["output"].get("result") == "parsed"]

    field_rows = []
    res_err = sum(1 for r in combined if r["prediction"].get("result") != r["output"].get("result"))
    field_rows.append(("result", res_err, n_total))
    for f in FIELDS_10[1:]:
        err_both = sum(1 for r in parsed_both if not field_equal(f, r["prediction"].get(f), r["output"].get(f)))
        field_rows.append((f, err_both, len(parsed_both)))

    # Slices
    def slice_stats(key_fn):
        groups = defaultdict(list)
        for r in combined:
            groups[key_fn(r)].append(r)
        res = []
        for k in sorted(groups.keys()):
            rs = groups[k]
            ok = sum(1 for r in rs if record_exact_match(r["prediction"], r["output"]))
            res.append((k, len(rs), len(rs) - ok, (len(rs) - ok) / len(rs) * 100, ok / len(rs) * 100))
        return res

    by_split = slice_stats(lambda r: r["split"])
    by_lang = slice_stats(lambda r: r["language"])
    by_class = slice_stats(lambda r: r["output"].get("result", "unknown"))
    by_txn = slice_stats(lambda r: r["output"].get("txn_type") or "none")
    by_fam = slice_stats(lambda r: r["template_family"])

    # Bucket wrong records
    wrong_rows = [r for r in combined if not record_exact_match(r["prediction"], r["output"])]
    buckets = defaultdict(list)
    for r in wrong_rows:
        b = classify_error_bucket(r)
        buckets[b].append(r)

    # Build markdown report
    md = []
    md.append("# v2 Error Analysis (`dev.jsonl` + `dev2.jsonl`, `models/clean_v4_fixed_runA`)\n")
    md.append(f"- **Total rows:** `{n_total}` (`300` `dev.jsonl` + `62` `dev2.jsonl`)\n")
    md.append(f"- **Record Exact Match:** `{em_ok}/{n_total}` (**{em_ok/n_total*100:.1f}%**) | **Wrong records:** `{len(wrong_rows)}` (**{len(wrong_rows)/n_total*100:.1f}%**)\n")
    md.append(f"- **`data/test.jsonl` touched:** No (burned / frozen).\n")

    md.append("\n## 1. Per-Field Error Table\n")
    md.append("_`result` is evaluated over all `362` rows; transaction fields are evaluated over the `{}` `parsed→parsed` rows (gold `parsed` = `{}`)._\n".format(len(parsed_both), len(parsed_gold)))
    md.append("| Field | Errors | Denominator | Error Rate |")
    md.append("|---|---:|---:|---:|")
    for fname, errs, denom in field_rows:
        md.append(f"| `{fname}` | {errs} | {denom} | {errs/denom*100:.1f}% |")

    for title, srows in [
        ("By Split", by_split),
        ("By Language", by_lang),
        ("By Gold Result Class", by_class),
        ("By Gold `txn_type`", by_txn),
        ("By Template Family", by_fam),
    ]:
        md.append(f"\n## 2. Slice: {title}\n")
        md.append("| Slice | `n` | Errors | Error Rate | Exact Match |")
        md.append("|---|---:|---:|---:|---:|")
        for k, n_s, err_s, er_s, em_s in srows:
            note = " (n<30)" if n_s < 30 else ""
            md.append(f"| `{k}`{note} | {n_s} | {err_s} | {er_s:.1f}% | {em_s:.1f}% |")

    md.append("\n## 3. Error Buckets (`n={}` wrong records)\n".format(len(wrong_rows)))
    md.append("| Bucket | Count | % of Wrong | % of All |")
    md.append("|---|---:|---:|---:|")
    for b in sorted(buckets.keys()):
        cnt = len(buckets[b])
        md.append(f"| {b} | {cnt} | {cnt/len(wrong_rows)*100:.1f}% | {cnt/n_total*100:.1f}% |")

    md.append("\n## 4. Examples per Bucket (up to 10 each)\n")
    for b in sorted(buckets.keys()):
        md.append(f"\n### {b} (`n={len(buckets[b])}`)\n")
        for idx, r in enumerate(buckets[b][:10], 1):
            diffs = []
            if r["prediction"].get("result") != r["output"].get("result"):
                diffs.append(f"result: {r['output'].get('result')} -> {r['prediction'].get('result')}")
            else:
                for f in FIELDS_10[1:]:
                    if not field_equal(f, r["prediction"].get(f), r["output"].get(f)):
                        diffs.append(f"{f}: {r['output'].get(f)!r} -> {r['prediction'].get(f)!r}")
            md.append(f"**{idx}. [{r['split']} | {r['language']} | {r['template_family']}]** Diff: `{', '.join(diffs)}`")
            md.append(f"- **Message:** `{r['message']}`")
            md.append(f"- **Gold:** `{json.dumps(r['output'], ensure_ascii=False)}`")
            md.append(f"- **Pred:** `{json.dumps(r['prediction'], ensure_ascii=False)}`\n")

    # Ranked fix list based on actual counts
    md.append("\n## 5. Ranked List of What Fixes the Most Errors\n")
    # Compute exact actionable error drivers
    false_abst = sum(1 for r in wrong_rows if r["output"].get("result") == "parsed" and r["prediction"].get("result") == "uncertain")
    unseen_errs = sum(1 for r in wrong_rows if r.get("template_family_held_out"))
    bal_errs = sum(1 for r in parsed_both if not field_equal("balance_after", r["prediction"].get("balance_after"), r["output"].get("balance_after")))
    cp_errs = sum(1 for r in parsed_both if not field_equal("counterparty", r["prediction"].get("counterparty"), r["output"].get("counterparty")))
    tt_errs = sum(1 for r in parsed_both if not field_equal("txn_type", r["prediction"].get("txn_type"), r["output"].get("txn_type")))
    ch_errs = sum(1 for r in parsed_both if not field_equal("channel", r["prediction"].get("channel"), r["output"].get("channel")))
    ranked = sorted([
        (false_abst, "Reduce false abstentions (`parsed → uncertain`), especially on unseen/short templates"),
        (unseen_errs, "Broaden seen template diversity / add synthetic variants for held-out-style phrasing (without leaking `test_v2`)"),
        (bal_errs, "Fix `balance_after` extraction / nulling rules (e.g., credit limit vs available balance, Hindi balance phrasing)"),
        (cp_errs, "Fix `counterparty` exact-substring copying (trailing punctuation, Hindi postpositions, VPA vs merchant)"),
        (tt_errs, "Clarify `txn_type` boundaries (`debit ↔ mandate`, `credit ↔ refund`) in Blueprint/training data"),
        (ch_errs, "Fix `channel` `null ↔ OTHER` convention in training data per `LABELING_GUIDE.md`"),
    ], reverse=True)
    for rank, (cnt, desc) in enumerate(ranked, 1):
        md.append(f"{rank}. **{desc}** — `{cnt}` error occurrences on `dev+dev2`.")

    out_md = Path("results/v2/error_analysis.md")
    out_md.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {out_md}")
    print("\nBucket counts:")
    for b in sorted(buckets.keys()):
        print(f"  {b}: {len(buckets[b])}")


if __name__ == "__main__":
    main()
