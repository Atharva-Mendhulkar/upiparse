#!/usr/bin/env python3
"""Deterministic v2 label normalizer (Parts 4-6) with strict post-normalization invariants."""

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eval import compute_metrics

MONTHS_EN = r"(?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|SEPT|OCT|NOV|DEC|JANUARY|FEBRUARY|MARCH|APRIL|JUNE|JULY|AUGUST|SEPTEMBER|OCTOBER|NOVEMBER|DECEMBER)"
MONTHS_HI = r"(?:जनवरी|फरवरी|मार्च|अप्रैल|मई|जून|जुलाई|अगस्त|सितंबर|अक्टूबर|नवंबर|दिसंबर)"
MONTHS_ALL = rf"(?:{MONTHS_EN}|{MONTHS_HI})"

# Step 1: Every format that carries a year
EXPLICIT_YEAR_DATE_RE = re.compile(
    rf"(?:\b(?:19|20)\d{{2}}[-/]\d{{1,2}}[-/]\d{{1,2}}(?:[T\s]\d{{1,2}}:\d{{2}}(?::\d{{2}})?)?\b"
    rf"|\b\d{{1,2}}[-/.]\d{{1,2}}[-/.](?:19|20)?\d{{2}}\b"
    rf"|\b\d{{1,2}}(?:st|nd|rd|th)?[-/.\s]+{MONTHS_ALL}[-/.\s,]+(?:19|20)?\d{{2}}\b"
    rf"|\b{MONTHS_EN}\s+\d{{1,2}}(?:st|nd|rd|th)?,?\s+(?:19|20)\d{{2}}\b)",
    re.I,
)

# Date-like token (for yearless dates like 26-JAN, 14 जनवरी, 12/10)
DATE_LIKE_RE = re.compile(
    rf"(?:\b\d{{1,2}}(?:st|nd|rd|th)?[-/\s]+{MONTHS_EN}\b|\b\d{{1,2}}[-/\s]+{MONTHS_HI}|\b\d{{1,2}}/\d{{1,2}}\b|\b{MONTHS_EN}\s+\d{{1,2}}\b)",
    re.I,
)

MERCHANT_TAG_RE = re.compile(r"MERCHANT:([^\|\n]+)", re.I)
ATM_CP_RE = re.compile(r"^(?:ATM[-/\s].*|.*\bATM\s+withdrawal\b.*|XX+\d{4})$", re.I)
BANK_NAME_RE = re.compile(r"^(?:SBI|HDFC|ICICI|AXIS|KOTAK|PNB|BOB|YES\s*BANK|IDFC|INDUSIND)(?:\s+BANK)?$", re.I)
MASKED_DIGITS_RE = re.compile(
    r"(?:XX+|x+|ending(?:\s+with)?\s+|card\s+(?:no\.?\s*)?(?:XX+|x+)?|a/c\s+(?:no\.?\s*)?(?:XX+|x+)?|acct\s+(?:XX+|x+)?|AC:XX)(\d{4})\b",
    re.I,
)

# Step 2: Hold rule (transaction context + hold word, excluding KYC/phishing/links/bill-due/fee)
MONEY_CONTEXT_RE = re.compile(
    r"\b(?:transaction|txn|payment|upi|transfer|remittance|debit|credited?|debited|amt|amount|rs\.?|inr)\b|₹|रुपये|लेन-देन|लेनदेन",
    re.I,
)
HOLD_WORD_RE = re.compile(r"\b(?:pending|on hold|temporary hold|under clearing|processing)\b|लंबित|प्रसंस्करण", re.I)
HOLD_EXCLUSION_RE = re.compile(
    r"\b(?:kyc|phishing|scam|minimum\s+(?:amount\s+)?due|total\s+due|bill\s+due|amount\s+due|pay\s+by|pay\s+now|avoid\s+(?:fees|charges|credit)|credit\s+score|processing\s+fee|suspend(?:ed)?|blocked)\b"
    r"|https?://|प्रसंस्करण\s*शुल्क|निलंबित|अवरुद्ध|केवाईसी|न्यूनतम",
    re.I,
)

FAILED_RE = re.compile(r"\b(?:failed|declined|unsuccessful|could not be completed|couldn't be completed)\b|विफल|असफल", re.I)
OTP_PROMO_RE = re.compile(r"\b(?:otp|one time password|pre-approved|cashback offer|kyc|e-statement|pin changed|dispatched|scam alert)\b", re.I)
AMT_RE = re.compile(r"(?:Rs\.?|INR|₹)\s*([0-9,]+(?:\.[0-9]{1,2})?)|([0-9,]+(?:\.[0-9]{1,2})?)\s*(?:Rs\.?|INR|रुपये)", re.I)
REF_RE = re.compile(r"\b(?:ref(?:erence)?(?:\s*(?:no|id))?[:\s#]*|संदर्भ[:\s]*)([A-Za-z0-9]{5,})\b", re.I)
NUM_IN_TEXT_RE = re.compile(r"\b\d[\d,]*(?:\.\d+)?\b")

TXN_FIELDS = [
    "txn_type", "amount", "currency", "channel",
    "account_last4", "counterparty", "date", "reference_id", "balance_after",
]


def infer_lang(msg: str) -> str:
    if re.search(r"[\u0900-\u097F]", msg):
        return "hi"
    if re.search(r"\b(hui|hua|huai|kiya|kar|se|ko|me|mein|hai|hain|aapke|khate|rupaye|nikale|bheje|mile|baki|dwara)\b", msg.lower()):
        return "hinglish"
    return "en"


def infer_channel(msg: str):
    low = msg.lower()
    if "upi" in low or "@" in msg:
        return "UPI"
    if "card" in low or "कार्ड" in msg:
        return "CARD"
    if "imps" in low:
        return "IMPS"
    if "neft" in low:
        return "NEFT"
    if "atm" in low:
        return "ATM"
    if "netbanking" in low or "नेटबैंकिंग" in msg:
        return "NETBANKING"
    return None


def is_transaction_hold(msg: str) -> bool:
    return bool(MONEY_CONTEXT_RE.search(msg) and HOLD_WORD_RE.search(msg) and not HOLD_EXCLUSION_RE.search(msg))


def amount_in_text(val: float, msg: str) -> bool:
    nums = [float(m.replace(",", "")) for m in NUM_IN_TEXT_RE.findall(msg)]
    return any(abs(n - float(val)) < 0.01 for n in nums)


def normalize_row(msg: str, orig: dict, file_name: str, row_idx: int, changes: list[dict]) -> dict:
    g = dict(orig)

    def set_field(rule_id: str, field: str, new_val):
        old_val = g.get(field)
        if old_val != new_val:
            changes.append({
                "file": file_name,
                "row_idx": row_idx,
                "rule_id": rule_id,
                "field": field,
                "old_value": json.dumps(old_val, ensure_ascii=False),
                "new_value": json.dumps(new_val, ensure_ascii=False),
            })
            g[field] = new_val

    # Rule 1: Transaction holds / pending -> uncertain (strictly guarded)
    if g.get("result") != "uncertain" and is_transaction_hold(msg):
        set_field("V2_RES_HOLD_UNCERTAIN", "result", "uncertain")
        set_field("V2_RES_HOLD_UNCERTAIN", "reason", "hold_or_pending")
        for f in TXN_FIELDS:
            set_field("V2_RES_HOLD_UNCERTAIN", f, None)
        return g

    # Rule 2: Failed/declined labelled not_transaction -> parsed(failed)
    if g.get("result") == "not_transaction" and FAILED_RE.search(msg) and not OTP_PROMO_RE.search(msg):
        m_amt = AMT_RE.search(msg)
        if m_amt:
            amt_str = (m_amt.group(1) or m_amt.group(2)).replace(",", "")
            set_field("V2_RES_FAILED_PARSED", "result", "parsed")
            set_field("V2_RES_FAILED_PARSED", "reason", None)
            set_field("V2_RES_FAILED_PARSED", "txn_type", "failed")
            set_field("V2_RES_FAILED_PARSED", "amount", float(amt_str))
            set_field("V2_RES_FAILED_PARSED", "currency", "INR")
            ch = infer_channel(msg)
            if ch:
                set_field("V2_RES_FAILED_PARSED", "channel", ch)
            m_acct = MASKED_DIGITS_RE.search(msg)
            if m_acct:
                set_field("V2_RES_FAILED_PARSED", "account_last4", m_acct.group(1))
            m_ref = REF_RE.search(msg)
            if m_ref:
                set_field("V2_RES_FAILED_PARSED", "reference_id", m_ref.group(1))

    if g.get("result") != "parsed":
        return g

    # Rule 3: Yearless date -> null (never infer a year); leave explicit-year dates untouched
    if g.get("date") is not None and not EXPLICIT_YEAR_DATE_RE.search(msg):
        if DATE_LIKE_RE.search(msg):
            set_field("V2_DATE_YEARLESS_NULL", "date", None)
        else:
            set_field("V2_DATE_UNGROUNDED_NULL", "date", None)

    # Rule 4: MERCHANT:<name> -> extract counterparty if null
    m_merch = MERCHANT_TAG_RE.search(msg)
    if m_merch and g.get("counterparty") is None:
        set_field("V2_CP_MERCHANT_TAG", "counterparty", m_merch.group(1).strip())

    # Rule 5: ATM location or standalone bank name is not a counterparty -> null
    cp = g.get("counterparty")
    if cp is not None:
        cp_s = str(cp).strip()
        if ATM_CP_RE.match(cp_s) or BANK_NAME_RE.match(cp_s):
            set_field("V2_CP_ATM_OR_BANK_NULL", "counterparty", None)

    # Rule 6: account_last4 includes card-identifying masked digits (and must be grounded)
    if g.get("account_last4") is None:
        m_acct = MASKED_DIGITS_RE.search(msg)
        if m_acct:
            set_field("V2_ACCT_CARD_OR_MASKED", "account_last4", m_acct.group(1))
    elif str(g["account_last4"]) not in msg:
        set_field("V2_ACCT_UNGROUNDED_NULL", "account_last4", None)

    # Rule 7: reference_id must appear as standalone token in message
    ref = g.get("reference_id")
    if ref is not None:
        ref_s = str(ref).strip()
        if not re.search(rf"(?<![A-Za-z0-9]){re.escape(ref_s)}(?![A-Za-z0-9])", msg, re.I):
            set_field("V2_REF_UNGROUNDED_NULL", "reference_id", None)

    return g


MIN_BAL_WARN_RE = re.compile(r"\b(?:below minimum|penalty may apply|maintain (?:avg|average|minimum) balance)\b", re.I)
MANDATE_NOTICE_RE = re.compile(r"\b(?:mandate|autopay|e-mandate|standing instruction)\b", re.I)
MANDATE_NO_MOVE_RE = re.compile(r"\b(?:registered|activated|active|cancelled|upcoming|scheduled|next date)\b", re.I)
MANDATE_DEBIT_RE = re.compile(r"\b(?:debited|deducted|executed|paid|processed)\b|नामे|नामांकित", re.I)
CASHBACK_REFUND_RE = re.compile(r"\b(?:cashback|refund(?:ed)?|revers(?:al|ed)|credited back)\b|कैशबैक|रिफंड|वापस", re.I)
PROMO_RE = re.compile(r"\b(?:offer|get \d+%|valid till|t&c apply|pre-approved|click here)\b|http://|https://", re.I)
EXPLICIT_OTHER_RAIL_RE = re.compile(r"\b(?:rtgs|ecs|nach|cheque|wallet)\b", re.I)
CHANNEL_MENTION_RE = re.compile(r"\b(?:upi|card|imps|neft|atm|netbanking|rtgs|ecs|nach|cheque|wallet)\b|@|कार्ड|नेटबैंकिंग|एटीएम", re.I)
CC_AVAIL_LIMIT_RE = re.compile(r"\b(?:available(?: credit)? limit|avl(?: credit)? limit|avail(?:able)? limit)\b", re.I)


def normalize_section8_row(msg: str, orig: dict, file_name: str, row_idx: int, changes: list[dict]) -> dict:
    """Draft Section 8 deterministic rules (8a-8h). Does not mutate orig."""
    g = dict(orig)
    low = msg.lower()

    def set_field(rule_id: str, field: str, new_val):
        old_val = g.get(field)
        if old_val != new_val:
            changes.append({
                "file": file_name,
                "row_idx": row_idx,
                "rule_id": rule_id,
                "field": field,
                "old_value": json.dumps(old_val, ensure_ascii=False),
                "new_value": json.dumps(new_val, ensure_ascii=False),
            })
            g[field] = new_val

    # 8a: Minimum-balance warnings -> not_transaction
    if g.get("result") != "not_transaction" and MIN_BAL_WARN_RE.search(msg) and not MANDATE_DEBIT_RE.search(msg):
        set_field("V2_SEC8A_MINBAL_WARN", "result", "not_transaction")
        set_field("V2_SEC8A_MINBAL_WARN", "reason", "minimum_balance_warning")
        for f in TXN_FIELDS:
            set_field("V2_SEC8A_MINBAL_WARN", f, None)
        return g

    # 8b: Mandate registration/activation/reminder (no money moved) -> not_transaction
    if g.get("result") == "parsed" and MANDATE_NOTICE_RE.search(msg) and MANDATE_NO_MOVE_RE.search(msg) and not MANDATE_DEBIT_RE.search(msg):
        set_field("V2_SEC8B_MANDATE_NOTICE", "result", "not_transaction")
        set_field("V2_SEC8B_MANDATE_NOTICE", "reason", "mandate_notice_no_money_moved")
        for f in TXN_FIELDS:
            set_field("V2_SEC8B_MANDATE_NOTICE", f, None)
        return g

    # 8c: Confirmed fee debits -> parsed(debit) (if labelled not_transaction without warning words)
    if (g.get("result") == "not_transaction"
        and re.search(r"\b(?:sms charges?|annual fee|service charge)\b|मासिक.*शुल्क", low)
        and MANDATE_DEBIT_RE.search(msg)
        and not MIN_BAL_WARN_RE.search(msg)
        and not PROMO_RE.search(msg)):
        m_amt = AMT_RE.search(msg)
        if m_amt:
            amt_str = (m_amt.group(1) or m_amt.group(2)).replace(",", "")
            set_field("V2_SEC8C_FEE_DEBIT", "result", "parsed")
            set_field("V2_SEC8C_FEE_DEBIT", "reason", None)
            set_field("V2_SEC8C_FEE_DEBIT", "txn_type", "debit")
            set_field("V2_SEC8C_FEE_DEBIT", "amount", float(amt_str))
            set_field("V2_SEC8C_FEE_DEBIT", "currency", "INR")

    # 8d: Failed/declined with "will be refunded/reversed" (without conflicting "pending") -> parsed(failed)
    if (g.get("result") == "uncertain"
        and FAILED_RE.search(msg)
        and re.search(r"\b(?:will be refunded|will be reversed|refunded within)\b|वापस कर दी जाएगी", low)
        and not re.search(r"\b(?:transaction pending|status pending)\b", low)):
        m_amt = AMT_RE.search(msg)
        if m_amt:
            amt_str = (m_amt.group(1) or m_amt.group(2)).replace(",", "")
            set_field("V2_SEC8D_FAILED_WILL_REFUND", "result", "parsed")
            set_field("V2_SEC8D_FAILED_WILL_REFUND", "reason", None)
            set_field("V2_SEC8D_FAILED_WILL_REFUND", "txn_type", "failed")
            set_field("V2_SEC8D_FAILED_WILL_REFUND", "amount", float(amt_str))
            set_field("V2_SEC8D_FAILED_WILL_REFUND", "currency", "INR")

    # 8e: Missing reference / incomplete text with clear amount & direction -> parsed
    if (g.get("result") in ("uncertain", "not_transaction")
        and re.search(r"(reference number is not available|संदर्भ संख्या उपलब्ध नहीं|source unidentifiable)", low)
        and AMT_RE.search(msg)
        and re.search(r"\b(?:debited|credited)\b|नामांकित|जमा", low)):
        m_amt = AMT_RE.search(msg)
        amt_str = (m_amt.group(1) or m_amt.group(2)).replace(",", "")
        tt = "credit" if re.search(r"\bcredited\b|जमा", low) else "debit"
        set_field("V2_SEC8E_MISSING_REF_PARSED", "result", "parsed")
        set_field("V2_SEC8E_MISSING_REF_PARSED", "reason", None)
        set_field("V2_SEC8E_MISSING_REF_PARSED", "txn_type", tt)
        set_field("V2_SEC8E_MISSING_REF_PARSED", "amount", float(amt_str))
        set_field("V2_SEC8E_MISSING_REF_PARSED", "currency", "INR")
        set_field("V2_SEC8E_MISSING_REF_PARSED", "reference_id", None)

    if g.get("result") != "parsed":
        return g

    # 8f: Completed cashback / refund / reversal / credit-back -> txn_type="refund"
    if g.get("txn_type") == "credit" and CASHBACK_REFUND_RE.search(msg) and not PROMO_RE.search(msg) and "rent refund" not in low:
        set_field("V2_SEC8F_CASHBACK_REFUND", "txn_type", "refund")

    # 8g: Debits with no channel in text -> channel=None (not OTHER unless explicit non-listed rail)
    if g.get("txn_type") in ("debit", "mandate") and g.get("channel") == "OTHER" and not EXPLICIT_OTHER_RAIL_RE.search(msg) and not CHANNEL_MENTION_RE.search(msg):
        set_field("V2_SEC8G_NO_CHANNEL_NULL", "channel", None)

    # 8h: Credit card spend with "available limit" -> balance_after=None
    if CC_AVAIL_LIMIT_RE.search(msg) and g.get("balance_after") is not None and not re.search(r"\b(?:avl bal|available balance|bal:|balance:)\b", low):
        set_field("V2_SEC8H_CC_LIMIT_NULL", "balance_after", None)

    return g


def verify_invariants(records: list[tuple[str, dict]], changes: list[dict], file_name: str):
    """Fail loudly if any post-normalization invariant is broken."""
    row_rules = defaultdict(set)
    for ch in changes:
        if ch["file"] == file_name:
            row_rules[int(ch["row_idx"])].add(ch["rule_id"])

    for idx, (msg, g) in enumerate(records):
        rules = row_rules[idx]
        # (a) No row that got V2_DATE_YEARLESS_NULL has a year-bearing date token in msg
        if "V2_DATE_YEARLESS_NULL" in rules:
            assert not EXPLICIT_YEAR_DATE_RE.search(msg), f"Invariant (a) broken in {file_name} row {idx}: {msg}"
        # (b) No row that got V2_RES_HOLD_UNCERTAIN has KYC, link or bill-due text
        if "V2_RES_HOLD_UNCERTAIN" in rules:
            assert not HOLD_EXCLUSION_RE.search(msg), f"Invariant (b) broken in {file_name} row {idx}: {msg}"
        # (c) Every non-null date, reference_id, account_last4 and amount is grounded in msg
        if g.get("date") is not None:
            assert EXPLICIT_YEAR_DATE_RE.search(msg) or DATE_LIKE_RE.search(msg), (
                f"Invariant (c-date) broken in {file_name} row {idx}: date={g['date']} | {msg}"
            )
        if g.get("reference_id") is not None:
            ref_s = str(g["reference_id"]).strip()
            assert re.search(rf"(?<![A-Za-z0-9]){re.escape(ref_s)}(?![A-Za-z0-9])", msg, re.I), (
                f"Invariant (c-ref) broken in {file_name} row {idx}: ref={ref_s} | {msg}"
            )
        if g.get("account_last4") is not None:
            assert str(g["account_last4"]) in msg, (
                f"Invariant (c-acct) broken in {file_name} row {idx}: acct={g['account_last4']} | {msg}"
            )
        if g.get("amount") is not None:
            assert amount_in_text(g["amount"], msg), (
                f"Invariant (c-amt) broken in {file_name} row {idx}: amt={g['amount']} | {msg}"
            )


def process_csv(in_path: Path, out_path: Path, changes: list[dict]) -> list[tuple[str, dict]]:
    out_rows = []
    pairs = []
    with open(in_path, encoding="utf-8") as f:
        for idx, row in enumerate(csv.DictReader(f)):
            msg = row["prompt"].replace("Parse bank/UPI SMS to JSON:\n", "", 1)
            orig = json.loads(row["completion"])
            norm = normalize_row(msg, orig, in_path.name, idx, changes)
            out_rows.append({"prompt": row["prompt"], "completion": json.dumps(norm, ensure_ascii=False)})
            pairs.append((msg, norm))
    verify_invariants(pairs, changes, in_path.name)
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["prompt", "completion"])
        w.writeheader()
        w.writerows(out_rows)
    return pairs


def process_jsonl(in_path: Path, out_path: Path, changes: list[dict]) -> list[dict]:
    out_rows = []
    pairs = []
    for idx, line in enumerate(open(in_path, encoding="utf-8")):
        if not line.strip():
            continue
        r = json.loads(line)
        norm = normalize_row(r["message"], r["output"], in_path.name, idx, changes)
        r_new = dict(r)
        r_new["output"] = norm
        out_rows.append(r_new)
        pairs.append((r["message"], norm))
    verify_invariants(pairs, changes, in_path.name)
    with open(out_path, "w", encoding="utf-8") as f:
        for r in out_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return out_rows


def main():
    changes: list[dict] = []
    train_pairs = process_csv(Path("data/train_clean_v4_fixed.csv"), Path("data/train_clean_v4_fixed_v2.csv"), changes)
    dev_v2 = process_jsonl(Path("data/dev.jsonl"), Path("data/dev_v2.jsonl"), changes)
    dev2_v2 = process_jsonl(Path("data/dev2.jsonl"), Path("data/dev2_v2.jsonl"), changes)
    print("ALL INVARIANTS PASSED WITH 0 VIOLATIONS.")

    changes_path = Path("results/v2/label_changes.csv")
    changes_path.parent.mkdir(parents=True, exist_ok=True)
    with open(changes_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["file", "row_idx", "rule_id", "field", "old_value", "new_value"])
        w.writeheader()
        w.writerows(changes)

    file_totals = {
        "train_clean_v4_fixed.csv": len(train_pairs),
        "dev.jsonl": len(dev_v2),
        "dev2.jsonl": len(dev2_v2),
    }
    print("\n=== Part 4: Change Counts per Rule per File ===")
    rule_rows = defaultdict(set)
    file_changed_rows = defaultdict(set)
    for ch in changes:
        rule_rows[(ch["file"], ch["rule_id"])].add(ch["row_idx"])
        file_changed_rows[ch["file"]].add(ch["row_idx"])

    for fname, tot in file_totals.items():
        print(f"\n{fname} (total={tot}, unique rows changed={len(file_changed_rows[fname])} = {len(file_changed_rows[fname])/tot*100:.1f}%):")
        for (fn, rid), idxs in sorted(rule_rows.items()):
            if fn == fname:
                pct = len(idxs) / tot * 100
                flag = "  [>5% REVIEW]" if pct > 5.0 else ""
                print(f"  {rid}: {len(idxs)} rows ({pct:.1f}%){flag}")

    # Part 5: Re-score Run A predictions against fixed dev_v2 + dev2_v2
    preds_rows = [json.loads(l) for l in open("results/v2/dev_preds.jsonl", encoding="utf-8")]
    preds = [r["prediction"] for r in preds_rows]
    orig_golds = [r["output"] for r in preds_rows]
    corr_golds = [r["output"] for r in dev_v2] + [r["output"] for r in dev2_v2]

    m_orig = compute_metrics(preds, orig_golds)
    m_corr = compute_metrics(preds, corr_golds)

    print("\n=== Part 5: Run A on Original vs Corrected Label-Normalized Dev (n=362) ===")
    print(f"Record EM:               orig={m_orig['record_exact_match']*100:.1f}% | corrected={m_corr['record_exact_match']*100:.1f}%")
    print(f"Crit-WbC (% of parsed):  orig={m_orig['wrong_but_confident_rate']*100:.1f}% | corrected={m_corr['wrong_but_confident_rate']*100:.1f}%")
    print(f"Any-Field Err (parsed):  orig={m_orig['any_field_error_rate_parsed']*100:.1f}% | corrected={m_corr['any_field_error_rate_parsed']*100:.1f}%")
    print("\nPer-field error rate (parsed->parsed):")
    for f in ["txn_type", "amount", "currency", "channel", "account_last4", "date", "reference_id", "balance_after", "counterparty"]:
        eo = (1.0 - m_orig[f"field_acc_{f}"]) * 100
        ec = (1.0 - m_corr[f"field_acc_{f}"]) * 100
        print(f"  {f:15s}: orig={eo:5.1f}% | corrected={ec:5.1f}%")

    # Part 6: Training set counts after normalisation
    print("\n=== Part 6: train_clean_v4_fixed_v2.csv Counts (n={}) ===".format(len(train_pairs)))
    lang_c = Counter(infer_lang(msg) for msg, _ in train_pairs)
    res_c = Counter(g.get("result") for _, g in train_pairs)
    tt_c = Counter((g.get("txn_type") or "none") for _, g in train_pairs)
    print("By language:", dict(lang_c))
    print("By result:", dict(res_c))
    print("By txn_type:", dict(tt_c))
    under_100 = [f"language:{k}={v}" for k, v in sorted(lang_c.items()) if v < 100] + [f"txn_type:{k}={v}" for k, v in sorted(tt_c.items()) if v < 100]
    print("Categories < 100 rows:", under_100)


def dry_run_section8(apply: bool = False):
    """Run Section 8 rules on *_v2 files; if apply=True, overwrite *_v2 files and append to label_changes.csv."""
    files = [
        ("train_clean_v4_fixed_v2.csv", Path("data/train_clean_v4_fixed_v2.csv")),
        ("dev_v2.jsonl", Path("data/dev_v2.jsonl")),
        ("dev2_v2.jsonl", Path("data/dev2_v2.jsonl")),
    ]
    explicit_non_enum_re = re.compile(
        r"\b(?:nach|ecs|rtgs|cheque|wallet|fastag|netc|bbps|ach|pos|imps|neft|upi|atm|card|netbanking)\b",
        re.I,
    )
    changes = []
    totals = {}
    corrected_data = {}
    for name, path in files:
        if path.suffix == ".csv":
            raw_rows = list(csv.DictReader(open(path, encoding="utf-8")))
            rows = [(r["prompt"].replace("Parse bank/UPI SMS to JSON:\n", "", 1), json.loads(r["completion"])) for r in raw_rows]
        else:
            raw_rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
            rows = [(r["message"], r["output"]) for r in raw_rows]
        totals[name] = len(rows)
        norm_rows = [(m, normalize_section8_row(m, g, name, i, changes)) for i, (m, g) in enumerate(rows)]
        verify_invariants(norm_rows, changes, name)
        for ch in changes:
            if ch["file"] == name and ch["rule_id"] == "V2_SEC8G_NO_CHANNEL_NULL":
                m_txt = rows[int(ch["row_idx"])][0]
                assert not explicit_non_enum_re.search(m_txt), f"8g invariant broken in {name} row {ch['row_idx']}: {m_txt}"
        corrected_data[name] = (path, raw_rows, norm_rows)

    print("SECTION 8 INVARIANTS PASSED WITH 0 VIOLATIONS (including 8g non-enum channel check).")
    rule_rows = defaultdict(set)
    for ch in changes:
        rule_rows[(ch["file"], ch["rule_id"])].add(ch["row_idx"])
    for name, tot in totals.items():
        print(f"\n{name} (total={tot}):")
        found = False
        for (fn, rid), idxs in sorted(rule_rows.items()):
            if fn == name:
                found = True
                print(f"  {rid}: {len(idxs)} rows ({len(idxs)/tot*100:.1f}%)")
        if not found:
            print("  0 rows changed")

    if apply:
        for name, (path, raw_rows, norm_rows) in corrected_data.items():
            if path.suffix == ".csv":
                out_csv = [{"prompt": r["prompt"], "completion": json.dumps(g, ensure_ascii=False)} for r, (_, g) in zip(raw_rows, norm_rows)]
                with open(path, "w", newline="", encoding="utf-8") as f:
                    w = csv.DictWriter(f, fieldnames=["prompt", "completion"])
                    w.writeheader()
                    w.writerows(out_csv)
            else:
                with open(path, "w", encoding="utf-8") as f:
                    for r, (_, g) in zip(raw_rows, norm_rows):
                        rn = dict(r)
                        rn["output"] = g
                        f.write(json.dumps(rn, ensure_ascii=False) + "\n")
        # Append to results/v2/label_changes.csv
        lc_path = Path("results/v2/label_changes.csv")
        existing_lc = list(csv.DictReader(open(lc_path, encoding="utf-8"))) if lc_path.exists() else []
        with open(lc_path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["file", "row_idx", "rule_id", "field", "old_value", "new_value"])
            w.writeheader()
            w.writerows(existing_lc + changes)
        print(f"\nApplied Section 8 changes ({len(changes)} field edits) and logged to {lc_path}.")


if __name__ == "__main__":
    if "--dry-run-sec8" in sys.argv:
        dry_run_section8(apply=False)
    elif "--apply-sec8" in sys.argv:
        dry_run_section8(apply=True)
    else:
        main()
