#!/usr/bin/env python3
"""Build the free template + hand-authored portion (224 rows) of data/test_v2.jsonl across 7 held-out families."""

import csv
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_amount import amounts_match, find_amounts_in_text
from check_strings_in_text import check_row as check_str_row
from normalize_labels import normalize_row, normalize_section8_row, verify_invariants
from validate_schema import load_schema, validate_row


def check_amount_row(msg: str, out: dict) -> list[str]:
    amt = out.get("amount")
    if amt is None:
        return []
    found = find_amounts_in_text(msg)
    return [] if amounts_match(float(amt), found) else [f"amount {amt} not in {found}"]


def make_row(msg, output, family, lang, source, bank, provenance="author_approximation", gen_id="test_v2_tmpl_01"):
    return {
        "message": msg,
        "output": output,
        "family": family,
        "language": lang,
        "source": source,
        "provenance": provenance,
        "bank_or_issuer": bank,
        "generation_id": gen_id,
    }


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


def unc(reason):
    return {
        "result": "uncertain", "reason": reason, "txn_type": None,
        "amount": None, "currency": None, "channel": None,
        "account_last4": None, "counterparty": None, "date": None,
        "reference_id": None, "balance_after": None,
    }


def main():
    rng = random.Random(2026)
    rows = []
    accts = ["4812", "3921", "8812", "7710", "3041", "6629", "1940", "5503"]
    dates = [("18-May-24", "2024-05-18"), ("22-Jun-24", "2024-06-22"), ("09-Jul-24", "2024-07-09"), ("14-Aug-24", "2024-08-14")]
    merchants = ["ZOMATO", "SWIGGY", "BLINKIT", "BIGBASKET", "AMAZON", "UBER", "DMART", "IRCTC"]

    for i in range(32):
        ac = accts[i % len(accts)]
        d_txt, d_iso = dates[i % len(dates)]
        merch = merchants[i % len(merchants)]
        amt = float(150 + i * 73)
        bal = float(12000 + i * 310)
        ref = f"REF{410000 + i * 17}"

        # 1. federal_bank_sms
        if i < 20:
            rows.append(make_row(
                f"FedBank: Acct XX{ac} debited with INR {amt:,.2f} on {d_txt}; Avl Bal INR {bal:,.2f}. Info: UPI/P2M/{ref}/{merch}.",
                parsed("debit", amt, "UPI", ac, merch, d_iso, ref, bal),
                "federal_bank_sms", "en", "template", "Federal Bank",
            ))
        elif i < 24:
            rows.append(make_row(
                f"FedBank: खाते XX{ac} से {d_txt} को UPI द्वारा {merch} को INR {amt:,.2f} डेबिट हुए। शेष INR {bal:,.2f}। संदर्भ {ref}।",
                parsed("debit", amt, "UPI", ac, merch, d_iso, ref, bal),
                "federal_bank_sms", "hi", "hand_authored", "Federal Bank",
            ))
        elif i < 28:
            rows.append(make_row(
                f"FedBank: A/c XX{ac} se Rs {amt:,.2f} {merch} ko UPI se kata on {d_txt}. Avl Bal Rs {bal:,.2f}. Ref {ref}.",
                parsed("debit", amt, "UPI", ac, merch, d_iso, ref, bal),
                "federal_bank_sms", "hinglish", "hand_authored", "Federal Bank",
            ))
        elif i < 30:
            rows.append(make_row(
                f"FedBank OTP: {100000+i} is your OTP for INR {amt:,.2f} txn on Acct XX{ac}. Do not share.",
                non_txn("otp_message"),
                "federal_bank_sms", "en", "template", "Federal Bank",
            ))
        else:
            rows.append(make_row(
                f"FedBank: INR {amt:,.2f} txn on Acct XX{ac} is on hold pending verification. Ref {ref}.",
                unc("hold_or_pending"),
                "federal_bank_sms", "en", "template", "Federal Bank",
            ))

        # 2. indusind_bank_sms
        if i < 20:
            rows.append(make_row(
                f"IndusInd Bank A/c *{ac} debited for Rs {amt:,.2f} on {d_txt} towards {merch}. Ref {ref}. Avl Bal Rs {bal:,.2f}.",
                parsed("debit", amt, None, ac, merch, d_iso, ref, bal),
                "indusind_bank_sms", "en", "template", "IndusInd Bank",
            ))
        elif i < 24:
            rows.append(make_row(
                f"IndusInd Bank: खाता *{ac} में {d_txt} को {merch} से Rs {amt:,.2f} रिफंड जमा हुए। संदर्भ {ref}। शेष Rs {bal:,.2f}।",
                parsed("refund", amt, None, ac, merch, d_iso, ref, bal),
                "indusind_bank_sms", "hi", "hand_authored", "IndusInd Bank",
            ))
        elif i < 28:
            rows.append(make_row(
                f"IndusInd A/c *{ac} me {merch} se Rs {amt:,.2f} refund aaya on {d_txt}. Ref {ref}. Bal Rs {bal:,.2f}.",
                parsed("refund", amt, None, ac, merch, d_iso, ref, bal),
                "indusind_bank_sms", "hinglish", "hand_authored", "IndusInd Bank",
            ))
        elif i < 30:
            rows.append(make_row(
                f"IndusInd Alert: Update KYC for A/c *{ac} to avoid block on Rs {amt:,.2f} limit. Visit https://indus-kyc.example",
                non_txn("kyc_phishing_alert"),
                "indusind_bank_sms", "en", "template", "IndusInd Bank",
            ))
        else:
            rows.append(make_row(
                f"IndusInd Bank A/c *{ac}: Rs {amt:,.2f} transfer is under clearing. Ref {ref}.",
                unc("hold_or_pending"),
                "indusind_bank_sms", "en", "template", "IndusInd Bank",
            ))

        # 3. gpay_app_notif
        if i < 20:
            rows.append(make_row(
                f"Google Pay: Paid ₹{amt:,.2f} to {merch} using Bank ••{ac} on {d_txt}. Google transaction ID: GP{ref}.",
                parsed("debit", amt, "UPI", ac, merch, d_iso, f"GP{ref}", None),
                "gpay_app_notif", "en", "template", "GPay",
            ))
        elif i < 24:
            rows.append(make_row(
                f"Google Pay: बैंक ••{ac} से {merch} को ₹{amt:,.2f} का भुगतान {d_txt} को पूरा हुआ। आईडी: GP{ref}।",
                parsed("debit", amt, "UPI", ac, merch, d_iso, f"GP{ref}", None),
                "gpay_app_notif", "hi", "hand_authored", "GPay",
            ))
        elif i < 28:
            rows.append(make_row(
                f"GPay: Bank ••{ac} se {merch} ko ₹{amt:,.2f} bheja on {d_txt}. Google transaction ID: GP{ref}.",
                parsed("debit", amt, "UPI", ac, merch, d_iso, f"GP{ref}", None),
                "gpay_app_notif", "hinglish", "hand_authored", "GPay",
            ))
        elif i < 30:
            rows.append(make_row(
                f"Google Pay: Refer a friend and earn ₹{int(amt)} cashback on your next UPI payment!",
                non_txn("promo_cashback"),
                "gpay_app_notif", "en", "template", "GPay",
            ))
        else:
            rows.append(make_row(
                f"Google Pay: Payment of ₹{amt:,.2f} to {merch} from ••{ac} is pending bank confirmation. ID GP{ref}.",
                unc("hold_or_pending"),
                "gpay_app_notif", "en", "template", "GPay",
            ))

        # 4. fastag_toll
        plaza = ["Khalapur Toll Plaza", "Kherki Daula Toll", "Attibele Toll", "Panipat Toll"][i % 4]
        veh = f"MH02AB{1000+i}"
        if i < 20:
            rows.append(make_row(
                f"NETC FASTag: INR {amt:,.2f} deducted at {plaza} on {d_txt} for {veh}. Tag Bal: INR {bal:,.2f}. Ref FT{ref}.",
                parsed("debit", amt, "OTHER", None, plaza, d_iso, f"FT{ref}", bal),
                "fastag_toll", "en", "template", "NETC FASTag",
            ))
        elif i < 24:
            rows.append(make_row(
                f"NETC FASTag: {veh} के लिए {plaza} पर {d_txt} को INR {amt:,.2f} काटे गए। टैग शेष: INR {bal:,.2f}। संदर्भ FT{ref}।",
                parsed("debit", amt, "OTHER", None, plaza, d_iso, f"FT{ref}", bal),
                "fastag_toll", "hi", "hand_authored", "NETC FASTag",
            ))
        elif i < 28:
            rows.append(make_row(
                f"FASTag: {veh} ke liye {plaza} par INR {amt:,.2f} kata on {d_txt}. Tag Bal INR {bal:,.2f}. Ref FT{ref}.",
                parsed("debit", amt, "OTHER", None, plaza, d_iso, f"FT{ref}", bal),
                "fastag_toll", "hinglish", "hand_authored", "NETC FASTag",
            ))
        elif i < 30:
            rows.append(make_row(
                f"NETC FASTag: Your tag balance for {veh} is INR {bal:,.2f} as on {d_txt}. Recharge soon.",
                parsed("balance_alert", None, "OTHER", None, None, d_iso, None, bal),
                "fastag_toll", "en", "template", "NETC FASTag",
            ))
        else:
            rows.append(make_row(
                f"NETC FASTag: Recharge of INR {amt:,.2f} for {veh} is pending update. Ref FT{ref}.",
                unc("hold_or_pending"),
                "fastag_toll", "en", "template", "NETC FASTag",
            ))

        # 5. emi_loan_alert
        lender = ["Bajaj Finserv", "HDFC Credila", "Tata Capital", "L&T Finance"][i % 4]
        if i < 20:
            rows.append(make_row(
                f"{lender}: EMI of Rs. {amt:,.2f} for Loan A/c XX{ac} on {d_txt} has been debited via NACH. Ref NACH{ref}.",
                parsed("mandate", amt, "OTHER", ac, lender, d_iso, f"NACH{ref}", None),
                "emi_loan_alert", "en", "template", lender,
            ))
        elif i < 24:
            rows.append(make_row(
                f"{lender}: ऋण खाता XX{ac} की Rs. {amt:,.2f} की EMI {d_txt} को NACH द्वारा डेबिट की गई। संदर्भ NACH{ref}।",
                parsed("mandate", amt, "OTHER", ac, lender, d_iso, f"NACH{ref}", None),
                "emi_loan_alert", "hi", "hand_authored", lender,
            ))
        elif i < 28:
            rows.append(make_row(
                f"{lender}: Loan A/c XX{ac} ki Rs. {amt:,.2f} EMI {d_txt} ko NACH se debit hui. Ref NACH{ref}.",
                parsed("mandate", amt, "OTHER", ac, lender, d_iso, f"NACH{ref}", None),
                "emi_loan_alert", "hinglish", "hand_authored", lender,
            ))
        elif i < 30:
            rows.append(make_row(
                f"{lender}: Reminder! Your EMI of Rs. {amt:,.2f} for Loan A/c XX{ac} is due on {d_txt}. Keep funds ready.",
                non_txn("emi_reminder"),
                "emi_loan_alert", "en", "template", lender,
            ))
        else:
            rows.append(make_row(
                f"{lender}: EMI debit of Rs. {amt:,.2f} for Loan A/c XX{ac} via NACH on {d_txt} failed. Ref NACH{ref}.",
                parsed("failed", amt, "OTHER", ac, lender, d_iso, f"NACH{ref}", None),
                "emi_loan_alert", "en", "template", lender,
            ))

        # 6. slice_simpl_bnpl
        bnpl = "slice" if i % 2 == 0 else "Simpl"
        if i < 20:
            rows.append(make_row(
                f"{bnpl}: You spent ₹{amt:,.2f} at {merch} on {d_txt}. Available credit limit: ₹{bal:,.2f}. Order ID SL{ref}.",
                parsed("debit", amt, "CARD", None, merch, d_iso, f"SL{ref}", None),
                "slice_simpl_bnpl", "en", "template", bnpl,
            ))
        elif i < 24:
            rows.append(make_row(
                f"{bnpl}: आपने {d_txt} को {merch} पर ₹{amt:,.2f} खर्च किए। उपलब्ध क्रेडिट सीमा: ₹{bal:,.2f}। ऑर्डर SL{ref}।",
                parsed("debit", amt, "CARD", None, merch, d_iso, f"SL{ref}", None),
                "slice_simpl_bnpl", "hi", "hand_authored", bnpl,
            ))
        elif i < 28:
            rows.append(make_row(
                f"{bnpl}: Aapne {merch} par {d_txt} ko ₹{amt:,.2f} kharch kiye. Available credit limit: ₹{bal:,.2f}. Order SL{ref}.",
                parsed("debit", amt, "CARD", None, merch, d_iso, f"SL{ref}", None),
                "slice_simpl_bnpl", "hinglish", "hand_authored", bnpl,
            ))
        elif i < 30:
            rows.append(make_row(
                f"{bnpl}: Your {bnpl} bill of ₹{amt:,.2f} is due on {d_txt}. Minimum amount due ₹100. Pay now.",
                non_txn("bnpl_bill_reminder"),
                "slice_simpl_bnpl", "en", "template", bnpl,
            ))
        else:
            rows.append(make_row(
                f"{bnpl}: Payment of ₹{amt:,.2f} at {merch} on {d_txt} failed. Order ID SL{ref}.",
                parsed("failed", amt, "CARD", None, merch, d_iso, f"SL{ref}", None),
                "slice_simpl_bnpl", "en", "template", bnpl,
            ))

        # 7. jupiter_fi_neobank
        vpa = f"{merch.lower()}@okaxis"
        if i < 20:
            rows.append(make_row(
                f"Jupiter: ₹{amt:,.2f} sent to {vpa} from your Federal Bank A/c ••{ac} on {d_txt}. UTR {ref}. Updated balance: ₹{bal:,.2f}.",
                parsed("debit", amt, "UPI", ac, vpa, d_iso, ref, bal),
                "jupiter_fi_neobank", "en", "template", "Jupiter",
            ))
        elif i < 24:
            rows.append(make_row(
                f"Jupiter: आपके खाते ••{ac} से {d_txt} को {vpa} पर ₹{amt:,.2f} भेजे गए। UTR {ref}। नया शेष: ₹{bal:,.2f}।",
                parsed("debit", amt, "UPI", ac, vpa, d_iso, ref, bal),
                "jupiter_fi_neobank", "hi", "hand_authored", "Jupiter",
            ))
        elif i < 28:
            rows.append(make_row(
                f"Jupiter: A/c ••{ac} se {vpa} ko ₹{amt:,.2f} bheja on {d_txt}. UTR {ref}. Updated balance: ₹{bal:,.2f}.",
                parsed("debit", amt, "UPI", ac, vpa, d_iso, ref, bal),
                "jupiter_fi_neobank", "hinglish", "hand_authored", "Jupiter",
            ))
        elif i < 30:
            rows.append(make_row(
                f"Fi Money: Earn ₹{int(amt)} Jewels cashback when you spend ₹5,000 this month. T&C apply.",
                non_txn("promo_cashback"),
                "jupiter_fi_neobank", "en", "template", "Fi Money",
            ))
        else:
            rows.append(make_row(
                f"Jupiter: Transfer of ₹{amt:,.2f} to {vpa} from A/c ••{ac} is pending confirmation. UTR {ref}.",
                unc("hold_or_pending"),
                "jupiter_fi_neobank", "en", "template", "Jupiter",
            ))

    # Run all gates + normalizer invariants
    schema = load_schema()
    ch = []
    pairs = []
    for idx, r in enumerate(rows):
        assert validate_row(r["output"], schema) == [], f"Schema fail {idx}: {validate_row(r['output'], schema)}"
        assert check_str_row(r["message"], r["output"]) == [], f"Str fail {idx}: {check_str_row(r['message'], r['output'])}"
        assert check_amount_row(r["message"], r["output"]) == [], f"Amt fail {idx}: {check_amount_row(r['message'], r['output'])}"
        g1 = normalize_row(r["message"], r["output"], "test_v2_templates", idx, ch)
        g2 = normalize_section8_row(r["message"], g1, "test_v2_templates", idx, ch)
        r["output"] = g2
        pairs.append((r["message"], g2))
    verify_invariants(pairs, ch, "test_v2_templates")

    out_path = Path("data/test_v2_templates.jsonl")
    with open(out_path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"Wrote {len(rows)} rows to {out_path} (normalizer edits={len(ch)})")
    print("By family:", dict(Counter(r["family"] for r in rows)))
    print("By language:", dict(Counter(r["language"] for r in rows)))
    print("By source:", dict(Counter(r["source"] for r in rows)))
    print("By provenance:", dict(Counter(r["provenance"] for r in rows)))
    hi_hing = Counter((r["family"], r["language"]) for r in rows if r["language"] in ("hi", "hinglish"))
    print("Hindi/Hinglish per held-out family:", dict(sorted(hi_hing.items())))


if __name__ == "__main__":
    main()
