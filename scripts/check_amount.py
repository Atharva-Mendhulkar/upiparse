#!/usr/bin/env python3
"""Check that the labelled amount matches a number found in the message text.

Handles Indian number formats:
  - Rs, Rs., INR, ₹ prefixes
  - Lakh grouping: 1,00,000  (Indian) and 100,000 (Western)
  - Paise: 1250.50
  - No-decimal integers

Usage:
    python scripts/check_amount.py data/train.jsonl
    python scripts/check_amount.py data/test.jsonl --strict
"""

import argparse
import json
import re
import sys
from pathlib import Path

# Regex to find candidate numbers in message text.
# Matches digits with optional commas and optional decimal part.
NUMBER_RE = re.compile(r"[\d][,\d]*(?:\.\d+)?")

# Prefixes that signal a currency amount (used for context, not filtering)
CURRENCY_PREFIX_RE = re.compile(r"(?:Rs\.?|INR|₹)\s*", re.IGNORECASE)


def parse_indian_number(s: str) -> float | None:
    """Parse a number string with optional Indian-style commas."""
    try:
        cleaned = s.replace(",", "")
        return float(cleaned)
    except ValueError:
        return None


def find_amounts_in_text(text: str) -> list[float]:
    """Extract all plausible amounts from the message text."""
    amounts = []
    for match in NUMBER_RE.finditer(text):
        val = parse_indian_number(match.group())
        if val is not None and val > 0:
            amounts.append(val)
    return amounts


def amounts_match(labelled: float, found: list[float], tolerance: float = 0.01) -> bool:
    """Check if the labelled amount is close to any found amount."""
    for f in found:
        if abs(labelled - f) <= tolerance:
            return True
    return False


def main():
    parser = argparse.ArgumentParser(description="Check labelled amount matches text.")
    parser.add_argument("input", type=Path, help="Path to a JSONL file.")
    parser.add_argument("--strict", action="store_true", help="Exit with code 1 on any failure.")
    args = parser.parse_args()

    total = 0
    checked = 0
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

            output = row.get("output", row)

            # Only check parsed results with an amount or balance_after
            if output.get("result") != "parsed":
                continue
            labelled_amount = output.get("amount")
            labelled_bal = output.get("balance_after")
            if labelled_amount is None and labelled_bal is None:
                continue

            checked += 1
            message = row.get("message", "")
            found = find_amounts_in_text(message)

            row_bad = False
            if labelled_amount is not None and not amounts_match(labelled_amount, found):
                row_bad = True
                print(f"Line {lineno}: labelled amount {labelled_amount} not found in text")
            if labelled_bal is not None and not amounts_match(labelled_bal, found):
                row_bad = True
                print(f"Line {lineno}: labelled balance_after {labelled_bal} not found in text")
            if row_bad:
                failed += 1
                print(f"  Found amounts: {found}")
                print(f"  Message: {message[:120]}...")

    pct = ((checked - failed) / checked * 100) if checked else 0
    print(f"\n--- Amount check ---")
    print(f"Total rows:   {total}")
    print(f"Checked:      {checked} (parsed rows with amount)")
    print(f"Failed:       {failed}")
    print(f"Pass rate:    {pct:.1f}%")

    if args.strict and failed > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
