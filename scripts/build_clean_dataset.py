#!/usr/bin/env python3
"""Clean, repair, deduplicate, and format Adaption JSONL batches for AutoScientist.

Repairs hallucinated reference_id values (sets to null if not in text instead of
dropping the row, and logs null rates before/after). Prepends the fixed instruction
line so training and inference formats match identically.

Usage:
    python scripts/build_clean_dataset.py data/parsed_800.jsonl data/not_txn_400.jsonl data/uncertain_200.jsonl -o data/train_clean.csv
"""

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

from check_amount import amounts_match, find_amounts_in_text
from check_strings_in_text import check_row as check_strings
from dedupe import cross_check, deduplicate, load_rows
from validate_schema import load_schema, validate_row

INSTRUCTION_LINE = "Parse bank/UPI SMS to JSON:\n"
ALT_REF_RE = re.compile(r"\b(?:Ref\.?\s*(?:No\.?)?|UTR|Txn\s*ID)[:\s#-]*([A-Za-z0-9]{6,})\b", re.IGNORECASE)
ACCT_KW_RE = re.compile(r"(?:a/?c|acct|account|खाते|खाता|khate|ac:)", re.IGNORECASE)
CLEAR_VERB_RE = re.compile(r"\b(?:credited|debited)\b|जमा किए गए|नामांकित किया गया", re.IGNORECASE)
AMBIG_CUE_RE = re.compile(
    r"(?:hold|pending|block|lien|clear|competing|or\s+rs|either|adjust|correct|revers|differs|\?|होल्ड|अधूरी|अधूरा|कटा हुआ)",
    re.IGNORECASE,
)
OPT_MISSING_REASON_RE = re.compile(
    r"(?:missing full|reference|year|full date|channel|पूर्ण खाता|पूर्ण तिथि|अधूरा संदर्भ)",
    re.IGNORECASE,
)
DATE_CUE_RE = re.compile(
    r"(\d{1,2}[/\-.]\d{1,2}|\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\b|जनवरी|फरवरी|मार्च|अप्रैल|मई|जून|जुलाई|अगस्त|सितंबर|अक्टूबर|नवंबर|दिसंबर)",
    re.IGNORECASE,
)


def repair_row(msg: str, out: dict) -> tuple[dict, bool]:
    """Repair common generator mistakes in-place. Returns (out, ref_repaired)."""
    ref_repaired = False
    msg_lower = msg.lower()

    # Repair account_last4 with XX prefix (e.g. "XX1234" -> "1234")
    ac = out.get("account_last4")
    if isinstance(ac, str) and len(ac) > 4 and ac[-4:].isdigit() and ac[-4:] in msg:
        out["account_last4"] = ac[-4:]

    # Align CARD rows with schema/test convention: card digits are not account_last4 unless an account keyword appears
    if out.get("result") == "parsed" and out.get("channel") == "CARD" and out.get("account_last4") is not None:
        if not ACCT_KW_RE.search(msg):
            out["account_last4"] = None

    # Repair hallucinated reference_id: check for another ref in text, else null
    ref = out.get("reference_id")
    if out.get("result") == "parsed" and isinstance(ref, str) and ref and ref.lower() not in msg_lower:
        m = ALT_REF_RE.search(msg)
        out["reference_id"] = m.group(1) if m else None
        ref_repaired = True

    # Repair hallucinated date when no date cue exists in message
    if out.get("result") == "parsed" and out.get("date") is not None and not DATE_CUE_RE.search(msg):
        out["date"] = None

    # Ensure non-parsed rows have null transaction fields
    if out.get("result") in ("not_transaction", "uncertain"):
        for k in ("txn_type", "amount", "currency", "channel", "account_last4",
                  "counterparty", "date", "reference_id", "balance_after"):
            out[k] = None

    return out, ref_repaired


def is_clean(msg: str, out: dict, schema: dict) -> bool:
    if not msg or len(msg) > 280 or "JSON" in msg:
        return False
    if "TXN:" in msg or msg.lower().startswith("you paid "):
        return False
    if validate_row(out, schema):
        return False
    if out.get("result") == "uncertain":
        rsn = out.get("reason") or ""
        if CLEAR_VERB_RE.search(msg) and OPT_MISSING_REASON_RE.search(rsn) and not AMBIG_CUE_RE.search(msg):
            return False
    if out.get("result") == "parsed":
        if check_strings(msg, out):
            return False
        amt = out.get("amount")
        if amt is not None and not amounts_match(amt, find_amounts_in_text(msg)):
            return False
        bal = out.get("balance_after")
        if bal is not None and not amounts_match(bal, find_amounts_in_text(msg)):
            return False
    return True


def main():
    p = argparse.ArgumentParser(description="Build clean AutoScientist CSV from JSONL batches.")
    p.add_argument("inputs", nargs="+", type=Path)
    p.add_argument("--test", type=Path, default=Path("data/test.jsonl"))
    p.add_argument("--dev", type=Path, default=Path("data/dev.jsonl"))
    p.add_argument("-o", "--output", type=Path, required=True)
    args = p.parse_args()

    schema = load_schema()
    raw_rows = []
    for path in args.inputs:
        raw_rows.extend(load_rows(path))

    parsed_before = [r for r in raw_rows if r["output"].get("result") == "parsed"]
    null_ref_before = sum(1 for r in parsed_before if r["output"].get("reference_id") is None)

    repaired_count = 0
    cleaned = []
    for r in raw_rows:
        out, ref_rep = repair_row(r["message"], dict(r["output"]))
        if ref_rep:
            repaired_count += 1
        if is_clean(r["message"], out, schema):
            cleaned.append({"message": r["message"], "output": out})

    deduped, dropped = deduplicate(cleaned)
    test_rows = load_rows(args.test)
    overlaps = {idx for idx, _, _ in cross_check(test_rows, deduped)}
    if args.dev and args.dev.exists():
        dev_rows = load_rows(args.dev)
        overlaps |= {idx for idx, _, _ in cross_check(dev_rows, deduped)}
    final = [r for i, r in enumerate(deduped) if i not in overlaps]

    parsed_after = [r for r in final if r["output"].get("result") == "parsed"]
    null_ref_after = sum(1 for r in parsed_after if r["output"].get("reference_id") is None)

    print(f"Input rows:         {len(raw_rows)}")
    print(f"Repaired ref_ids:   {repaired_count}")
    print(f"Passed quality gate:{len(cleaned)}")
    print(f"Deduped dropped:    {len(dropped)}")
    print(f"Test overlaps drop: {len(overlaps)}")
    print(f"Final clean rows:   {len(final)}")
    print(f"Class counts:       {Counter(r['output']['result'] for r in final)}")
    if parsed_before and parsed_after:
        print(f"Ref-ID null rate:   {null_ref_before}/{len(parsed_before)} ({null_ref_before/len(parsed_before)*100:.1f}%) -> {null_ref_after}/{len(parsed_after)} ({null_ref_after/len(parsed_after)*100:.1f}%)")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with open(args.output, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["prompt", "completion"])
        w.writeheader()
        for r in final:
            w.writerow({
                "prompt": INSTRUCTION_LINE + r["message"],
                "completion": json.dumps(r["output"], ensure_ascii=False),
            })
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
