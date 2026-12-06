#!/usr/bin/env python3
"""Part 1 (strict re-bucketing of dev+dev2 errors) and Part 2 (convention census)."""

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eval import record_exact_match

FIELDS_10 = [
    "result", "txn_type", "amount", "currency", "channel",
    "account_last4", "counterparty", "date", "reference_id", "balance_after",
]

YEARLESS_DATE_RE = re.compile(
    r"\b\d{1,2}[-/\s](?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|SEPT|OCT|NOV|DEC)\b(?!\s*[-/\s,]*\d{2,4})",
    re.I,
)
HI_YEARLESS_RE = re.compile(
    r"\b\d{1,2}\s+(?:जनवरी|फरवरी|मार्च|अप्रैल|मई|जून|जुलाई|अगस्त|सितंबर|अक्टूबर|नवंबर|दिसंबर)\b(?!\s+\d{2,4})"
)
EXPLICIT_YEAR_DATE_RE = re.compile(
    r"\b\d{1,2}[-/\s](?:\d{1,2}|JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|SEPT|OCT|NOV|DEC|अक्टूबर|जनवरी|फरवरी|मार्च|अप्रैल|मई|जून|जुलाई|अगस्त|सितंबर|नवंबर|दिसंबर)[-/\s,]*\d{2,4}\b",
    re.I,
)
MERCHANT_TAG_RE = re.compile(r"MERCHANT:([^\|\n]+)", re.I)
ATM_LOC_RE = re.compile(r"\bATM[-/\s]+[A-Z][A-Za-z0-9\s]{1,25}", re.I)
BANK_NAME_RE = re.compile(r"^(?:SBI|HDFC|ICICI|AXIS|KOTAK|PNB|BOB|YES\s*BANK|IDFC|INDUSIND)$", re.I)
CARD_RE = re.compile(r"\b(?:card|कार्ड)\b", re.I)
ACCT_RE = re.compile(r"\b(?:a/c|acct|account|ac:|खाते|खाता|khate|a/c\s*no)\b", re.I)
MASKED_DIGITS_RE = re.compile(r"(?:XX+|x+|ending(?:\s+with)?\s+|card\s+|a/c\s+|acct\s+|AC:XX)(\d{4})\b", re.I)
FAILED_RE = re.compile(r"\b(?:failed|declined|unsuccessful|could not be completed|couldn't be completed)\b|विफल|असफल", re.I)
HOLD_PENDING_RE = re.compile(r"\b(?:on hold|temporary hold|pending|under clearing|awaiting)\b|लंबित|प्रसंस्करण", re.I)
BAL_ALERT_RE = re.compile(r"\b(?:avl bal|available balance|balance is|bal is|maintain minimum balance)\b|शेष राशि", re.I)
OTP_PROMO_RE = re.compile(r"\b(?:otp|one time password|pre-approved|cashback offer|kyc|e-statement|pin changed|dispatched|scam alert)\b", re.I)


def norm_str(v):
    return None if v is None else str(v).strip().lower()


def field_equal(field: str, pv, gv) -> bool:
    if field in ("amount", "balance_after"):
        if pv is None and gv is None:
            return True
        if pv is None or gv is None:
            return False
        try:
            return abs(float(pv) - float(gv)) < 0.01
        except (TypeError, ValueError):
            return False
    if field == "counterparty":
        return norm_str(pv) == norm_str(gv)
    return pv == gv


def is_gold_wrong(msg: str, g: dict) -> tuple[bool, str]:
    """Judge gold ONLY from message text and LABELING_GUIDE.md (never from model prediction)."""
    gr = g.get("result")
    # 1. reference_id not in message
    ref = g.get("reference_id")
    if ref and str(ref).lower() not in msg.lower():
        return True, f"reference_id {ref!r} not in message"
    # 2. counterparty not in message
    cp = g.get("counterparty")
    if cp and str(cp).lower() not in msg.lower():
        return True, f"counterparty {cp!r} not in message"
    # 3. Failed/declined transaction labelled not_transaction (guide §2 says parsed/failed)
    if gr == "not_transaction" and FAILED_RE.search(msg) and not OTP_PROMO_RE.search(msg):
        return True, "failed/declined transaction labelled not_transaction"
    # 4. Hold/pending labelled not_transaction (guide §1 says uncertain)
    if gr == "not_transaction" and HOLD_PENDING_RE.search(msg):
        return True, "hold/pending labelled not_transaction"
    # 5. Clear debit/credit/mandate labelled not_transaction with 'uncertain_sms' or similar
    if gr == "not_transaction" and ("uncertain_sms" in str(g.get("reason", "")).lower() or "uncertain_transaction" in str(g.get("reason", "")).lower()):
        return True, f"not_transaction with reason={g.get('reason')!r}"
    # 6. Balance alert without debit/credit labelled not_transaction
    if gr == "not_transaction" and BAL_ALERT_RE.search(msg) and not OTP_PROMO_RE.search(msg):
        return True, "balance alert labelled not_transaction"
    # 7. Scam alert / non-transaction labelled parsed
    if gr == "parsed" and OTP_PROMO_RE.search(msg) and not g.get("amount"):
        return True, "non-transaction/scam alert labelled parsed"
    # 8. MERCHANT:<name> present in text but gold counterparty is null
    if gr == "parsed" and MERCHANT_TAG_RE.search(msg) and g.get("counterparty") is None:
        return True, "MERCHANT:<name> in text but counterparty=null"
    return False, ""


def has_copy_error(msg: str, g: dict, p: dict) -> bool:
    """True if predicted string is not a substring of msg, or a digit differs from gold value present in msg."""
    for f in ("counterparty", "reference_id", "account_last4"):
        pv = p.get(f)
        if pv is not None and str(pv).lower() not in msg.lower():
            return True
    for f in ("amount", "balance_after", "account_last4", "reference_id"):
        gv, pv = g.get(f), p.get(f)
        if gv is not None and pv is not None and not field_equal(f, pv, gv):
            # Check if gold digits are in msg
            g_digits = re.sub(r"\D", "", str(gv).split(".")[0])
            m_digits = re.sub(r"\D", "", msg)
            if g_digits and g_digits in m_digits:
                return True
    return False


def is_convention_disagreement(msg: str, g: dict, p: dict) -> bool:
    """Predicted value is defensible under LABELING_GUIDE.md, but gold uses another convention."""
    if g.get("result") != "parsed" or p.get("result") != "parsed":
        return False
    diffs = [f for f in FIELDS_10[1:] if not field_equal(f, p.get(f), g.get(f))]
    if not diffs:
        return False
    # Yearless date: gold null vs pred inferred year (or vice versa)
    if set(diffs) <= {"date"} and (YEARLESS_DATE_RE.search(msg) or HI_YEARLESS_RE.search(msg)) and not EXPLICIT_YEAR_DATE_RE.search(msg):
        return True
    # Channel null vs OTHER
    if set(diffs) <= {"channel"} and {g.get("channel"), p.get("channel")} == {None, "OTHER"}:
        return True
    # account_last4 on card-only or failed txn
    if set(diffs) <= {"account_last4"} and (g.get("account_last4") is None or p.get("account_last4") is None):
        return True
    # counterparty null vs ATM location / bank name / "ATM withdrawal"
    if "counterparty" in diffs and (g.get("counterparty") is None or p.get("counterparty") is None):
        cp_val = p.get("counterparty") or g.get("counterparty") or ""
        if ATM_LOC_RE.search(msg) or BANK_NAME_RE.match(cp_val.strip()) or "atm" in cp_val.lower():
            return True
    # Credit card available limit vs balance_after
    if "balance_after" in diffs and "limit" in msg.lower() and g.get("balance_after") is None:
        return True
    return False


def rebucket_errors(preds_path: Path, out_md: Path):
    rows = [json.loads(l) for l in open(preds_path)]
    wrong = [r for r in rows if not record_exact_match(r["prediction"], r["output"])]
    buckets = defaultdict(list)

    for r in wrong:
        msg, g, p = r["message"], r["output"], r["prediction"]
        gw, gw_reason = is_gold_wrong(msg, g)
        if gw:
            r["_reason"] = gw_reason
            buckets["(c) gold is wrong under LABELING_GUIDE.md"].append(r)
        elif has_copy_error(msg, g, p):
            buckets["(a) true copy error"].append(r)
        elif is_convention_disagreement(msg, g, p):
            buckets["(b) convention disagreement"].append(r)
        elif g.get("result") == "uncertain" or p.get("result") == "uncertain":
            buckets["(d) genuinely ambiguous message"].append(r)
        else:
            buckets["(e) model wrong"].append(r)

    md = [
        "# v2 Strict Error Re-Bucketing (`dev.jsonl` + `dev2.jsonl`)\n",
        f"Total wrong records: `{len(wrong)}` / `{len(rows)}`\n",
        "| Bucket | Count | % of Wrong | % of All |",
        "|---|---:|---:|---:|",
    ]
    for b in sorted(buckets.keys()):
        c = len(buckets[b])
        md.append(f"| {b} | {c} | {c/len(wrong)*100:.1f}% | {c/len(rows)*100:.1f}% |")

    for b in sorted(buckets.keys()):
        md.append(f"\n## {b} (`n={len(buckets[b])}`)\n")
        for idx, r in enumerate(buckets[b][:10], 1):
            diffs = []
            if r["prediction"].get("result") != r["output"].get("result"):
                diffs.append(f"result: {r['output'].get('result')} -> {r['prediction'].get('result')}")
            else:
                for f in FIELDS_10[1:]:
                    if not field_equal(f, r["prediction"].get(f), r["output"].get(f)):
                        diffs.append(f"{f}: {r['output'].get(f)!r} -> {r['prediction'].get(f)!r}")
            extra = f" | Gold issue: `{r['_reason']}`" if "_reason" in r else ""
            md.append(f"**{idx}. [{r['split']} | {r['language']} | {r['template_family']}]** Diff: `{', '.join(diffs)}`{extra}")
            md.append(f"- **Message:** `{r['message']}`")
            md.append(f"- **Gold:** `{json.dumps(r['output'], ensure_ascii=False)}`")
            md.append(f"- **Pred:** `{json.dumps(r['prediction'], ensure_ascii=False)}`\n")

    out_md.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {out_md}")
    for b in sorted(buckets.keys()):
        print(f"  {b}: {len(buckets[b])}")


def load_dataset(path: Path) -> list[tuple[str, dict]]:
    if path.suffix == ".csv":
        out = []
        with open(path, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                msg = row["prompt"].replace("Parse bank/UPI SMS to JSON:\n", "", 1)
                out.append((msg, json.loads(row["completion"])))
        return out
    else:
        return [(r["message"], r["output"]) for r in (json.loads(l) for l in open(path, encoding="utf-8") if l.strip())]


def run_census(out_md: Path):
    files = [
        ("train_clean_v4_fixed.csv", Path("data/train_clean_v4_fixed.csv")),
        ("dev.jsonl", Path("data/dev.jsonl")),
        ("dev2.jsonl", Path("data/dev2.jsonl")),
    ]
    results = {}
    for name, path in files:
        rows = load_dataset(path)
        c = Counter()
        c["total"] = len(rows)
        for msg, g in rows:
            gr = g.get("result")
            gt = g.get("txn_type")
            # Date: yearless
            if gr == "parsed" and (YEARLESS_DATE_RE.search(msg) or HI_YEARLESS_RE.search(msg)) and not EXPLICIT_YEAR_DATE_RE.search(msg):
                if g.get("date") is None:
                    c["date_yearless_null"] += 1
                else:
                    c["date_yearless_inferred"] += 1
            # Date: explicit year
            if gr == "parsed" and EXPLICIT_YEAR_DATE_RE.search(msg):
                if g.get("date") is not None:
                    c["date_explicit_extracted"] += 1
                else:
                    c["date_explicit_null"] += 1
            # Counterparty: MERCHANT:<name>
            if gr == "parsed" and MERCHANT_TAG_RE.search(msg):
                if g.get("counterparty") is not None:
                    c["cp_merchant_tag_extracted"] += 1
                else:
                    c["cp_merchant_tag_null"] += 1
            # Counterparty: ATM location
            if gr == "parsed" and ATM_LOC_RE.search(msg):
                if g.get("counterparty") is not None:
                    c["cp_atm_loc_extracted"] += 1
                else:
                    c["cp_atm_loc_null"] += 1
            # Counterparty: bank name
            if gr == "parsed" and g.get("counterparty") and BANK_NAME_RE.match(str(g["counterparty"]).strip()):
                c["cp_bank_name_extracted"] += 1
            # account_last4: card-only (Card mentioned, no A/c keyword)
            if gr == "parsed" and CARD_RE.search(msg) and not ACCT_RE.search(msg) and MASKED_DIGITS_RE.search(msg):
                if g.get("account_last4") is not None:
                    c["acct_card_only_extracted"] += 1
                else:
                    c["acct_card_only_null"] += 1
            # account_last4: account-prefixed
            if gr == "parsed" and ACCT_RE.search(msg) and MASKED_DIGITS_RE.search(msg):
                if g.get("account_last4") is not None:
                    c["acct_prefixed_extracted"] += 1
                else:
                    c["acct_prefixed_null"] += 1
            # result / txn_type: failed/declined
            if FAILED_RE.search(msg) and not OTP_PROMO_RE.search(msg):
                if gr == "parsed" and gt == "failed":
                    c["failed_parsed_failed"] += 1
                elif gr == "not_transaction":
                    c["failed_not_txn"] += 1
                elif gr == "uncertain":
                    c["failed_uncertain"] += 1
                else:
                    c["failed_other"] += 1
            # result: holds / pending
            if HOLD_PENDING_RE.search(msg):
                if gr == "uncertain":
                    c["hold_uncertain"] += 1
                elif gr == "not_transaction":
                    c["hold_not_txn"] += 1
                else:
                    c["hold_parsed"] += 1
            # reference_id not in message
            if g.get("reference_id") and str(g["reference_id"]).lower() not in msg.lower():
                c["ref_not_in_msg"] += 1
        results[name] = c

    keys = [
        ("Total rows", "total"),
        ("`date`: yearless → `null`", "date_yearless_null"),
        ("`date`: yearless → inferred `YYYY-MM-DD`", "date_yearless_inferred"),
        ("`date`: explicit year → extracted", "date_explicit_extracted"),
        ("`date`: explicit year → `null`", "date_explicit_null"),
        ("`counterparty`: `MERCHANT:<name>` → extracted", "cp_merchant_tag_extracted"),
        ("`counterparty`: `MERCHANT:<name>` → `null`", "cp_merchant_tag_null"),
        ("`counterparty`: ATM location in text → extracted", "cp_atm_loc_extracted"),
        ("`counterparty`: ATM location in text → `null`", "cp_atm_loc_null"),
        ("`counterparty`: standalone bank name extracted", "cp_bank_name_extracted"),
        ("`account_last4`: card-only digits → extracted", "acct_card_only_extracted"),
        ("`account_last4`: card-only digits → `null`", "acct_card_only_null"),
        ("`account_last4`: A/c-prefixed digits → extracted", "acct_prefixed_extracted"),
        ("`account_last4`: A/c-prefixed digits → `null`", "acct_prefixed_null"),
        ("`result`/`txn_type`: failed/declined → `parsed (failed)`", "failed_parsed_failed"),
        ("`result`/`txn_type`: failed/declined → `not_transaction`", "failed_not_txn"),
        ("`result`/`txn_type`: failed/declined → `uncertain`", "failed_uncertain"),
        ("`result`: hold/pending → `uncertain`", "hold_uncertain"),
        ("`result`: hold/pending → `not_transaction`", "hold_not_txn"),
        ("`result`: hold/pending → `parsed`", "hold_parsed"),
        ("`reference_id`: value not in message", "ref_not_in_msg"),
    ]

    md = [
        "# v2 Convention Census (`train_clean_v4_fixed.csv`, `dev.jsonl`, `dev2.jsonl`)\n",
        "| Convention / Pattern | `train_clean_v4_fixed.csv` | `dev.jsonl` | `dev2.jsonl` |",
        "|---|---:|---:|---:|",
    ]
    for label, k in keys:
        md.append(
            f"| {label} | {results['train_clean_v4_fixed.csv'][k]} | {results['dev.jsonl'][k]} | {results['dev2.jsonl'][k]} |"
        )
    out_md.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {out_md}")


if __name__ == "__main__":
    rebucket_errors(Path("results/v2/dev_preds.jsonl"), Path("results/v2/error_rebucket.md"))
    run_census(Path("docs/CONVENTION_CENSUS.md"))
