#!/usr/bin/env python3
"""Flag suspicious gold labels in train_clean_v4_fixed_v2.csv, dev_v2.jsonl, dev2_v2.jsonl without modifying anything."""

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

AMT_RE = re.compile(
    r"(?:Rs\.?|INR|₹|रु\.?|रुपये|rupees)\s*[0-9,]+(?:\.[0-9]{1,2})?"
    r"|[0-9,]+(?:\.[0-9]{1,2})?\s*(?:Rs\.?|INR|₹|रु\.?|रुपये|rupees)",
    re.I,
)
VERB_RE = re.compile(r"\b(?:debited|credited|withdrawn|spent|paid|received|deposited|refunded|reversed|sent|deducted)\b|नामांकित|नामे|जमा|निकाले|वापस", re.I)
ACCT_OR_VPA_RE = re.compile(r"(?:XX+\d{4}|x+\d{4}|A/c\s*\d{4}|Acct\s*\d{4}|[a-z0-9._-]+@[a-z]+|खाता\s*\d{4})", re.I)
HOLD_PENDING_INCOMPLETE_RE = re.compile(r"\b(?:hold|pending|under clearing|incomplete|unclear|conflicting|failed\?|awaited|processing|dispute)\b|लंबित|अधूरी|\.\.\.", re.I)


def load_rows():
    out = []
    with open("data/train_clean_v4_fixed_v2.csv", encoding="utf-8") as f:
        for i, r in enumerate(csv.DictReader(f)):
            out.append(("train_clean_v4_fixed_v2.csv", i, r["prompt"].replace("Parse bank/UPI SMS to JSON:\n", "", 1), json.loads(r["completion"])))
    for fn in ("dev_v2.jsonl", "dev2_v2.jsonl"):
        for i, line in enumerate(open(f"data/{fn}", encoding="utf-8")):
            if line.strip():
                r = json.loads(line)
                out.append((fn, i, r["message"], r["output"]))
    return out


def main():
    rows = load_rows()
    flagged = []
    counts = Counter()
    examples = defaultdict(list)

    for fn, idx, msg, g in rows:
        gr = g.get("result")
        gt = g.get("txn_type")
        has_amt = bool(AMT_RE.search(msg))
        has_verb = bool(VERB_RE.search(msg))
        has_acct_vpa = bool(ACCT_OR_VPA_RE.search(msg))

        flag = None
        if gr == "not_transaction" and has_amt and has_verb and has_acct_vpa:
            flag = "not_txn_with_amt_verb_acct"
        elif gr == "parsed" and not has_amt and gt != "balance_alert":
            flag = "parsed_no_currency_amount"
        elif gr == "uncertain" and has_amt and has_verb and has_acct_vpa and not HOLD_PENDING_INCOMPLETE_RE.search(msg):
            flag = "uncertain_all_fields_no_hold"

        if flag:
            counts[(fn, flag)] += 1
            flagged.append({
                "file": fn,
                "row_idx": idx,
                "flag": flag,
                "gold_result": gr,
                "gold_txn_type": gt or "",
                "message": msg,
            })
            if len(examples[flag]) < 30:
                examples[flag].append((fn, idx, gr, gt, msg))

    out_csv = Path("results/v2/gold_review_queue.csv")
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["file", "row_idx", "flag", "gold_result", "gold_txn_type", "message"])
        w.writeheader()
        w.writerows(flagged)

    print(f"Wrote {len(flagged)} flagged rows to {out_csv}")
    for (fn, flag), cnt in sorted(counts.items()):
        print(f"  {fn:28s} | {flag:28s} | {cnt}")

    for flag, exs in sorted(examples.items()):
        limit = 20 if flag in ("not_txn_with_amt_verb_acct", "uncertain_all_fields_no_hold") else 10
        print(f"\n=== Examples: {flag} (showing {len(exs)}) ===")
        for i, (fn, idx, gr, gt, msg) in enumerate(exs, 1):
            print(f"  {i:2d}. [{fn} row {idx}] ({gr}/{gt}) {msg}")


if __name__ == "__main__":
    main()
