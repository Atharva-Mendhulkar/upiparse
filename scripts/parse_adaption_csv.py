#!/usr/bin/env python3
"""Convert Adaption CSV (enhanced_prompt, enhanced_completion) to UPIParse JSONL.

Usage:
    python scripts/parse_adaption_csv.py data/pilot_200_raw.csv -o data/pilot_200.jsonl
"""

import argparse
import csv
import json
import re
from pathlib import Path


def extract_json(text: str) -> dict | None:
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return None


def main():
    parser = argparse.ArgumentParser(description="Convert Adaption CSV to UPIParse JSONL.")
    parser.add_argument("input", type=Path, help="Input CSV from Adaption download.")
    parser.add_argument("-o", "--output", type=Path, required=True, help="Output JSONL.")
    args = parser.parse_args()

    rows_in = list(csv.DictReader(open(args.input)))
    written = 0
    failed = 0

    with open(args.output, "w") as out_f:
        for i, r in enumerate(rows_in):
            prompt = (r.get("enhanced_prompt") or r.get("original_prompt") or r.get("prompt") or "").strip()
            comp = (r.get("enhanced_completion") or r.get("original_completion") or r.get("completion") or "").strip()
            obj = extract_json(comp)
            if obj is None:
                failed += 1
                continue
            row_out = {"message": prompt, "output": obj}
            if r.get("target_language_code"):
                row_out["language"] = r["target_language_code"]
            out_f.write(json.dumps(row_out, ensure_ascii=False) + "\n")
            written += 1

    print(f"Converted {written}/{len(rows_in)} rows to {args.output} (JSON parse failures: {failed})")


if __name__ == "__main__":
    main()
