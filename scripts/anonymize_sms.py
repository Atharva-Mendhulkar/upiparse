#!/usr/bin/env python3
"""Local-only SMS anonymizer for real Indian bank/UPI messages.

Replaces account/card digits, rupee amounts, dates, OTPs/reference IDs,
phone numbers, UPI IDs, and counterparty names with format-preserving fakes.
Never logs, stores, or transmits raw input unless explicitly written to -o.

Usage:
    python scripts/anonymize_sms.py --demo
    python scripts/anonymize_sms.py --input raw_sms.txt -o anon_sms.txt
"""

import argparse
import hashlib
import re
import sys
from pathlib import Path

UPI_RE = re.compile(r"\b([a-zA-Z0-9._-]{2,})@([a-zA-Z0-9]{2,})\b")
PHONE_RE = re.compile(r"(?:\+91[-\s]?)?\b([6-9]\d{9})\b")
MASKED_NUM_RE = re.compile(r"\b([Xx*]{2,}\d{3,4})\b")
DATE_SLASH_RE = re.compile(r"\b(\d{1,2})([/\-.])(\d{1,2})\2(\d{2,4})\b")
DATE_MON_RE = re.compile(r"\b(\d{1,2})([-\s])(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\2(\d{2,4})\b", re.I)
AMOUNT_RE = re.compile(r"((?:Rs\.?|INR|₹)\s*)([\d,]+(?:\.\d{1,2})?)", re.I)
REF_RE = re.compile(r"\b((?:Ref\.?\s*(?:No\.?)?|UTR|Txn\s*ID|OTP|REF)[:\s#-]*)\s*([A-Za-z0-9]{4,})\b", re.I)
LONG_DIGITS_RE = re.compile(r"\b(\d{5,})\b")
CP_RE = re.compile(r"\b((?:to|from|at|towards|by)\s+)([A-Z][A-Za-z0-9 &._-]{2,28}?)(?=\s+(?:on|via|using|Ref|UTR|Avl|Bal|is|for)\b|[.,।]|$)")

FAKE_NAMES = ["Aarav Mehta", "Priya Nair", "Rohan Kulkarni", "Sneha Iyer", "Vikram Joshi", "Neha Verma"]
FAKE_MERCHANTS = ["GREEN GROCER", "METRO MART", "CITY CAFE", "QUICK PHARMACY", "SUNSHINE BOOKS", "URBAN BAKERY"]
FAKE_BANKS = ["SampleBank", "MockBank", "DemoBank", "TestBank"]
BANK_RE = re.compile(r"\b(?:HDFC|ICICI|SBI|AXIS|KOTAK|PNB|BOB|YES\s*BANK|INDUSIND|IDFC|FEDERAL|CANARA|UNION\s*BANK)\b", re.I)


def _det_int(seed: str, mod: int) -> int:
    return int(hashlib.sha256(seed.encode("utf-8")).hexdigest()[:8], 16) % mod


def _fake_digits(orig: str) -> str:
    h = hashlib.sha256(orig.encode("utf-8")).hexdigest()
    out = []
    idx = 0
    for ch in orig:
        if ch.isdigit():
            d = str((int(h[idx % len(h)], 16) + int(ch) + 3) % 10)
            if idx == 0 and d == "0" and len(orig) > 1:
                d = "4"
            out.append(d)
            idx += 1
        else:
            out.append(ch)
    return "".join(out)


def anonymize_text(text: str) -> str:
    """Anonymize a single SMS/notification while preserving formatting."""
    s = BANK_RE.sub(lambda m: FAKE_BANKS[_det_int(m.group(0).lower(), len(FAKE_BANKS))], text)
    s = UPI_RE.sub(lambda m: f"user{_det_int(m.group(1), 9000)+1000}@fakeupi", s)
    s = PHONE_RE.sub(lambda m: "9" + _fake_digits(m.group(1))[1:], s)
    s = MASKED_NUM_RE.sub(lambda m: re.sub(r"\d", lambda d: _fake_digits(d.group(0)), m.group(1)), s)
    s = DATE_SLASH_RE.sub(lambda m: f"{(_det_int(m.group(0), 28)+1):02d}{m.group(2)}{(_det_int(m.group(0)+'m', 12)+1):02d}{m.group(2)}{m.group(4)}", s)
    s = DATE_MON_RE.sub(lambda m: f"{(_det_int(m.group(0), 28)+1):02d}{m.group(2)}{m.group(3)}{m.group(2)}{m.group(4)}", s)
    s = AMOUNT_RE.sub(lambda m: m.group(1) + _fake_digits(m.group(2)), s)
    s = REF_RE.sub(lambda m: m.group(1) + _fake_digits(m.group(2)), s)
    s = LONG_DIGITS_RE.sub(lambda m: _fake_digits(m.group(1)), s)

    def _cp_sub(m):
        val = m.group(2).strip()
        if any(w in val.lower() for w in ("a/c", "acct", "account", "card", "upi", "imps", "neft", "atm")):
            return m.group(0)
        pool = FAKE_MERCHANTS if val.isupper() else FAKE_NAMES
        return m.group(1) + pool[_det_int(val, len(pool))]

    s = CP_RE.sub(_cp_sub, s)
    return s


def main():
    p = argparse.ArgumentParser(description="Locally anonymize bank/UPI SMS messages.")
    p.add_argument("--input", type=Path, help="Input text file (one SMS per line).")
    p.add_argument("-o", "--output", type=Path, help="Output anonymized file.")
    p.add_argument("--demo", action="store_true", help="Run self-test on invented synthetic examples only.")
    args = p.parse_args()

    if args.demo:
        demos = [
            "HDFC Bank: Rs.1,450.00 debited from A/c XX4812 on 14/11/26 to ramesh.tea@okaxis via UPI. Ref 631122334455. Avl Bal Rs.28,340.50.",
            "ICICI Bank Card XX9931 spent INR 3,299 at STARBUCKS MUMBAI on 02-Nov-26. Call 9876543210 if not you.",
            "482910 is your OTP for Rs.12,500 transfer on SBI NetBanking. Do not share.",
        ]
        for i, d in enumerate(demos, 1):
            print(f"[{i}] IN : {d}")
            print(f"    OUT: {anonymize_text(d)}")
        return

    if not args.input:
        sys.exit("Provide --input <file> or --demo")

    lines = [anonymize_text(l.rstrip("\n")) for l in open(args.input) if l.strip()]
    out_text = "\n".join(lines) + "\n"
    if args.output:
        args.output.write_text(out_text)
        print(f"Wrote {len(lines)} anonymized lines to {args.output}")
    else:
        sys.stdout.write(out_text)


if __name__ == "__main__":
    main()
