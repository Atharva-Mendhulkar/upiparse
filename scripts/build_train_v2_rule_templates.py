#!/usr/bin/env python3
"""Build rule-targeted training templates (Item 3: Section 8a-8h + 7 confusions across EN/HI/Hinglish)."""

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
from v2_task1_task2_audit import mask_skeleton
from validate_schema import load_schema, validate_row


def p_row(txn_type, amount, channel=None, acct=None, cp=None, date=None, ref=None, bal=None):
    return {
        "result": "parsed", "reason": None, "txn_type": txn_type, "amount": amount,
        "currency": "INR", "channel": channel, "account_last4": acct,
        "counterparty": cp, "date": date, "reference_id": ref, "balance_after": bal,
    }


def nt_row(reason):
    return {
        "result": "not_transaction", "reason": reason, "txn_type": None, "amount": None,
        "currency": None, "channel": None, "account_last4": None,
        "counterparty": None, "date": None, "reference_id": None, "balance_after": None,
    }


def unc_row(reason):
    return {
        "result": "uncertain", "reason": reason, "txn_type": None, "amount": None,
        "currency": None, "channel": None, "account_last4": None,
        "counterparty": None, "date": None, "reference_id": None, "balance_after": None,
    }


def mk(msg, out, family, lang, bank, rule_id):
    return {
        "message": msg, "output": out, "family": family, "language": lang,
        "source": "template", "provenance": "author_approximation",
        "bank_or_issuer": bank, "generation_id": "train_v2_rule_tmpl_01", "rule_id": rule_id,
    }


def main():
    banks = ["HDFC Bank", "SBI", "ICICI Bank", "Axis Bank", "Kotak Bank", "PNB", "Bank of Baroda", "IDFC First", "Yes Bank", "Canara Bank"]
    accts = ["1122", "3344", "5566", "7788", "9900", "2468", "1357", "4812", "6021", "8394"]
    rows = []

    # Generate 24 positive + 24 negative per language (en, hi, hinglish) = 144 + 168 = 312 rows
    # Cycling across 8a-8h and the 7 key confusions with 5+ phrasing variants each.
    for lang in ("en", "hi", "hinglish"):
        for i in range(104):
            b = banks[i % len(banks)]
            ac = accts[(i + (i // 10)) % len(accts)]
            amt = float(450 + i * 31)
            bal = float(8200 + i * 110)
            ref = f"RT{lang[:2].upper()}{6000+i}"
            v = i % 5  # 5 phrasing variants

            case = i % 8
            if case == 0:
                # 8a: min-balance warning (not_transaction) vs balance-info alert (parsed/balance_alert)
                if i % 2 == 0:
                    if lang == "en":
                        m = [
                            f"{b}: Your A/c XX{ac} balance is below minimum. Rs.{int(amt)} penalty may apply.",
                            f"{b} Alert: Maintain avg balance of Rs.{int(bal)} in A/c XX{ac} to avoid Rs.{int(amt)} charges.",
                            f"{b}: Low balance warning for A/c XX{ac}. Rs.{int(amt)} fee applicable if not funded.",
                            f"{b} Notice: A/c XX{ac} min bal shortfall; Rs.{int(amt)} penalty warning.",
                            f"{b}: Keep Rs.{int(bal)} in A/c XX{ac} to avoid Rs.{int(amt)} non-maintenance charge.",
                        ][v]
                    elif lang == "hi":
                        m = [
                            f"{b}: आपके खाता XX{ac} में न्यूनतम शेष से कम राशि है। Rs.{int(amt)} जुर्माना लग सकता है।",
                            f"{b} चेतावनी: खाता XX{ac} में Rs.{int(bal)} औसत शेष बनाए रखें अन्यथा Rs.{int(amt)} शुल्क लगेगा।",
                            f"{b}: खाता XX{ac} कम शेष सूचना। Rs.{int(amt)} पेनल्टी से बचने के लिए राशि जमा करें।",
                            f"{b} अलर्ट: खाता XX{ac} में न्यूनतम बैलेंस कम है, Rs.{int(amt)} कटौती हो सकती है।",
                            f"{b}: खाता XX{ac} में Rs.{int(bal)} रखें वरना Rs.{int(amt)} शुल्क लागू होगा।",
                        ][v]
                    else:
                        m = [
                            f"{b}: Aapke A/c XX{ac} me min balance kam hai. Rs.{int(amt)} penalty lag sakti hai.",
                            f"{b} Alert: A/c XX{ac} me Rs.{int(bal)} avg bal rakhein warna Rs.{int(amt)} charge lagega.",
                            f"{b}: Low balance warning A/c XX{ac}. Rs.{int(amt)} fee se bachne ke liye fund add karein.",
                            f"{b}: A/c XX{ac} balance below minimum hai, Rs.{int(amt)} penalty ho sakti hai.",
                            f"{b} Notice: A/c XX{ac} me Rs.{int(bal)} maintain karein, Rs.{int(amt)} fine avoid karein.",
                        ][v]
                    rows.append(mk(m, nt_row("minimum_balance_warning"), "rule_8a_minbal_vs_alert", lang, b, "V2_SEC8A_MINBAL_WARN"))
                else:
                    if lang == "en":
                        m = f"{b}: Balance in A/c XX{ac} as on 14-May-24 is Rs.{bal:,.2f}."
                    elif lang == "hi":
                        m = f"{b}: 14-May-24 को खाता XX{ac} में शेष राशि Rs.{bal:,.2f} है।"
                    else:
                        m = f"{b}: A/c XX{ac} me 14-May-24 ko available bal Rs.{bal:,.2f} hai."
                    rows.append(mk(m, p_row("balance_alert", None, None, ac, None, "2024-05-14", None, bal), "rule_8a_minbal_vs_alert", lang, b, "V2_SEC8A_BAL_INFO"))

            elif case == 1:
                # 8b: mandate notice (not_transaction) vs mandate debit (parsed/mandate)
                if i % 2 == 0:
                    if lang == "en":
                        m = f"{b}: AutoPay mandate registered for Netflix Rs.{int(amt)}. Next date 01-Jun-24. No debit yet."
                    elif lang == "hi":
                        m = f"{b}: Netflix के लिए Rs.{int(amt)} का AutoPay मैंडेट पंजीकृत हुआ। अगली तिथि 01-Jun-24।"
                    else:
                        m = f"{b}: Netflix ke liye Rs.{int(amt)} ka AutoPay mandate register hua. Next date 01-Jun-24."
                    rows.append(mk(m, nt_row("mandate_notice_no_money_moved"), "rule_8b_mandate_notice_vs_debit", lang, b, "V2_SEC8B_MANDATE_NOTICE"))
                else:
                    if lang == "en":
                        m = f"{b}: AutoPay mandate of Rs.{amt:,.2f} debited from A/c XX{ac} for Netflix on 01-Jun-24. Ref {ref}."
                    elif lang == "hi":
                        m = f"{b}: Netflix के लिए खाता XX{ac} से 01-Jun-24 को AutoPay मैंडेट से Rs.{amt:,.2f} नामे हुए। संदर्भ {ref}।"
                    else:
                        m = f"{b}: A/c XX{ac} se 01-Jun-24 ko AutoPay mandate se Netflix ko Rs.{amt:,.2f} debit hua. Ref {ref}."
                    rows.append(mk(m, p_row("mandate", amt, None, ac, "Netflix", "2024-06-01", ref, None), "rule_8b_mandate_notice_vs_debit", lang, b, "V2_SEC8B_MANDATE_DEBIT"))

            elif case == 2:
                # 8c: confirmed fee debit (parsed/debit) vs fee warning (not_transaction)
                if i % 2 == 0:
                    if lang == "en":
                        m = f"{b}: A/c XX{ac} debited by INR {amt:,.2f} for Monthly SMS Charges on 12-May-24. Ref {ref}."
                    elif lang == "hi":
                        m = f"{b}: खाता XX{ac} से 12-May-24 को मासिक SMS शुल्क के लिए INR {amt:,.2f} नामे किए गए। संदर्भ {ref}।"
                    else:
                        m = f"{b}: A/c XX{ac} se 12-May-24 ko SMS charges ke liye INR {amt:,.2f} debit hua. Ref {ref}."
                    rows.append(mk(m, p_row("debit", amt, None, ac, "SMS Charges" if lang == "en" else None, "2024-05-12", ref, None), "rule_8c_fee_debit_vs_warn", lang, b, "V2_SEC8C_FEE_DEBIT"))
                else:
                    if lang == "en":
                        m = f"{b}: Annual fee of INR {int(amt)} will be charged next month on Card XX{ac} unless waived."
                    elif lang == "hi":
                        m = f"{b}: कार्ड XX{ac} पर अगले माह INR {int(amt)} वार्षिक शुल्क लग सकता है।"
                    else:
                        m = f"{b}: Card XX{ac} par agle month INR {int(amt)} annual fee lag sakti hai."
                    rows.append(mk(m, nt_row("fee_warning"), "rule_8c_fee_debit_vs_warn", lang, b, "V2_SEC8C_FEE_WARN"))

            elif case == 3:
                # 8d: failed + will be refunded (parsed/failed) vs failed + transaction pending (uncertain)
                if i % 2 == 0:
                    if lang == "en":
                        m = f"{b}: UPI txn of Rs.{amt:,.2f} to Swiggy from A/c XX{ac} on 15-May-24 failed. Amount will be refunded in 3 days. Ref {ref}."
                    elif lang == "hi":
                        m = f"{b}: खाता XX{ac} से Swiggy को Rs.{amt:,.2f} का UPI लेनदेन 15-May-24 को विफल रहा। राशि वापस कर दी जाएगी। संदर्भ {ref}।"
                    else:
                        m = f"{b}: A/c XX{ac} se Swiggy ko Rs.{amt:,.2f} UPI txn 15-May-24 ko fail hua. Amount refund ho jayega. Ref {ref}."
                    rows.append(mk(m, p_row("failed", amt, "UPI", ac, "Swiggy", "2024-05-15", ref, None), "rule_8d_failed_refund_vs_pending", lang, b, "V2_SEC8D_FAILED_WILL_REFUND"))
                else:
                    if lang == "en":
                        m = f"{b}: UPI payment of Rs.{amt:,.2f} from A/c XX{ac} failed; transaction pending confirmation. Ref {ref}."
                    elif lang == "hi":
                        m = f"{b}: खाता XX{ac} से Rs.{amt:,.2f} का UPI भुगतान विफल; लेन-देन स्थिति अभी लंबित है। संदर्भ {ref}।"
                    else:
                        m = f"{b}: A/c XX{ac} se Rs.{amt:,.2f} UPI payment fail hua, transaction status abhi pending hai. Ref {ref}."
                    rows.append(mk(m, unc_row("conflicting_failed_pending"), "rule_8d_failed_refund_vs_pending", lang, b, "V2_SEC8D_FAILED_PENDING"))

            elif case == 4:
                # 8e: missing ref / incomplete text with clear amount & account (parsed) vs missing amount (uncertain)
                if i % 2 == 0:
                    if lang == "en":
                        m = f"{b}: Rs.{amt:,.2f} debited from A/c XX{ac} on 18-May-24. Reference number is not available."
                    elif lang == "hi":
                        m = f"{b}: खाता XX{ac} से 18-May-24 को Rs.{amt:,.2f} डेबिट हुए। संदर्भ संख्या उपलब्ध नहीं है।"
                    else:
                        m = f"{b}: A/c XX{ac} se 18-May-24 ko Rs.{amt:,.2f} debit hua. Reference number available nahi hai."
                    rows.append(mk(m, p_row("debit", amt, None, ac, None, "2024-05-18", None, None), "rule_8e_missing_ref", lang, b, "V2_SEC8E_MISSING_REF_PARSED"))
                else:
                    if lang == "en":
                        m = f"{b}: Incomplete SMS: A/c XX{ac} update. Reference number is not available."
                    elif lang == "hi":
                        m = f"{b}: अधूरा SMS: खाता XX{ac} सूचना। संदर्भ संख्या उपलब्ध नहीं है।"
                    else:
                        m = f"{b}: Incomplete SMS: A/c XX{ac} update. Reference number available nahi hai."
                    rows.append(mk(m, unc_row("incomplete_no_amount"), "rule_8e_missing_ref", lang, b, "V2_SEC8E_INCOMPLETE_UNC"))

            elif case == 5:
                # 8f: credited cashback/refund (parsed/refund) vs cashback promo (not_transaction)
                if i % 2 == 0:
                    if lang == "en":
                        m = f"{b}: INR {amt:,.2f} credited to A/c XX{ac} on 19-May-24 as cashback via UPI. Ref {ref}."
                    elif lang == "hi":
                        m = f"{b}: खाता XX{ac} में 19-May-24 को UPI से INR {amt:,.2f} कैशबैक जमा किए गए। संदर्भ {ref}।"
                    else:
                        m = f"{b}: A/c XX{ac} me 19-May-24 ko UPI se INR {amt:,.2f} cashback credit hua. Ref {ref}."
                    rows.append(mk(m, p_row("refund", amt, "UPI", ac, None, "2024-05-19", ref, None), "rule_8f_cashback_vs_promo", lang, b, "V2_SEC8F_CASHBACK_REFUND"))
                else:
                    if lang == "en":
                        m = f"{b} Offer: Get INR {int(amt)} cashback on UPI spends using A/c XX{ac}. Valid till 30-Jun-24."
                    elif lang == "hi":
                        m = f"{b} ऑफर: खाता XX{ac} से UPI खर्च पर INR {int(amt)} कैशबैक पाएं। 30-Jun-24 तक मान्य।"
                    else:
                        m = f"{b} Offer: A/c XX{ac} se UPI spend par INR {int(amt)} cashback paayein. 30-Jun-24 tak valid."
                    rows.append(mk(m, nt_row("promo_cashback"), "rule_8f_cashback_vs_promo", lang, b, "V2_SEC8F_PROMO"))

            elif case == 6:
                # 8g: no-channel debit (channel=null) vs explicit NACH debit (channel=OTHER)
                if i % 2 == 0:
                    if lang == "en":
                        m = f"{b}: A/c XX{ac} debited for Rs.{amt:,.2f} on 20-May-24 towards Rent. Ref {ref}."
                    elif lang == "hi":
                        m = f"{b}: खाता XX{ac} से 20-May-24 को किराए हेतु Rs.{amt:,.2f} नामे हुए। संदर्भ {ref}।"
                    else:
                        m = f"{b}: A/c XX{ac} se 20-May-24 ko rent ke liye Rs.{amt:,.2f} debit hua. Ref {ref}."
                    rows.append(mk(m, p_row("debit", amt, None, ac, None, "2024-05-20", ref, None), "rule_8g_channel_null_vs_other", lang, b, "V2_SEC8G_NO_CHANNEL_NULL"))
                else:
                    if lang == "en":
                        m = f"{b}: A/c XX{ac} debited for Rs.{amt:,.2f} on 20-May-24 via RTGS. Ref {ref}."
                    elif lang == "hi":
                        m = f"{b}: खाता XX{ac} से 20-May-24 को RTGS द्वारा Rs.{amt:,.2f} नामे हुए। संदर्भ {ref}।"
                    else:
                        m = f"{b}: A/c XX{ac} se 20-May-24 ko RTGS se Rs.{amt:,.2f} debit hua. Ref {ref}."
                    rows.append(mk(m, p_row("debit", amt, "OTHER", ac, None, "2024-05-20", ref, None), "rule_8g_channel_null_vs_other", lang, b, "V2_SEC8G_EXPLICIT_OTHER"))

            else:
                # 8h / competing amounts: CC available limit (balance_after=null) vs competing amounts (uncertain)
                if i % 2 == 0:
                    if lang == "en":
                        m = f"{b} Credit Card XX{ac}: Rs.{amt:,.2f} spent at Croma on 21-May-24. Available limit: Rs.{bal:,.2f}. Ref {ref}."
                    elif lang == "hi":
                        m = f"{b} क्रेडिट कार्ड XX{ac}: 21-May-24 को Croma पर Rs.{amt:,.2f} खर्च। उपलब्ध सीमा: Rs.{bal:,.2f}। संदर्भ {ref}।"
                    else:
                        m = f"{b} Credit Card XX{ac}: 21-May-24 ko Croma par Rs.{amt:,.2f} spend hua. Available limit: Rs.{bal:,.2f}. Ref {ref}."
                    rows.append(mk(m, p_row("debit", amt, "CARD", ac, "Croma", "2024-05-21", ref, None), "rule_8h_cc_limit_vs_competing", lang, b, "V2_SEC8H_CC_LIMIT_NULL"))
                else:
                    if lang == "en":
                        m = f"{b}: A/c XX{ac} Rs.{int(amt)} spent at Uber or Rs.{int(bal)} spent at Ola on 21-May-24. Verify."
                    elif lang == "hi":
                        m = f"{b}: खाता XX{ac} से 21-May-24 को Uber पर Rs.{int(amt)} या Ola पर Rs.{int(bal)} खर्च हुए। जांच करें।"
                    else:
                        m = f"{b}: A/c XX{ac} se 21-May-24 ko Uber par Rs.{int(amt)} ya Ola par Rs.{int(bal)} spend hua. Verify."
                    rows.append(mk(m, unc_row("competing_amounts"), "rule_8h_cc_limit_vs_competing", lang, b, "V2_SEC8_COMPETING_AMTS"))

    # Gates + normalizer + overlap + skeleton similarity vs test_v2_templates.jsonl
    schema = load_schema()
    existing_msgs = set()
    for p in ["data/test.jsonl", "data/dev_v2.jsonl", "data/dev2_v2.jsonl", "data/test_v2_templates.jsonl", "data/train_v2_templates.jsonl"]:
        for l in open(p, encoding="utf-8"):
            if l.strip():
                existing_msgs.add(json.loads(l)["message"].strip().lower())
    for r in csv.DictReader(open("data/train_clean_v4_fixed_v2.csv", encoding="utf-8")):
        existing_msgs.add(r["prompt"].replace("Parse bank/UPI SMS to JSON:\n", "", 1).strip().lower())

    heldout_skels = [set(mask_skeleton(json.loads(l)["message"]).split()) for l in open("data/test_v2_templates.jsonl", encoding="utf-8") if l.strip()]

    ch = []
    pairs = []
    max_skel = 0.0
    for idx, r in enumerate(rows):
        m, o = r["message"], r["output"]
        assert validate_row(o, schema) == [], f"Schema fail {idx}: {validate_row(o, schema)}"
        assert check_str_row(m, o) == [], f"Str fail {idx}: {check_str_row(m, o)}"
        if o.get("amount") is not None:
            assert amounts_match(float(o["amount"]), find_amounts_in_text(m)), f"Amt fail {idx}"
        assert m.strip().lower() not in existing_msgs, f"Overlap {idx}: {m}"
        g1 = normalize_row(m, o, "train_v2_rule_tmpl", idx, ch)
        g2 = normalize_section8_row(m, g1, "train_v2_rule_tmpl", idx, ch)
        r["output"] = g2
        pairs.append((m, g2))
        sk = set(mask_skeleton(m).split())
        for hs in heldout_skels:
            sim = len(sk & hs) / len(sk | hs) if (sk | hs) else 0.0
            max_skel = max(max_skel, sim)

    verify_invariants(pairs, ch, "train_v2_rule_tmpl")
    assert max_skel <= 0.50, f"Max skeleton similarity {max_skel:.3f} > 0.50"

    out_path = Path("data/train_v2_rule_templates.jsonl")
    with open(out_path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Wrote {len(rows)} rule-targeted template rows to {out_path} (normalizer edits={len(ch)}, max_skel={max_skel:.3f})")
    print("By language:", dict(Counter(r["language"] for r in rows)))
    print("By rule_id:", dict(Counter(r["rule_id"] for r in rows)))


if __name__ == "__main__":
    main()
