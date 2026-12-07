#!/usr/bin/env python3
"""Parse and gate-check the 200-row v2 Invent pilot CSVs (enhanced_prompt, enhanced_completion)."""

import csv
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_amount import amounts_match, find_amounts_in_text
from check_strings_in_text import check_row as check_str_row
from normalize_labels import normalize_row, normalize_section8_row
from validate_schema import load_schema, validate_row


def extract_json_obj(text: str) -> dict | None:
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    try:
        obj = json.loads(m.group(0))
        return obj if isinstance(obj, dict) else None
    except json.JSONDecodeError:
        return None


def main():
    schema = load_schema()
    existing_msgs = set()
    for p in ["data/test.jsonl", "data/dev_v2.jsonl", "data/dev2_v2.jsonl"]:
        for l in open(p, encoding="utf-8"):
            if l.strip():
                existing_msgs.add(json.loads(l)["message"].strip().lower())
    for r in csv.DictReader(open("data/train_clean_v4_fixed_v2.csv", encoding="utf-8")):
        existing_msgs.add(r["prompt"].replace("Parse bank/UPI SMS to JSON:\n", "", 1).strip().lower())

    batches = [
        ("v2_pilot_hi_50", "hi"),
        ("v2_pilot_hinglish_50", "hinglish"),
        ("v2_pilot_failed_hardneg_50", "en"),
        ("v2_pilot_seen_banks_50", "en"),
    ]
    rng = random.Random(42)
    md = ["# v2 Pilot Review (200 Invent Rows)\n"]
    total_clean = 0

    for bname, lang in batches:
        path = Path(f"data/v2_pilot/{bname}.csv")
        raw_rows = list(csv.DictReader(open(path, encoding="utf-8")))
        parsed_rows = []
        for r in raw_rows:
            msg = (r.get("enhanced_prompt") or "").strip()
            out = extract_json_obj(r.get("enhanced_completion") or "")
            parsed_rows.append((msg, out))

        valid_json = [(m, o) for m, o in parsed_rows if o is not None]
        g_schema = sum(1 for m, o in valid_json if validate_row(o, schema) == [])
        g_str = sum(1 for m, o in valid_json if validate_row(o, schema) == [] and check_str_row(m, o) == [])
        g_amt = sum(
            1 for m, o in valid_json
            if validate_row(o, schema) == [] and (o.get("amount") is None or amounts_match(float(o["amount"]), find_amounts_in_text(m)))
        )
        g_ov = sum(1 for m, o in valid_json if m.lower() not in existing_msgs)
        clean = [
            (m, o) for m, o in valid_json
            if validate_row(o, schema) == []
            and check_str_row(m, o) == []
            and (o.get("amount") is None or amounts_match(float(o["amount"]), find_amounts_in_text(m)))
            and m.lower() not in existing_msgs
        ]
        ch1, ch2 = [], []
        for idx, (m, o) in enumerate(clean):
            g1 = normalize_row(m, o, bname, idx, ch1)
            normalize_section8_row(m, g1, bname, idx, ch2)
        rule_counts = Counter(x["rule_id"] for x in (ch1 + ch2))
        total_clean += len(clean)

        print(
            f"[{bname}] total={len(raw_rows)} | valid_json_obj={len(valid_json)} | "
            f"schema={g_schema}/{len(raw_rows)} | str={g_str}/{len(raw_rows)} | "
            f"amt={g_amt}/{len(raw_rows)} | no_overlap={g_ov}/{len(raw_rows)} | clean={len(clean)}"
        )
        print(f"  normalizer changes: {dict(rule_counts)}")

        md.append(f"## {bname} (`raw={len(raw_rows)}`, `valid_json={len(valid_json)}`, `schema={g_schema}`, `clean={len(clean)}`)\n")
        sample = rng.sample(raw_rows, min(15, len(raw_rows)))
        for i, r in enumerate(sample, 1):
            p_txt = (r.get("enhanced_prompt") or "").replace("\n", " ")[:220]
            c_txt = (r.get("enhanced_completion") or "").replace("\n", " ")[:220]
            md.append(f"{i}. **Prompt:** `{p_txt}`\n   - **Completion:** `{c_txt}`")
        md.append("")

    Path("results/v2/pilot_review.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\nTotal clean pilot rows across 200: {total_clean}/200")
    print("Wrote results/v2/pilot_review.md")


if __name__ == "__main__":
    main()
