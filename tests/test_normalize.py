#!/usr/bin/env python3
"""Unit tests for v2 label normalization rules (>=12 positive and >=12 negative cases per rule)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from normalize_labels import normalize_row


def parsed_base(**kw):
    d = {
        "result": "parsed", "reason": None, "txn_type": "debit", "amount": 500.0,
        "currency": "INR", "channel": "UPI", "account_last4": "1234",
        "counterparty": None, "date": "2024-01-26", "reference_id": None, "balance_after": None,
    }
    d.update(kw)
    return d


def not_txn_base(reason="non_txn"):
    return {
        "result": "not_transaction", "reason": reason, "txn_type": None, "amount": None,
        "currency": None, "channel": None, "account_last4": None,
        "counterparty": None, "date": None, "reference_id": None, "balance_after": None,
    }


def run_case(name: str, msg: str, orig: dict, check_fn) -> bool:
    changes = []
    out = normalize_row(msg, orig, "test", 0, changes)
    ok = check_fn(out, changes)
    print(f"{'PASS' if ok else 'FAIL'}: {name}")
    if not ok:
        print(f"  msg={msg!r}\n  out={out}\n  changes={changes}")
    return ok


def main():
    passed = 0
    total = 0

    # --- V2_DATE_YEARLESS_NULL: 12 positive cases (yearless date -> nulled) ---
    date_pos = [
        ("pos_date_01_dd_mmm", "Debit of Rs 21000.00 from XX3344 on 26-JAN. Bal Rs 5000.00.", parsed_base(date="2024-01-26", account_last4="3344", amount=21000.0)),
        ("pos_date_02_dd_oct", "Debit of Rs 6200.00 from XX2211 on 20-OCT. Bal Rs 8900.00.", parsed_base(date="2023-10-20", account_last4="2211", amount=6200.0)),
        ("pos_date_03_dd_oct_lower", "A/c XX1102 debited for Rs 250.00 on 24-Oct. Bal: Rs 1,100", parsed_base(date="2023-10-24", account_last4="1102", amount=250.0)),
        ("pos_date_04_dd_oct_15", "A/c XX8812 debited for ₹1,200.00 on 15-Oct. Bal: ₹10,450.00", parsed_base(date="2023-10-15", account_last4="8812", amount=1200.0)),
        ("pos_date_05_date_colon", "A/c XX9012 debited for Rs 1,500.00. Date: 18-Oct.", parsed_base(date="2023-10-18", account_last4="9012", amount=1500.0)),
        ("pos_date_06_hi_feb", "आपका खाता XX4455 01-FEB को ATM GUWAHATI पर Rs 380.00 से नामांकित किया गया है।", parsed_base(date="2024-02-01", account_last4="4455", amount=380.0)),
        ("pos_date_07_hi_oct", "12-अक्टूबर को ICICI के ATM से खाता XX3388 से INR 250 नामांकित किए गए।", parsed_base(date="2023-10-12", account_last4="3388", amount=250.0)),
        ("pos_date_08_hi_jan", "14 जनवरी को गैस बिल के लिए XX4455 से 3800.00 रुपये का भुगतान।", parsed_base(date="2024-01-14", account_last4="4455", amount=3800.0)),
        ("pos_date_09_dd_slash_mm", "Rs 500.00 debited from A/c XX1234 on 12/10. Ref 991122.", parsed_base(date="2023-10-12")),
        ("pos_date_10_ordinal", "Paid Rs 900 from A/c XX1234 on 5th Nov to Zomato.", parsed_base(date="2023-11-05", amount=900.0)),
        ("pos_date_11_mon_dd", "Credited Rs 4000 to A/c XX1234 on Nov 14 via IMPS.", parsed_base(txn_type="credit", date="2023-11-14", amount=4000.0)),
        ("pos_date_12_space_mmm", "INR 750 debited from A/c XX1133 via ATM on 12 OCT.", parsed_base(date="2023-10-12", account_last4="1133", amount=750.0)),
    ]
    for name, msg, orig in date_pos:
        total += 1
        passed += run_case(name, msg, orig, lambda o, c: o["date"] is None and any(x["rule_id"] == "V2_DATE_YEARLESS_NULL" for x in c))

    # --- V2_DATE_YEARLESS_NULL: 12 negative cases (explicit year -> preserved!) ---
    date_neg = [
        ("neg_date_01_iso", "Transaction failed: Your UPI payment of ₹ 2,500.00 to zomato@hdfcbk on 2023-12-20 was unsuccessful.", parsed_base(txn_type="failed", date="2023-12-20", amount=2500.0, account_last4=None)),
        ("neg_date_02_iso_2", "Transaction Alert: ₹450.00 debited from A/c 0923 via UPI on 2023-12-01.", parsed_base(date="2023-12-01", account_last4="0923", amount=450.0)),
        ("neg_date_03_iso_dev2", "Your UPI payment of ₹450.00 to Zomato was successful. Transaction ID: 4012938471. Date: 2023-11-01", parsed_base(date="2023-11-01", amount=450.0, account_last4=None)),
        ("neg_date_04_yyyy_slash", "Rs 800 debited from A/c XX1234 on 2024/05/15 via UPI.", parsed_base(date="2024-05-15", amount=800.0)),
        ("neg_date_05_dd_mm_yyyy", "Rs 500 debited from A/c XX1234 on 20-10-2023 via UPI.", parsed_base(date="2023-10-20")),
        ("neg_date_06_dd_slash_yyyy", "Rs 500 debited from A/c XX1234 on 20/10/2023 via UPI.", parsed_base(date="2023-10-20")),
        ("neg_date_07_dd_dot_yyyy", "Rs 500 debited from A/c XX1234 on 20.10.2023 via UPI.", parsed_base(date="2023-10-20")),
        ("neg_date_08_dd_mm_yy", "Rs 500 debited from A/c XX1234 on 20-10-23 via UPI.", parsed_base(date="2023-10-20")),
        ("neg_date_09_dd_slash_yy", "Rs 500 debited from A/c XX1234 on 16/05/24 via UPI.", parsed_base(date="2024-05-16")),
        ("neg_date_10_dd_dot_yy", "Rs 500 debited from A/c XX1234 on 16.05.24 via UPI.", parsed_base(date="2024-05-16")),
        ("neg_date_11_dd_mmm_yy", "Credit Card XX1100: Rs.12,000.00 spent at IKEA on 30-May-24.", parsed_base(date="2024-05-30", amount=12000.0, account_last4="1100")),
        ("neg_date_12_mon_dd_yyyy", "Rs 500 debited from A/c XX1234 on May 30, 2024 via UPI.", parsed_base(date="2024-05-30")),
        ("neg_date_13_iso_time", "Rs 500 debited from A/c XX1234 at 2024-05-30T14:22:00 via UPI.", parsed_base(date="2024-05-30")),
        ("neg_date_14_hi_dd_mmm_yy", "खाता XX8821 से 10-अक्टूबर-23 22:15 बजे 500.00 रुपये नामांकित किए गए।", parsed_base(date="2023-10-10", account_last4="8821")),
    ]
    for name, msg, orig in date_neg:
        total += 1
        passed += run_case(name, msg, orig, lambda o, c, exp=orig["date"]: o["date"] == exp and not any(x["rule_id"] == "V2_DATE_YEARLESS_NULL" for x in c))

    # --- V2_RES_HOLD_UNCERTAIN: 12 positive cases (real transaction holds -> uncertain) ---
    hold_pos = [
        ("pos_hold_01_upi_pending", "UPI Transaction of ₹850.00 to Swiggy is PENDING. It will be updated once the merchant confirms. Ref: 400211987654", parsed_base(amount=850.0)),
        ("pos_hold_02_on_hold", "Amount of Rs.2,000.00 is on hold in A/c XX3310 for verification. Ref: HOLD99102.", not_txn_base()),
        ("pos_hold_03_temp_hold", "Temporary hold of INR 1,500.00 placed on A/c XX1234 for merchant pre-auth.", parsed_base(amount=1500.0)),
        ("pos_hold_04_under_clearing", "Cheque deposit of Rs 25,000.00 in A/c XX4455 is under clearing.", parsed_base(txn_type="credit", amount=25000.0)),
        ("pos_hold_05_hi_remittance_pending", "लंबित: XX5566 में ₹13000.00 का इनवर्ड रिमिटेंस। प्रसंस्करण समय 24 घंटे।", not_txn_base()),
        ("pos_hold_06_scheduled_pending", "Dear User, the scheduled payment of Rs 2,000.00 to LIC is pending due to insufficient funds in A/c 1102.", not_txn_base()),
        ("pos_hold_07_upi_processing", "Your UPI transfer of Rs 999.00 from A/c XX2211 is currently processing. Final status awaited.", parsed_base(amount=999.0)),
        ("pos_hold_08_imps_pending", "IMPS transfer of INR 4,200.00 to Rahul is pending at beneficiary bank.", parsed_base(amount=4200.0)),
        ("pos_hold_09_card_hold", "Rs 3,100.00 on hold on Debit Card XX9012 at Hotel Taj.", parsed_base(channel="CARD", amount=3100.0)),
        ("pos_hold_10_neft_processing", "NEFT payment of Rs 15,000 from A/c XX7788 is under processing.", parsed_base(channel="NEFT", amount=15000.0)),
        ("pos_hold_11_hi_txn_pending", "आपका ₹1,200.00 का UPI लेन-देन अभी लंबित है। कृपया प्रतीक्षा करें।", parsed_base(amount=1200.0)),
        ("pos_hold_12_debit_pending", "Debit of Rs 650.00 from A/c XX3344 is pending confirmation.", parsed_base(amount=650.0)),
    ]
    for name, msg, orig in hold_pos:
        total += 1
        passed += run_case(name, msg, orig, lambda o, c: o["result"] == "uncertain" and any(x["rule_id"] == "V2_RES_HOLD_UNCERTAIN" for x in c))

    # --- V2_RES_HOLD_UNCERTAIN: 12 negative cases (KYC, phishing, links, bill reminders -> stay not_transaction!) ---
    hold_neg = [
        ("neg_hold_01_hi_kyc_fee", "चेतावनी: आपका खाता XX4410 लापता KYC के कारण अवरुद्ध है। http://bank-kyc.com पर 1,000 रुपये का प्रसंस्करण शुल्क का भुगतान करें।", not_txn_base()),
        ("neg_hold_02_cc_total_due", "Your Credit Card XX8890 total due of Rs.45,000 is pending. Please pay by 18-Sep to maintain your credit score.", not_txn_base()),
        ("neg_hold_03_cc_min_due", "Dear Customer, your Credit Card XX6612 minimum amount due of Rs 1,100 is pending. Please pay by 10th Oct to avoid fees.", not_txn_base()),
        ("neg_hold_04_cc_min_due_2", "Important: Your Credit Card XX1199 minimum amount due of Rs 1,200 is pending. Pay now to avoid credit score impact.", not_txn_base()),
        ("neg_hold_05_kyc_link", "Warning: Your account XX9901 will be suspended due to pending KYC. To update, visit https://bank-kyc-portal.com immediately.", not_txn_base()),
        ("neg_hold_06_cc_due_tonight", "Reminder: Your Credit Card XX5510 minimum due of Rs.1,200 is pending. Please pay by tonight to avoid charges.", not_txn_base()),
        ("neg_hold_07_kyc_branch", "Alert: Your KYC is pending. Do not click unknown links. Visit nearest branch with documents to update.", not_txn_base()),
        ("neg_hold_08_hi_kyc_link", "चेतावनी: लंबित KYC के कारण आपके खाता XX9901 को निलंबित कर दिया जाएगा। अपडेट करने के लिए, तुरंत https://bank-kyc-portal.com पर जाएं।", not_txn_base()),
        ("neg_hold_09_phishing_link", "Your UPI payment of Rs 500 is pending, click http://fake-upi.in to claim.", not_txn_base()),
        ("neg_hold_10_bill_due_pay_by", "Electricity bill of Rs 2,300 is pending. Please pay by 25-Nov to avoid disconnection.", not_txn_base()),
        ("neg_hold_11_processing_fee_promo", "Pre-approved loan of Rs 1,00,000 with zero processing fee pending your confirmation.", not_txn_base()),
        ("neg_hold_12_normal_debit", "Rs 500.00 debited from A/c XX1234 on 2024-05-15 to Zomato.", parsed_base(date="2024-05-15")),
    ]
    for name, msg, orig in hold_neg:
        total += 1
        passed += run_case(name, msg, orig, lambda o, c, exp=orig["result"]: o["result"] == exp and not any(x["rule_id"] == "V2_RES_HOLD_UNCERTAIN" for x in c))

    print(f"\nSummary: {passed}/{total} passed")
    if passed != total:
        sys.exit(1)


if __name__ == "__main__":
    main()
