#!/usr/bin/env python3
"""Audit v2 label normalization rules for false matches and write results/v2/rule_review.md."""

import csv
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

HAS_YEAR_DATE_RE = re.compile(
    r"(?:\b\d{1,2}[-/.\s]+(?:\d{1,2}|JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|SEPT|OCT|NOV|DEC|जनवरी|फरवरी|मार्च|अप्रैल|मई|जून|जुलाई|अगस्त|सितंबर|अक्टूबर|नवंबर|दिसंबर)[-/.\s,]+\d{2,4}\b"
    r"|\b20\d{2}[-/]\d{1,2}[-/]\d{1,2}\b)",
    re.I,
)


def load_messages():
    msgs = {}
    with open("data/train_clean_v4_fixed.csv", encoding="utf-8") as f:
        for i, r in enumerate(csv.DictReader(f)):
            msgs[("train_clean_v4_fixed.csv", i)] = r["prompt"].replace("Parse bank/UPI SMS to JSON:\n", "", 1)
    for fname in ("dev.jsonl", "dev2.jsonl"):
        for i, line in enumerate(open(f"data/{fname}", encoding="utf-8")):
            if line.strip():
                msgs[(fname, i)] = json.loads(line)["message"]
    return msgs


def main():
    rng = random.Random(42)
    msgs = load_messages()
    changes = list(csv.DictReader(open("results/v2/label_changes.csv", encoding="utf-8")))

    by_file_rule = defaultdict(list)
    by_rule = defaultdict(list)
    for ch in changes:
        by_file_rule[(ch["file"], ch["rule_id"])].append(ch)
        by_rule[ch["rule_id"]].append(ch)

    md = ["# v2 Normalization Rule Audit (`results/v2/rule_review.md`)\n"]

    # 1. >5% flagged rules: 20 random samples each
    md.append("## 1. Sampled Rows for Rules > 5%\n")
    for fname, rid in [
        ("train_clean_v4_fixed.csv", "V2_DATE_YEARLESS_NULL"),
        ("dev.jsonl", "V2_DATE_YEARLESS_NULL"),
        ("dev2.jsonl", "V2_DATE_YEARLESS_NULL"),
        ("dev.jsonl", "V2_CP_ATM_OR_BANK_NULL"),
    ]:
        rows = by_file_rule[(fname, rid)]
        sample = rng.sample(rows, min(20, len(rows)))
        md.append(f"### `{rid}` in `{fname}` (`n={len(rows)}`, showing `{len(sample)}`)\n")
        for idx, r in enumerate(sample, 1):
            m = msgs[(r["file"], int(r["row_idx"]))]
            md.append(f"{idx}. **row {r['row_idx']}** | `{r['field']}`: `{r['old_value']}` -> `{r['new_value']}`\n   - `{m}`")
        md.append("")

    # 2. Precision check for V2_DATE_YEARLESS_NULL
    md.append("## 2. Precision Check: `V2_DATE_YEARLESS_NULL`\n")
    false_date_matches = []
    for ch in by_rule["V2_DATE_YEARLESS_NULL"]:
        m = msgs[(ch["file"], int(ch["row_idx"]))]
        if HAS_YEAR_DATE_RE.search(m):
            false_date_matches.append((ch["file"], ch["row_idx"], ch["old_value"], m))
    md.append(f"- Total `V2_DATE_YEARLESS_NULL` changes: `{len(by_rule['V2_DATE_YEARLESS_NULL'])}`")
    md.append(f"- **False matches (message actually contains a date WITH a year):** `{len(false_date_matches)}`")
    for fn, ridx, ov, m in false_date_matches[:15]:
        md.append(f"  - `{fn}` row `{ridx}` (old `{ov}`): `{m}`")
    md.append("")

    # 3. Precision check for V2_CP_ATM_OR_BANK_NULL
    md.append("## 3. Precision Check: `V2_CP_ATM_OR_BANK_NULL`\n")
    cp_counts = Counter()
    for ch in by_rule["V2_CP_ATM_OR_BANK_NULL"]:
        cp_counts[ch["old_value"]] += 1
    md.append("| Nulled `counterparty` (`old_value`) | Count |")
    md.append("|---|---:|")
    for val, cnt in cp_counts.most_common():
        md.append(f"| `{val}` | {cnt} |")
    md.append("")

    # 4. Same checks on V2_ACCT_CARD_OR_MASKED, V2_RES_HOLD_UNCERTAIN, V2_CP_MERCHANT_TAG
    md.append("## 4. Sampled Rows & Precision Checks: Other Rules (up to 10 each)\n")
    for rid in ("V2_ACCT_CARD_OR_MASKED", "V2_RES_HOLD_UNCERTAIN", "V2_CP_MERCHANT_TAG"):
        rows = by_rule[rid]
        # For V2_RES_HOLD_UNCERTAIN, filter to field=='result' so 1 entry per row
        if rid == "V2_RES_HOLD_UNCERTAIN":
            rows = [r for r in rows if r["field"] == "result"]
        sample = rng.sample(rows, min(10, len(rows)))
        md.append(f"### `{rid}` (`n={len(rows)}`, showing `{len(sample)}`)\n")
        for idx, r in enumerate(sample, 1):
            m = msgs[(r["file"], int(r["row_idx"]))]
            md.append(f"{idx}. **`{r['file']}` row {r['row_idx']}** | `{r['field']}`: `{r['old_value']}` -> `{r['new_value']}`\n   - `{m}`")
        md.append("")

    out_path = Path("results/v2/rule_review.md")
    out_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {out_path}")
    print(f"V2_DATE_YEARLESS_NULL false matches (with year in msg): {len(false_date_matches)} / {len(by_rule['V2_DATE_YEARLESS_NULL'])}")
    print(f"V2_CP_ATM_OR_BANK_NULL distinct strings: {len(cp_counts)} (total {sum(cp_counts.values())})")
    for val, cnt in cp_counts.most_common():
        print(f"  {val}: {cnt}")


if __name__ == "__main__":
    main()
