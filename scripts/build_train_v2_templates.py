#!/usr/bin/env python3
"""Build free template-based v2 training rows (HI, Hinglish, failed, hard-negatives) with skeleton audit <= 0.5."""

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
from normalize_labels import normalize_row, normalize_section8_row, verify_invariants
from v2_task1_task2_audit import mask_skeleton
from validate_schema import load_schema, validate_row


def parsed(txn_type, amount, channel=None, acct=None, cp=None, date=None, ref=None, bal=None):
    return {
        "result": "parsed", "reason": None, "txn_type": txn_type,
        "amount": amount, "currency": "INR", "channel": channel,
        "account_last4": acct, "counterparty": cp, "date": date,
        "reference_id": ref, "balance_after": bal,
    }


def non_txn(reason):
    return {
        "result": "not_transaction", "reason": reason, "txn_type": None,
        "amount": None, "currency": None, "channel": None,
        "account_last4": None, "counterparty": None, "date": None,
        "reference_id": None, "balance_after": None,
    }


def make_row(msg, out, family, lang, bank):
    return {
        "message": msg,
        "output": out,
        "family": family,
        "language": lang,
        "source": "template",
        "provenance": "author_approximation",
        "bank_or_issuer": bank,
        "generation_id": "train_v2_tmpl_01",
    }


def main():
    seen_banks = ["HDFC Bank", "SBI", "ICICI Bank", "Axis Bank", "Kotak Bank", "PNB", "Bank of Baroda", "Canara Bank", "IDFC First", "Yes Bank", "Paytm", "PhonePe"]
    merchants = ["Zomato", "Swiggy", "BigBasket", "Flipkart", "Amazon", "Uber", "Myntra", "Airtel", "Jio", "Blinkit", "DMart", "BookMyShow"]
    vpas = ["zomato@okaxis", "swiggy@ybl", "shop@paytm", "rahul@oksbi", "cab@okicici", "bill@upi"]
    dates = [("14-05-24", "2024-05-14"), ("22-Jun-24", "2024-06-22"), ("08/07/2024", "2024-07-08"), ("19-अक्टूबर-24", "2024-10-19"), ("15-NOV", None)]
    accts = ["1122", "3344", "5566", "7788", "9900", "2468", "1357", "4812", "6021", "8394"]

    rows = []

    # 1. Hindi Devanagari (~280 rows across registers, currencies, dates, seen banks)
    for i in range(280):
        bank = seen_banks[i % len(seen_banks)]
        ac = accts[i % len(accts)]
        d_txt, d_iso = dates[i % len(dates)]
        merch = merchants[i % len(merchants)]
        vpa = vpas[i % len(vpas)]
        amt = float(125 + i * 37)
        bal = float(9500 + i * 115)
        ref = f"HI{300100 + i}"
        curr = ["रु.", "रुपये", "₹", "INR"][i % 4]
        amt_s = f"{amt:,.2f}" if i % 2 == 0 else f"{int(amt):,}"
        bal_s = f"{bal:,.2f}"

        kind = i % 6
        if kind == 0:
            msg = f"{bank}: खाता XX{ac} से {d_txt} को UPI के माध्यम से {vpa} को {curr} {amt_s} डेबिट किए गए। संदर्भ {ref}। शेष {curr} {bal_s}।"
            out = parsed("debit", amt, "UPI", ac, vpa, d_iso, ref, bal)
            fam = "hindi_seen_upi_debit"
        elif kind == 1:
            msg = f"{bank}: आपके खाते XX{ac} में {d_txt} को IMPS द्वारा {curr} {amt_s} जमा हुए। संदर्भ {ref}। उपलब्ध शेष {curr} {bal_s}।"
            out = parsed("credit", amt, "IMPS", ac, None, d_iso, ref, bal)
            fam = "hindi_seen_credit"
        elif kind == 2:
            msg = f"{bank}: {d_txt} को कार्ड XX{ac} से {merch} पर {curr} {amt_s} का भुगतान विफल रहा। राशि वापस कर दी जाएगी। संदर्भ {ref}।"
            out = parsed("failed", amt, "CARD", ac, merch, d_iso, ref, None)
            fam = "hindi_seen_failed"
        elif kind == 3:
            msg = f"{bank} रिफंड सूचना: {merch} ऑर्डर की वापसी राशि {curr} {amt_s} आपके खाता XX{ac} में {d_txt} को प्राप्त हुई। संदर्भ संख्या: {ref}। कुल शेष: {curr} {bal_s}।"
            out = parsed("refund", amt, None, ac, merch, d_iso, ref, bal)
            fam = "hindi_seen_refund"
        elif kind == 4:
            msg = f"{bank}: ऑटो-पे ई-मैंडेट द्वारा खाता XX{ac} से {d_txt} को {merch} के लिए {curr} {amt_s} नामे हुए। संदर्भ {ref}।"
            out = parsed("mandate", amt, None, ac, merch, d_iso, ref, None)
            fam = "hindi_seen_mandate"
        else:
            msg = f"{bank} शेष सूचना: {d_txt} तक आपके खाता XX{ac} में उपलब्ध शेष {curr} {bal_s} है।"
            out = parsed("balance_alert", None, None, ac, None, d_iso, None, bal)
            fam = "hindi_seen_balance"
        rows.append(make_row(msg, out, fam, "hi", bank))

    # 2. Romanised Hinglish (~220 rows across seen banks & registers)
    for i in range(220):
        bank = seen_banks[i % len(seen_banks)]
        ac = accts[(i + 3) % len(accts)]
        d_txt, d_iso = dates[(i + 1) % 3]  # explicit year dates + mix
        if i % 5 == 4:
            d_txt, d_iso = "18-DEC", None
        merch = merchants[(i + 2) % len(merchants)]
        vpa = vpas[(i + 1) % len(vpas)]
        amt = float(210 + i * 41)
        bal = float(7400 + i * 95)
        ref = f"HG{400200 + i}"
        curr = ["Rs.", "INR", "₹"][i % 3]
        amt_s = f"{amt:,.2f}" if i % 2 == 0 else f"{int(amt)}"
        bal_s = f"{bal:,.2f}"

        kind = i % 5
        if kind == 0:
            msg = f"{bank}: A/c XX{ac} se {d_txt} ko {vpa} par {curr} {amt_s} UPI se kata hai. Ref {ref}. Baki bal {curr} {bal_s}."
            out = parsed("debit", amt, "UPI", ac, vpa, d_iso, ref, bal)
            fam = "hinglish_seen_upi_debit"
        elif kind == 1:
            msg = f"{bank}: Aapke A/c XX{ac} me {d_txt} ko NEFT se {curr} {amt_s} jama hua. Ref {ref}. Bal {curr} {bal_s}."
            out = parsed("credit", amt, "NEFT", ac, None, d_iso, ref, bal)
            fam = "hinglish_seen_credit"
        elif kind == 2:
            msg = f"{bank}: {merch} ko {curr} {amt_s} ka UPI payment A/c XX{ac} se fail ho gaya on {d_txt}. Ref {ref}."
            out = parsed("failed", amt, "UPI", ac, merch, d_iso, ref, None)
            fam = "hinglish_seen_failed"
        elif kind == 3:
            msg = f"{bank} Refund Alert: {merch} order ka {curr} {amt_s} aapke khate XX{ac} me {d_txt} ko wapas credit ho gaya hai. Txn ID: {ref}. Total Bal: {curr} {bal_s}."
            out = parsed("refund", amt, None, ac, merch, d_iso, ref, bal)
            fam = "hinglish_seen_refund"
        else:
            msg = f"{bank}: AutoPay mandate se {curr} {amt_s} A/c XX{ac} se {merch} ke liye kata on {d_txt}. Ref {ref}."
            out = parsed("mandate", amt, None, ac, merch, d_iso, ref, None)
            fam = "hinglish_seen_mandate"
        rows.append(make_row(msg, out, fam, "hinglish", bank))

    # 3. Extra EN failed/declined (~100 rows, including "will be refunded" & card declines)
    for i in range(100):
        bank = seen_banks[i % len(seen_banks)]
        ac = accts[(i + 5) % len(accts)]
        d_txt, d_iso = dates[i % 3]
        merch = merchants[(i + 4) % len(merchants)]
        amt = float(399 + i * 53)
        ref = f"FL{500300 + i}"
        if i % 3 == 0:
            msg = f"{bank}: Your UPI payment of Rs.{amt:,.2f} to {merch} from A/c XX{ac} on {d_txt} failed. Amount will be refunded in 3-5 days. Ref {ref}."
            ch = "UPI"
        elif i % 3 == 1:
            msg = f"{bank}: Card XX{ac} transaction of INR {amt:,.2f} at {merch} on {d_txt} was declined due to insufficient balance. Ref {ref}."
            ch = "CARD"
        else:
            msg = f"{bank}: IMPS transfer of ₹{amt:,.2f} from A/c XX{ac} on {d_txt} could not be completed. Ref {ref}."
            ch = "IMPS"
        out = parsed("failed", amt, ch, ac, merch if i % 3 != 2 else None, d_iso, ref, None)
        rows.append(make_row(msg, out, "en_seen_failed_declined", "en", bank))

    # 4. Hard negatives with amounts (OTP, KYC phishing, promos, bill-due, mandate notice, min-bal warning) (~140 rows across EN/HI/Hinglish)
    for i in range(140):
        bank = seen_banks[i % len(seen_banks)]
        ac = accts[(i + 7) % len(accts)]
        amt = int(500 + i * 110)
        kind = i % 7
        if kind == 0:
            msg = f"One Time Password ({bank}): Use {110000+i} to authorize payment of Rs.{amt:,} via Card XX{ac}. Valid 5 mins. Never disclose."
            lang = "en"
            reason = "otp_message"
        elif kind == 1:
            msg = f"{bank} Security Notice: Re-KYC verification required for savings A/c XX{ac}. Submit PAN online at https://rekyc-portal.example (fee Rs.{amt:,} waived)."
            lang = "en"
            reason = "kyc_phishing_alert"
        elif kind == 2:
            msg = f"{bank}: Minimum amount due of Rs.{amt:,} on Credit Card XX{ac} is pending. Pay by 25-Nov to avoid late charges."
            lang = "en"
            reason = "credit_card_bill_due_reminder"
        elif kind == 3:
            msg = f"{bank}: AutoPay mandate registered for Rs.{amt:,} on A/c XX{ac}. Next debit scheduled on 01-Dec-24."
            lang = "en"
            reason = "mandate_registration_notice"
        elif kind == 4:
            msg = f"{bank}: Your A/c XX{ac} balance is below minimum. Rs.{amt:,} penalty may apply. Maintain avg balance."
            lang = "en"
            reason = "minimum_balance_warning"
        elif kind == 5:
            msg = f"{bank} ऑफर: कार्ड XX{ac} पर रु. {amt:,} खर्च करें और 10% कैशबैक पाएं। नियम व शर्तें लागू।"
            lang = "hi"
            reason = "promo_cashback"
        else:
            msg = f"{bank}: Aapke Credit Card XX{ac} ka bill Rs.{amt:,} pending hai. 20-Nov tak pay karein."
            lang = "hinglish"
            reason = "credit_card_bill_due_reminder"
        rows.append(make_row(msg, non_txn(reason), "seen_hard_negatives", lang, bank))

    # Gates + normalizer + overlap + skeleton similarity vs test_v2_templates.jsonl
    schema = load_schema()
    existing_msgs = set()
    for p in ["data/test.jsonl", "data/dev_v2.jsonl", "data/dev2_v2.jsonl", "data/test_v2_templates.jsonl"]:
        for l in open(p, encoding="utf-8"):
            if l.strip():
                existing_msgs.add(json.loads(l)["message"].strip().lower())
    for r in csv.DictReader(open("data/train_clean_v4_fixed_v2.csv", encoding="utf-8")):
        existing_msgs.add(r["prompt"].replace("Parse bank/UPI SMS to JSON:\n", "", 1).strip().lower())

    heldout_skels = [set(mask_skeleton(json.loads(l)["message"]).split()) for l in open("data/test_v2_templates.jsonl", encoding="utf-8") if l.strip()]

    ch = []
    pairs = []
    max_skel_by_fam = Counter()
    for idx, r in enumerate(rows):
        m, o = r["message"], r["output"]
        assert validate_row(o, schema) == [], f"Schema fail {idx}: {validate_row(o, schema)}"
        assert check_str_row(m, o) == [], f"Str fail {idx}: {check_str_row(m, o)}"
        if o.get("amount") is not None:
            assert amounts_match(float(o["amount"]), find_amounts_in_text(m)), f"Amt fail {idx}"
        assert m.strip().lower() not in existing_msgs, f"Overlap {idx}: {m}"
        g1 = normalize_row(m, o, "train_v2_templates", idx, ch)
        g2 = normalize_section8_row(m, g1, "train_v2_templates", idx, ch)
        r["output"] = g2
        pairs.append((m, g2))
        sk = set(mask_skeleton(m).split())
        for hs in heldout_skels:
            sim = len(sk & hs) / len(sk | hs) if (sk | hs) else 0.0
            if sim > max_skel_by_fam[r["family"]]:
                max_skel_by_fam[r["family"]] = sim

    verify_invariants(pairs, ch, "train_v2_templates")
    for fam, sim in max_skel_by_fam.items():
        assert sim <= 0.50, f"Skeleton similarity > 0.50 for {fam}: {sim:.3f}"

    out_path = Path("data/train_v2_templates.jsonl")
    with open(out_path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"Wrote {len(rows)} rows to {out_path} (normalizer edits={len(ch)}, 0 overlaps, 0 invariant violations)")
    print("By language:", dict(Counter(r["language"] for r in rows)))
    print("By family:", dict(Counter(r["family"] for r in rows)))
    print("Max skeleton similarity vs held-out test_v2_templates:", {k: round(v, 3) for k, v in sorted(max_skel_by_fam.items())})
    print("\n15 random template rows:")
    for i, r in enumerate(random.Random(42).sample(rows, 15), 1):
        print(f"  {i:2d}. [{r['language']} | {r['family']}] {r['message']}")


if __name__ == "__main__":
    main()
