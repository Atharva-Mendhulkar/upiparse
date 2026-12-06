#!/usr/bin/env python3
"""Unit tests for DRAFT Section 8 rules (10 positive + 10 negative per rule 8a-8h = 160 cases)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from normalize_labels import normalize_section8_row


def p_row(**kw):
    d = {
        "result": "parsed", "reason": None, "txn_type": "debit", "amount": 500.0,
        "currency": "INR", "channel": None, "account_last4": "1234",
        "counterparty": None, "date": None, "reference_id": None, "balance_after": None,
    }
    d.update(kw)
    return d


def nt_row(reason="non_txn"):
    return {
        "result": "not_transaction", "reason": reason, "txn_type": None, "amount": None,
        "currency": None, "channel": None, "account_last4": None,
        "counterparty": None, "date": None, "reference_id": None, "balance_after": None,
    }


def unc_row(reason="unc"):
    return {
        "result": "uncertain", "reason": reason, "txn_type": None, "amount": None,
        "currency": None, "channel": None, "account_last4": None,
        "counterparty": None, "date": None, "reference_id": None, "balance_after": None,
    }


def main():
    cases = []

    # 8a: minimum-balance warning -> not_transaction (10 pos, 10 neg)
    for i in range(10):
        m = f"Alert #{i}: Your A/c XX{1000+i} balance is below minimum. INR 500 penalty may apply. Maintain avg balance of INR 10000."
        cases.append((f"8a_pos_{i}", m, p_row(txn_type="balance_alert", amount=None, balance_after=10000.0), lambda o, c: o["result"] == "not_transaction"))
        m_neg = f"A/c Balance Alert #{i}: Your A/c XX{1000+i} balance is Rs 4,500.75 as of 02-Feb-24."
        cases.append((f"8a_neg_{i}", m_neg, p_row(txn_type="balance_alert", amount=None, balance_after=4500.75), lambda o, c: o["result"] == "parsed"))

    # 8b: mandate registration/activation/reminder (no money moved) -> not_transaction (10 pos, 10 neg)
    for i in range(10):
        m = f"AutoPay mandate #{i} registered for Netflix Rs 499. Next date 01/11. No debit yet."
        cases.append((f"8b_pos_{i}", m, p_row(txn_type="mandate", amount=499.0), lambda o, c: o["result"] == "not_transaction"))
        m_neg = f"AutoPay mandate #{i} of Rs 499.00 debited from A/c XX1234 for Netflix on 01/11/24."
        cases.append((f"8b_neg_{i}", m_neg, p_row(txn_type="mandate", amount=499.0), lambda o, c: o["result"] == "parsed"))

    # 8c: confirmed fee debit -> parsed(debit) (10 pos, 10 neg)
    for i in range(10):
        m = f"A/c XX5501 debited by INR {100+i}.00 for Monthly SMS Charges on 12-Oct-23. Ref CHG{i}."
        cases.append((f"8c_pos_{i}", m, nt_row(), lambda o, c: o["result"] == "parsed" and o["txn_type"] == "debit"))
        m_neg = f"Your A/c XX5501 balance is below minimum. INR {100+i} SMS charges penalty may apply."
        cases.append((f"8c_neg_{i}", m_neg, nt_row(), lambda o, c: o["result"] == "not_transaction"))

    # 8d: failed + will be refunded (no "transaction pending") -> parsed(failed) (10 pos, 10 neg)
    for i in range(10):
        m = f"Transaction of Rs {500+i}.00 via UPI Ref 3910283{i} failed on 12-Nov-23. Amount will be refunded to A/c XX1102 within 3-5 days."
        cases.append((f"8d_pos_{i}", m, unc_row(), lambda o, c: o["result"] == "parsed" and o["txn_type"] == "failed"))
        m_neg = f"UPI payment of Rs {500+i}.00 failed from XX6655. Transaction pending. Balance Rs 4500.00."
        cases.append((f"8d_neg_{i}", m_neg, unc_row(), lambda o, c: o["result"] == "uncertain"))

    # 8e: missing ref / incomplete text with clear amount & direction -> parsed (10 pos, 10 neg)
    for i in range(10):
        m = f"Rs.{1000+i}.00 debited from A/c XX1122. Reference number is not available. Please contact bank."
        cases.append((f"8e_pos_{i}", m, unc_row(), lambda o, c: o["result"] == "parsed" and o["txn_type"] == "debit" and o["reference_id"] is None))
        m_neg = f"Incomplete SMS #{i}: A/c XX1122 update. Reference number is not available. Please contact bank."
        cases.append((f"8e_neg_{i}", m_neg, unc_row(), lambda o, c: o["result"] == "uncertain"))

    # 8f: cashback/refund/reversal credited -> parsed(refund) (10 pos, 10 neg)
    for i in range(10):
        m = f"INR {200+i} credited to A/c XX7799 via UPI as cashback. Avl Bal INR 6700. Ref CB{i}."
        cases.append((f"8f_pos_{i}", m, p_row(txn_type="credit", amount=200+i), lambda o, c: o["txn_type"] == "refund"))
        m_neg = f"Promo #{i}: Get 10% cashback on dining up to INR {200+i}. Valid till 30th Nov."
        cases.append((f"8f_neg_{i}", m_neg, nt_row(), lambda o, c: o["result"] == "not_transaction"))

    # 8g: debits with no channel in text -> channel=None (10 pos, 10 neg)
    for i in range(10):
        m = f"AutoPay debit of Rs. {500+i} from A/C 6655 on 23/09/24 for GAS BILL. Ref MND{i}."
        cases.append((f"8g_pos_{i}", m, p_row(txn_type="mandate", channel="OTHER", amount=500+i), lambda o, c: o["channel"] is None))
        m_neg = f"EMI debit of Rs. {500+i} from A/C 6655 via NACH on 23/09/24. Ref NACH{i}."
        cases.append((f"8g_neg_{i}", m_neg, p_row(txn_type="mandate", channel="OTHER", amount=500+i), lambda o, c: o["channel"] == "OTHER"))

    # 8h: credit card spend with available limit -> balance_after=None (10 pos, 10 neg)
    for i in range(10):
        m = f"Credit Card XX1100: Rs.{1000+i}.00 spent at IKEA on 30-May-24. Available limit: Rs.20,000.00"
        cases.append((f"8h_pos_{i}", m, p_row(channel="CARD", balance_after=20000.0, amount=1000+i), lambda o, c: o["balance_after"] is None))
        m_neg = f"Debit Card XX1100: Rs.{1000+i}.00 spent at IKEA on 30-May-24. Avl Bal: Rs.20,000.00"
        cases.append((f"8h_neg_{i}", m_neg, p_row(channel="CARD", balance_after=20000.0, amount=1000+i), lambda o, c: o["balance_after"] == 20000.0))

    passed = 0
    for name, msg, orig, fn in cases:
        ch = []
        out = normalize_section8_row(msg, orig, "test", 0, ch)
        ok = fn(out, ch)
        if not ok:
            print(f"FAIL: {name} | out={out}")
        else:
            passed += 1
    print(f"PASS summary: {passed}/{len(cases)} passed (10 pos + 10 neg per rule 8a-8h)")
    if passed != len(cases):
        sys.exit(1)


if __name__ == "__main__":
    main()
