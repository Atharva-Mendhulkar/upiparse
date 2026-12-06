#!/usr/bin/env python3
"""Task 1: Census for categories a-h. Task 2: Held-out family skeleton & 5-gram similarity audit."""

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

def load_all():
    datasets = {}
    t_rows = []
    with open("data/train_clean_v4_fixed_v2.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            t_rows.append((r["prompt"].replace("Parse bank/UPI SMS to JSON:\n", "", 1), json.loads(r["completion"])))
    datasets["train_v2"] = t_rows
    for name, p in [("dev_v2", "data/dev_v2.jsonl"), ("dev2_v2", "data/dev2_v2.jsonl")]:
        datasets[name] = [(r["message"], r["output"]) for r in (json.loads(l) for l in open(p, encoding="utf-8") if l.strip())]
    return datasets


def match_cats(msg: str, g: dict) -> list[str]:
    low = msg.lower()
    cats = []
    # a: minimum-balance warnings & balance-info alerts (without debit/credit)
    if (re.search(r"\b(minimum balance|min bal|below minimum|avl bal|available balance|balance is|bal is)\b|शेष राशि", low)
        and not re.search(r"\b(debited|credited|withdrawn|spent|paid|received|refund|failed|declined|autopay|mandate|नामांकित|जमा)\b", low)):
        cats.append("a_balance_alerts")
    # b: mandate/autopay registration/activation/reminder vs actual mandate debit
    if re.search(r"\b(mandate|autopay|auto-pay|e-mandate|standing instruction)\b|जनादेश", low):
        cats.append("b_mandate_notices_vs_debits")
    # c: service, SMS and annual fee debits
    if re.search(r"\b(sms charges?|annual fee|service charge|maintenance fee|penalty|monthly fee|मासिक.*शुल्क)\b", low):
        cats.append("c_fee_debits")
    # d: failed/declined that also say pending or will be refunded
    if (re.search(r"\b(failed|declined|unsuccessful)\b|विफल|असफल", low)
        and re.search(r"\b(pending|will be refunded|will be reversed|refunded within)\b|लंबित", low)):
        cats.append("d_failed_pending_or_will_refund")
    # e: missing reference number or incomplete text where amount and account are present
    if (re.search(r"(reference number is not available|संदर्भ संख्या उपलब्ध नहीं|incomplete sms|source unidentifiable)", low)
        and re.search(r"(rs\.?|inr|₹|\d{4})", low)):
        cats.append("e_missing_ref_or_incomplete")
    # f: cashback, refund, reversal, credit-back
    if re.search(r"\b(cashback|refund|reversal|reversed|credited back)\b|कैशबैक|रिफंड|वापस", low):
        cats.append("f_cashback_refund_reversal")
    # g: debits with no channel in text
    if g.get("result") == "parsed" and g.get("txn_type") == "debit":
        if not re.search(r"\b(upi|card|imps|neft|atm|netbanking|rtgs)\b|@|कार्ड|नेटबैंकिंग", low):
            cats.append("g_debit_no_channel")
    # h: credit card spend with available limit
    if re.search(r"\b(available limit|avl limit|credit limit|avail limit)\b", low) and re.search(r"\b(spent|debited|charged|card)\b", low):
        cats.append("h_cc_available_limit")
    return cats


def mask_skeleton(msg: str) -> str:
    s = msg.lower()
    s = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", "<DATE>", s)
    s = re.sub(r"\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b", "<DATE>", s)
    s = re.sub(r"\b\d{1,2}[-/\s](?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)(?:[-/\s,]*\d{2,4})?\b", "<DATE>", s)
    s = re.sub(r"(?:rs\.?|inr|₹)\s*[0-9,]+(?:\.\d{1,2})?", "<AMT>", s)
    s = re.sub(r"\b(?:xx+|x+)\d{4}\b", "<ACCT>", s)
    s = re.sub(r"\b[a-z0-9._-]+@[a-z]+\b", "<VPA>", s)
    s = re.sub(r"\b[a-z]*\d{4,}[a-z0-9]*\b", "<ID>", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def ngrams(text: str, n: int = 5) -> set[tuple[str, ...]]:
    toks = re.findall(r"\w+", text.lower())
    if len(toks) < n:
        return {tuple(toks)} if toks else set()
    return {tuple(toks[i:i+n]) for i in range(len(toks) - n + 1)}


def jaccard(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def main():
    datasets = load_all()
    print("=== TASK 1: CATEGORY CENSUS (a-h) ===")
    for cat in [
        "a_balance_alerts", "b_mandate_notices_vs_debits", "c_fee_debits",
        "d_failed_pending_or_will_refund", "e_missing_ref_or_incomplete",
        "f_cashback_refund_reversal", "g_debit_no_channel", "h_cc_available_limit",
    ]:
        print(f"\n--- {cat} ---")
        for ds_name, rows in datasets.items():
            counts = Counter()
            examples = defaultdict(list)
            for msg, g in rows:
                if cat in match_cats(msg, g):
                    if cat == "g_debit_no_channel":
                        lbl = f"channel={g.get('channel')}"
                    elif cat == "h_cc_available_limit":
                        lbl = f"balance_after={'null' if g.get('balance_after') is None else 'non_null'}"
                    else:
                        lbl = f"({g.get('result')}, {g.get('txn_type')})"
                    counts[lbl] += 1
                    if len(examples[lbl]) < 5:
                        examples[lbl].append(msg)
            print(f"  {ds_name}: {dict(counts)}")
            if ds_name in ("train_v2", "dev_v2"):
                for lbl, exs in examples.items():
                    for i, ex in enumerate(exs[:2], 1):
                        print(f"    [{ds_name} {lbl} #{i}] {ex}")

    # Task 2: Skeleton + 5-gram similarity of proposed held-out families vs ALL existing data
    all_existing_msgs = [m for rows in datasets.values() for m, _ in rows]
    existing_skels = [set(mask_skeleton(m).split()) for m in all_existing_msgs]
    existing_5g = [ngrams(m, 5) for m in all_existing_msgs]

    candidates = {
        "federal_bank_sms": "FedBank: Acct XX4812 debited with INR 1,450.00 on 18-May-24; Avl Bal INR 23,810.50. Info: UPI/P2M/4139102831/ZOMATO.",
        "indusind_bank_sms": "IndusInd Bank A/c *3921 debited for Rs 2,300.00 on 19-05-24 towards SWIGGY. Ref 4140291827. Avl Bal Rs 18,400.00.",
        "gpay_app_notif": "Google Pay: Paid ₹320.00 to Chai Point using HDFC Bank ••8812. Google transaction ID: CICAgKDR99102A.",
        "fastag_toll": "NETC FASTag: INR 115.00 deducted at Khalapur Toll Plaza on 20-05-2024 08:42 for MH02AB1234. Tag Bal: INR 485.00. Ref FT991827.",
        "emi_loan_alert": "Bajaj Finserv: EMI of Rs. 4,850.00 for Loan A/c XX7710 due on 05-Jun-2024 has been debited via NACH. Ref NACH881209.",
        "netbanking_compact": "TXN:IMPS|DR|INR 2200|AC:XX6677|MERCHANT:Myntra|DT:17-05-24|REF:6677889900|BAL:21300",
        "hinglish_sms_unseen": "A/c XX2231 se Rs.800 UPI dwara BigBasket ko gaya. Ref 1122334455 Baki rashi Rs.11,000",
        # Replacement candidates for netbanking_compact and hinglish_sms_unseen:
        "slice_simpl_bnpl": "slice: You spent ₹749.00 at Blinkit on 21-May-2024. Available credit limit: ₹14,251.00. Order ID SL992817.",
        "jupiter_fi_neobank": "Jupiter: ₹1,250.00 sent to rahul@okaxis from your Federal Bank A/c ••3041. UTR 414288192011. Updated balance: ₹9,420.00.",
        "rbl_bandhan_sms": "RBL Bank: Your A/c XX5510 is credited with Rs.18,500.00 on 22/05/2024 by NEFT Ref RBLN24052291. Clear Bal: Rs.41,200.00.",
    }

    print("\n=== TASK 2: HELD-OUT CANDIDATE SIMILARITY VS EXISTING DATA ===")
    for fam, ex in candidates.items():
        sk = set(mask_skeleton(ex).split())
        g5 = ngrams(ex, 5)
        max_sk = max(jaccard(sk, e) for e in existing_skels)
        max_5g = max(jaccard(g5, e) for e in existing_5g)
        flag = " [>0.5 REPLACE]" if max(max_sk, max_5g) > 0.5 else " [OK]"
        print(f"  {fam:22s} | max_skel={max_sk:.3f} | max_5gram={max_5g:.3f}{flag}")


if __name__ == "__main__":
    main()
