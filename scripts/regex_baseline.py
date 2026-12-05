#!/usr/bin/env python3
"""Two-tier regex baseline for Indian bank SMS / UPI notification parsing.

Modes:
  - narrow: ~15 basic English SMS patterns (original minimal baseline)
  - strong: generic fallback patterns covering app-style, pipe-delimited,
            Hindi/Hinglish cues, and better hard-negative / ambiguity filters.

Usage:
    python scripts/regex_baseline.py data/test.jsonl -o results/regex_results.jsonl --mode strong
    python scripts/regex_baseline.py data/test.jsonl -o results/regex_narrow.jsonl --mode narrow
"""

import argparse
import json
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Shared extraction helpers
# ---------------------------------------------------------------------------

AMOUNT_RE = re.compile(
    r"(?:Rs\.?\s*|INR\s*|₹\s*)([\d,]+(?:\.\d{1,2})?)",
    re.IGNORECASE,
)

def parse_amount(s: str) -> float | None:
    try:
        return float(s.replace(",", ""))
    except (ValueError, TypeError):
        return None

ACCT_RE = re.compile(
    r"(?:A/?c|Acct|account|खाते|khate)\s*(?:no\.?\s*)?(?:ending\s+)?(?:XX|xx|\*\*|[*xX]+|:)?\s*(\d{4})\b",
    re.IGNORECASE,
)

CHANNEL_PATTERNS = [
    (re.compile(r"\bUPI\b|QuickUPI|BharatPay", re.IGNORECASE), "UPI"),
    (re.compile(r"\bIMPS\b", re.IGNORECASE), "IMPS"),
    (re.compile(r"\bNEFT\b", re.IGNORECASE), "NEFT"),
    (re.compile(r"\bATM\b", re.IGNORECASE), "ATM"),
    (re.compile(r"\bnet\s*banking\b|नेटबैंकिंग", re.IGNORECASE), "NETBANKING"),
    (re.compile(r"\b(?:debit|credit)\s*card\b|कार्ड|\bcard\b", re.IGNORECASE), "CARD"),
]

def detect_channel(text: str) -> str | None:
    for pat, channel in CHANNEL_PATTERNS:
        if pat.search(text):
            return channel
    return None

MONTH_MAP = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}
DATE_NUM_RE = re.compile(r"(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{2,4})")
DATE_MON_RE = re.compile(r"(\d{1,2})[- ](Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[- ](\d{2,4})", re.IGNORECASE)

def extract_date(text: str, strong: bool = False) -> str | None:
    if strong:
        m_mon = DATE_MON_RE.search(text)
        if m_mon:
            d, mon, y = int(m_mon.group(1)), MONTH_MAP[m_mon.group(2).lower()], m_mon.group(3)
            if len(y) == 2:
                y = "20" + y
            return f"{int(y):04d}-{mon:02d}-{d:02d}"
    m = DATE_NUM_RE.search(text)
    if not m:
        return None
    d, mo, y = m.group(1), m.group(2), m.group(3)
    if len(y) == 2:
        y = "20" + y
    try:
        d_int, mo_int, y_int = int(d), int(mo), int(y)
        if mo_int > 12 and d_int <= 12:
            d_int, mo_int = mo_int, d_int
        return f"{y_int:04d}-{mo_int:02d}-{d_int:02d}"
    except (ValueError, TypeError):
        return None

REF_RE = re.compile(
    r"(?:Ref\.?\s*(?:No\.?\s*)?|Reference\s*(?:No\.?\s*)?|UTR\s*(?:No\.?\s*)?|संदर्भ\s*|REF[:\s])[:\-]?\s*([A-Za-z0-9]{6,})",
    re.IGNORECASE,
)

def extract_ref(text: str) -> str | None:
    m = REF_RE.search(text)
    return m.group(1) if m else None

BALANCE_RE = re.compile(
    r"(?:(?:Avl\.?\s*|Available\s+|Clear\s+|उपलब्ध\s*|Baki\s*|Naya\s*|कुल\s*)?(?:Bal(?:ance)?|शेष|बैलेंस|rashi)|BAL\s*:)\s*(?:is\s*|hai\s*)?(?:Rs\.?\s*|INR\s*|₹\s*)?([\d,]+(?:\.\d{1,2})?)",
    re.IGNORECASE,
)

def extract_balance(text: str, strong: bool = False) -> float | None:
    if not strong:
        m = re.search(r"(?:(?:Avl\.?\s*)?Bal(?:ance)?|Available\s+Balance)\s*(?:is\s*)?(?:Rs\.?\s*|INR\s*|₹\s*)([\d,]+(?:\.\d{1,2})?)", text, re.IGNORECASE)
        return parse_amount(m.group(1)) if m else None
    # Avoid matching credit card "Avl limit" as balance_after
    if re.search(r"\bAvl\.?\s*(?:Credit\s*)?Limit\b", text, re.IGNORECASE):
        return None
    m = BALANCE_RE.search(text)
    return parse_amount(m.group(1)) if m else None

VPA_RE = re.compile(r"\b([a-zA-Z0-9._-]+@[a-zA-Z0-9]+)\b")
CP_PATTERNS_NARROW = [
    re.compile(r"(?:to|at|from|by)\s+([A-Za-z0-9@._\- ]{2,40})(?:\s+(?:on|via|ref|Ref|UPI|IMPS|NEFT)|\.|$)", re.IGNORECASE),
    re.compile(r"(?:VPA|vpa|UPI\s*ID)\s*[:\-]?\s*([a-z0-9._]+@[a-z]+)", re.IGNORECASE),
]
CP_PATTERNS_STRONG = [
    VPA_RE,
    re.compile(r"(?:Receiver|Sender|Paane wala|Bhejne wala|प्रेषक)\s*[:\-]\s*([A-Za-z0-9@._\- ]{2,35}?)(?:\.|।|\s+Ref|\s+Bal|$)", re.IGNORECASE),
    re.compile(r"(?:to|towards|at|from|by|for)\s+([A-Z0-9][A-Za-z0-9@._&+\- ]{2,35}?)(?:\s+(?:on|via|using|from|to|Ref|UTR|in|A/c|ko|par|se)\b|\.|।|$)"),
]

def extract_counterparty(text: str, strong: bool = False) -> str | None:
    pats = CP_PATTERNS_STRONG if strong else CP_PATTERNS_NARROW
    for pat in pats:
        m = pat.search(text)
        if m:
            cp = m.group(1).strip().rstrip(".।")
            if len(cp) >= 2 and not cp.lower().startswith(("a/c", "rs", "inr", "your ")):
                return cp
    return None

# ---------------------------------------------------------------------------
# Hard-negative & ambiguity detection
# ---------------------------------------------------------------------------

NOT_TXN_NARROW = [
    re.compile(r"\bOTP\b", re.IGNORECASE),
    re.compile(r"\bone.time\s*password\b", re.IGNORECASE),
    re.compile(r"\bverification\s*code\b", re.IGNORECASE),
    re.compile(r"\bpromo(?:tion|tional)?\b", re.IGNORECASE),
    re.compile(r"\bloan\s*(?:offer|approved|eligib)", re.IGNORECASE),
    re.compile(r"\bpre.?approved\b", re.IGNORECASE),
    re.compile(r"\bEMI\s*(?:due|reminder)\b", re.IGNORECASE),
    re.compile(r"\bbill\s*(?:due|payment\s*(?:due|reminder))\b", re.IGNORECASE),
    re.compile(r"\bminimum\s*(?:amount\s*)?due\b", re.IGNORECASE),
    re.compile(r"\bcongratulations?\b", re.IGNORECASE),
    re.compile(r"\bclaim\s*(?:your|now)\b", re.IGNORECASE),
]

NOT_TXN_STRONG = NOT_TXN_NARROW + [
    re.compile(r"\b(?:statement|e-statement|ई-स्टेटमेंट)\b", re.IGNORECASE),
    re.compile(r"\b(?:kyc|aadhaar|pan\s*is\s*not\s*linked|dispatch|maintenance|unavailable|band\s*rahega|बंद\s*रहेगा)\b", re.IGNORECASE),
    re.compile(r"\b(?:due\s+(?:on|by|in)|deya\s+hai|देय\s+है|baki\s+hai|बाकी\s+है|kategi|कटेगी)\b", re.IGNORECASE),
    re.compile(r"\b(?:cashback|discount|offer|bonanza|lottery|reward\s*points|कैशबैक|ऑफर|बधाई|badhai)\b", re.IGNORECASE),
    re.compile(r"\b(?:सत्यापन\s*कोड|लोन|बिना\s*किसी|नॉमिनी|पिन\s*बदल|pin\s*(?:was\s*changed|badal|set))\b", re.IGNORECASE),
    re.compile(r"\b(?:will\s+be\s+presented|scheduled\s+for|reminder|yaad\s+dilana|रिमाइंडर|चेतावनी|savdhaan)\b", re.IGNORECASE),
]

UNCERTAIN_STRONG = [
    re.compile(r"\.\.\.|\[truncated\]|cut\s*off", re.IGNORECASE),
    re.compile(r"\b(?:or|ya|या)\b.*(?:Rs\.?|INR|₹)", re.IGNORECASE),
    re.compile(r"(?:Rs\.?|INR|₹)\s*[\d,.]+\s*(?:/|or|ya|या)\s*(?:Rs\.?|INR|₹)", re.IGNORECASE),
    re.compile(r"\b(?:debit/credit|debited/credited|pending|under\s*review|status\s*(?:unknown|awaited)|स्पष्ट\s*नहीं|अटका|confirm\s*(?:nahi|karein))\b", re.IGNORECASE),
]

# ---------------------------------------------------------------------------
# Transaction type detection
# ---------------------------------------------------------------------------

TXN_NARROW = [
    (re.compile(r"\brefund(?:ed)?\b", re.IGNORECASE), "refund"),
    (re.compile(r"\bfail(?:ed|ure)\b", re.IGNORECASE), "failed"),
    (re.compile(r"\bmandate\b|\bauto.?pay\b", re.IGNORECASE), "mandate"),
    (re.compile(r"\bbalance\s*(?:is|:)\b", re.IGNORECASE), "balance_alert"),
    (re.compile(r"\bdebit(?:ed)?\b|\bwithdr(?:awn?|awal)\b|\bspent\b|\bpaid\b|\bsent\b|\bpurchase\b", re.IGNORECASE), "debit"),
    (re.compile(r"\bcredit(?:ed)?\b|\breceived\b|\bdeposit(?:ed)?\b", re.IGNORECASE), "credit"),
]

TXN_STRONG = [
    (re.compile(r"\brefund(?:ed)?\b|\breversal\b|\breversed\b|रिफंड|wapas", re.IGNORECASE), "refund"),
    (re.compile(r"\bfail(?:ed|ure)?\b|\bdeclined\b|didn't\s*go\s*through|असफल|fail\s*ho", re.IGNORECASE), "failed"),
    (re.compile(r"\bmandate\b|\bauto.?pay\b|मैंडेट", re.IGNORECASE), "mandate"),
    (re.compile(r"\b(?:available|clear|weekly)?\s*balance\s*(?:in|is|update|:)|kul\s+baki|शेष\s*राशि", re.IGNORECASE), "balance_alert"),
    (re.compile(r"\|DR\||\bdebit(?:ed)?\b|\bwithdr(?:awn?|awal)\b|\bspent\b|\bpaid\b|\bsent\b|\bcharged\b|\bpurchase\b|डेबिट|भेजे|निकाले|काटे|खर्च|bheje|nikale|kharch|bhara|kata", re.IGNORECASE), "debit"),
    (re.compile(r"\|CR\||\bcredit(?:ed)?\b|\breceived\b|\bdeposit(?:ed)?\b|जमा|प्राप्त|aaye|mile|jama", re.IGNORECASE), "credit"),
]


def parse_pipe_compact(text: str) -> dict | None:
    """Fast path for pipe-delimited netbanking_compact messages."""
    if not text.startswith("TXN:"):
        return None
    parts = text.split("|")
    if len(parts) < 4:
        return None
    ch_raw = parts[0].replace("TXN:", "").strip().upper()
    channel = ch_raw if ch_raw in {"UPI", "CARD", "IMPS", "NEFT", "ATM", "NETBANKING"} else None
    dir_raw = parts[1].strip().upper()
    txn_map = {"DR": "debit", "CR": "credit", "FAILED": "failed", "REFUND": "refund", "MANDATE": "mandate"}
    txn_type = txn_map.get(dir_raw)
    amt_m = AMOUNT_RE.search(parts[2])
    amount = parse_amount(amt_m.group(1)) if amt_m else None
    ac_m = re.search(r"AC:XX(\d{4})", text)
    account_last4 = ac_m.group(1) if ac_m else None
    counterparty = parts[4].strip() if len(parts) > 4 and not parts[4].startswith(("DT:", "REF:", "BAL:")) else None
    date = extract_date(text, strong=True)
    ref_m = re.search(r"REF:([A-Za-z0-9]+)", text)
    bal_m = re.search(r"BAL:([\d,]+(?:\.\d{1,2})?)", text)
    return {
        "result": "parsed",
        "reason": None,
        "txn_type": txn_type,
        "amount": amount,
        "currency": "INR",
        "channel": channel,
        "account_last4": account_last4,
        "counterparty": counterparty,
        "date": date,
        "reference_id": ref_m.group(1) if ref_m else None,
        "balance_after": parse_amount(bal_m.group(1)) if bal_m else None,
    }


def parse_message(text: str, mode: str = "strong") -> dict:
    strong = (mode == "strong")
    empty_fields = {
        "txn_type": None, "amount": None, "currency": None, "channel": None,
        "account_last4": None, "counterparty": None, "date": None,
        "reference_id": None, "balance_after": None,
    }

    if strong:
        pipe_res = parse_pipe_compact(text)
        if pipe_res:
            return pipe_res

    if strong:
        for pat in UNCERTAIN_STRONG:
            if pat.search(text):
                return {"result": "uncertain", "reason": "Ambiguous or truncated message.", **empty_fields}

    neg_pats = NOT_TXN_STRONG if strong else NOT_TXN_NARROW
    for pat in neg_pats:
        if pat.search(text):
            return {"result": "not_transaction", "reason": "Matched non-transaction pattern.", **empty_fields}

    txn_pats = TXN_STRONG if strong else TXN_NARROW
    txn_type = None
    for pat, t in txn_pats:
        if pat.search(text):
            txn_type = t
            break

    amounts = AMOUNT_RE.findall(text)
    if txn_type == "balance_alert" and strong and amounts:
        bal = extract_balance(text, strong=True) or parse_amount(amounts[0])
        acct_m = ACCT_RE.search(text)
        return {
            "result": "parsed", "reason": None, "txn_type": "balance_alert",
            "amount": None, "currency": "INR", "channel": None,
            "account_last4": acct_m.group(1) if acct_m else None,
            "counterparty": None, "date": extract_date(text, strong=True),
            "reference_id": None, "balance_after": bal,
        }

    if not amounts:
        return {"result": "uncertain", "reason": "No recognisable amount found.", **empty_fields}

    if txn_type is None:
        return {"result": "uncertain", "reason": "Cannot determine transaction type.", **empty_fields}

    acct_m = ACCT_RE.search(text)
    return {
        "result": "parsed",
        "reason": None,
        "txn_type": txn_type,
        "amount": parse_amount(amounts[0]),
        "currency": "INR",
        "channel": detect_channel(text),
        "account_last4": acct_m.group(1) if acct_m else None,
        "counterparty": extract_counterparty(text, strong=strong),
        "date": extract_date(text, strong=strong),
        "reference_id": extract_ref(text),
        "balance_after": extract_balance(text, strong=strong),
    }


def main():
    parser = argparse.ArgumentParser(description="Two-tier regex baseline for bank SMS parsing.")
    parser.add_argument("input", type=str, help="JSONL file or - for stdin.")
    parser.add_argument("-o", "--output", type=Path, help="Output JSONL with predictions.")
    parser.add_argument("--mode", choices=["narrow", "strong"], default="strong", help="Baseline tier.")
    args = parser.parse_args()

    lines = sys.stdin.readlines() if args.input == "-" else open(args.input).readlines()
    results = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        row = json.loads(line)
        msg = row.get("message", "")
        results.append({"message": msg, "output": row.get("output", {}), "prediction": parse_message(msg, mode=args.mode)})

    if args.output:
        with open(args.output, "w") as f:
            for r in results:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(f"Wrote {len(results)} ({args.mode}) predictions to {args.output}")
    else:
        for r in results:
            print(json.dumps(r, ensure_ascii=False))


if __name__ == "__main__":
    main()
