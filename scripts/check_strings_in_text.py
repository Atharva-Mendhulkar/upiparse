#!/usr/bin/env python3
"""Check that every string field in the output appears in the message text.

Rules from the plan:
  - account_last4, counterparty, reference_id must appear in the message,
    character for character apart from case.
  - A missing field is null, never an empty string and never a guess.

Usage:
    python scripts/check_strings_in_text.py data/train.jsonl
    python scripts/check_strings_in_text.py data/test.jsonl --strict
"""

import argparse
import json
import re
import sys
from pathlib import Path

STRING_FIELDS = ["account_last4", "counterparty", "reference_id"]
DATE_CUE_RE = re.compile(
    r"(\d{1,2}[/\-.]\d{1,2}|\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\b|जनवरी|फरवरी|मार्च|अप्रैल|मई|जून|जुलाई|अगस्त|सितंबर|अक्टूबर|नवंबर|दिसंबर)",
    re.IGNORECASE,
)


def check_row(message: str, output: dict) -> list[str]:
    """Return a list of problems for a single row."""
    problems = []
    if not message:
        problems.append("message is empty")
        return problems

    msg_lower = message.lower()

    for field in STRING_FIELDS:
        value = output.get(field)
        if value is None:
            continue
        if not isinstance(value, str):
            problems.append(f"{field}: expected string or null, got {type(value).__name__}")
            continue
        if value == "":
            problems.append(f"{field}: empty string instead of null")
            continue
        if value.lower() not in msg_lower:
            problems.append(f"{field}: \"{value}\" not found in message text")

    dt = output.get("date")
    if isinstance(dt, str) and dt and not DATE_CUE_RE.search(message):
        problems.append(f"date: \"{dt}\" has no date cue in message text")

    return problems


def main():
    parser = argparse.ArgumentParser(description="Check string fields appear in message text.")
    parser.add_argument("input", type=Path, help="Path to a JSONL file.")
    parser.add_argument("--strict", action="store_true", help="Exit with code 1 on any failure.")
    args = parser.parse_args()

    total = 0
    failed = 0

    with open(args.input) as f:
        for lineno, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            total += 1
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                print(f"Line {lineno}: invalid JSON")
                failed += 1
                continue

            message = row.get("message", "")
            output = row.get("output", row)

            # Only check parsed results (not_transaction and uncertain have no fields)
            if output.get("result") != "parsed":
                continue

            issues = check_row(message, output)
            if issues:
                failed += 1
                print(f"Line {lineno}:")
                for issue in issues:
                    print(f"  {issue}")

    checked = total  # all lines read
    pct = ((total - failed) / total * 100) if total else 0
    print(f"\n--- String-in-text check ---")
    print(f"Total rows: {total}")
    print(f"Failed:     {failed}")
    print(f"Pass rate:  {pct:.1f}%")

    if args.strict and failed > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
