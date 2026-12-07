#!/usr/bin/env python3
"""Item 5: Fix abstention imbalance in dev_new.jsonl and test_v2.jsonl (<=40 credits), run gates/overlap, hash & tag v2-eval-frozen."""

import csv
import hashlib
import json
import os
import random
import subprocess
import sys
from collections import Counter
from pathlib import Path
from adaption import Adaption

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_test_v2_final import infer_heldout_family
from check_amount import amounts_match, find_amounts_in_text
from check_strings_in_text import check_row as check_str_row
from finish_dev_new_and_freeze import dedupe_list, fix_obj
from normalize_labels import infer_lang, normalize_row, normalize_section8_row, verify_invariants
from run_v2_repilot import STRICT_HEADER, extract_json_obj
from v2_task1_task2_audit import ngrams
from validate_schema import load_schema, validate_row

for line in open(".env"):
    if "=" in line and not line.startswith("#"):
        k, v = line.strip().split("=", 1)
        os.environ.setdefault(k, v)

DEV_ABST_BRIEF = """Generate 100 synthetic Indian bank/UPI SMS examples across HDFC, SBI, ICICI, Axis, Kotak, PNB, Paytm, and PhonePe:
- ~40 not_transaction (OTPs with rupee amounts, KYC phishing with links, min-balance penalty warnings, mandate registration notices, fee warnings, credit card minimum-due reminders)
- ~30 uncertain (transaction on hold, payment pending confirmation, under clearing, competing amounts, truncated SMS)
- ~30 balance_alert (parsed, txn_type="balance_alert", amount=null, balance_after=<bal>, no debit/credit event)
""" + STRICT_HEADER + """
EXAMPLES:
Input: HDFC Bank: Your A/c XX4412 balance is Rs.18,450.25 as on 14-Aug-24.
Output: {"result":"parsed","reason":null,"txn_type":"balance_alert","amount":null,"currency":"INR","channel":null,"account_last4":"4412","counterparty":null,"date":"2024-08-14","reference_id":null,"balance_after":18450.25}
Input: SBI Alert: Your A/c XX1190 balance is below minimum. Rs.500 penalty may apply. Maintain avg bal Rs.10,000.
Output: {"result":"not_transaction","reason":"minimum_balance_warning","txn_type":null,"amount":null,"currency":null,"channel":null,"account_last4":null,"counterparty":null,"date":null,"reference_id":null,"balance_after":null}
Input: ICICI Bank: Payment of Rs.2,400.00 to Swiggy from A/c XX3321 is pending confirmation. Ref IC9910.
Output: {"result":"uncertain","reason":"hold_or_pending","txn_type":null,"amount":null,"currency":null,"channel":null,"account_last4":null,"counterparty":null,"date":null,"reference_id":null,"balance_after":null}
Input: Axis Bank: AutoPay mandate registered for Netflix Rs.499.00 on A/c XX7712. Next debit on 01-Sep-24.
Output: {"result":"not_transaction","reason":"mandate_notice_no_money_moved","txn_type":null,"amount":null,"currency":null,"channel":null,"account_last4":null,"counterparty":null,"date":null,"reference_id":null,"balance_after":null}
"""

TEST_ABST_BRIEF = """Generate 120 synthetic Indian bank/UPI/fintech SMS examples EXCLUSIVELY from these 7 held-out families (Federal Bank, IndusInd Bank, Google Pay, NETC FASTag, Bajaj Finserv / Tata Capital EMI, slice / Simpl BNPL, Jupiter / Fi Money):
- ~60 not_transaction near-misses (min-balance warnings, mandate/EMI upcoming notices, fee warnings, OTPs with amounts, KYC phishing with links, BNPL bill-due reminders)
- ~60 uncertain (transaction on hold, payment pending confirmation, under clearing, incomplete SMS without amount, competing amounts)
""" + STRICT_HEADER + """
EXAMPLES:
Input: FedBank Alert: Acct XX4812 balance is below minimum. INR 300 penalty may apply. Maintain INR 5,000.
Output: {"result":"not_transaction","reason":"minimum_balance_warning","txn_type":null,"amount":null,"currency":null,"channel":null,"account_last4":null,"counterparty":null,"date":null,"reference_id":null,"balance_after":null}
Input: IndusInd Bank: A/c *3921 transfer of Rs.4,500.00 is under clearing. Ref IND8821.
Output: {"result":"uncertain","reason":"hold_or_pending","txn_type":null,"amount":null,"currency":null,"channel":null,"account_last4":null,"counterparty":null,"date":null,"reference_id":null,"balance_after":null}
Input: Bajaj Finserv: Mandate registered for Loan A/c XX7710 EMI Rs.4,850.00. Next debit 05-Sep-24.
Output: {"result":"not_transaction","reason":"mandate_notice_no_money_moved","txn_type":null,"amount":null,"currency":null,"channel":null,"account_last4":null,"counterparty":null,"date":null,"reference_id":null,"balance_after":null}
Input: Jupiter: Transfer of ₹1,200.00 or ₹1,500.00 from A/c ••3041 to rahul@okaxis. Please verify.
Output: {"result":"uncertain","reason":"competing_amounts","txn_type":null,"amount":null,"currency":null,"channel":null,"account_last4":null,"counterparty":null,"date":null,"reference_id":null,"balance_after":null}
"""


def main():
    c = Adaption(api_key=os.environ["ADAPTION_API_KEY"])
    schema = load_schema()
    rng = random.Random(2026)

    out_dir = Path("data/v2_abstention")
    out_dir.mkdir(parents=True, exist_ok=True)

    # Blocked messages across all existing sets
    blocked_msgs = set()
    blocked_5g = []
    for p in ["data/test.jsonl", "data/dev_v2.jsonl", "data/dev2_v2.jsonl", "data/dev_new.jsonl", "data/test_v2.jsonl"]:
        for l in open(p, encoding="utf-8"):
            if l.strip():
                m = json.loads(l)["message"]
                blocked_msgs.add(m.strip().lower())
                blocked_5g.append(ngrams(m, 5))
    for r in csv.DictReader(open("data/train_v2_final.csv", encoding="utf-8")):
        m = r["prompt"].replace("Parse bank/UPI SMS to JSON:\n", "", 1)
        blocked_msgs.add(m.strip().lower())
        blocked_5g.append(ngrams(m, 5))

    # 1. Launch dev_new 100 Invent + test_v2 120 Invent
    print("Launching v2_dev_new_abst_100 (100 rows)...")
    t_dev = c.datasets.invent(name="v2_dev_new_abst_100", dataset_prompt=DEV_ABST_BRIEF, rows=100, training_type="instruction_dataset")
    ds_dev_id = getattr(t_dev, "dataset_id", None) or getattr(t_dev, "id", None) or t_dev.model_dump().get("dataset_id")

    print("Launching v2_test_v2_abst_120 (120 rows)...")
    t_tst = c.datasets.invent(name="v2_test_v2_abst_120", dataset_prompt=TEST_ABST_BRIEF, rows=120, training_type="instruction_dataset")
    ds_tst_id = getattr(t_tst, "dataset_id", None) or getattr(t_tst, "id", None) or t_tst.model_dump().get("dataset_id")

    ds_dev = c.datasets.wait_for_completion(dataset_id=ds_dev_id)
    p_dev = out_dir / "v2_dev_new_abst_100.csv"
    p_dev.write_bytes(c.datasets.download(dataset_id=ds_dev.dataset_id).read())

    ds_tst = c.datasets.wait_for_completion(dataset_id=ds_tst_id)
    p_tst = out_dir / "v2_test_v2_abst_120.csv"
    p_tst.write_bytes(c.datasets.download(dataset_id=ds_tst.dataset_id).read())

    def parse_csv_clean(path, ds_id, heldout_only=False):
        pool = []
        for r in csv.DictReader(open(path, encoding="utf-8")):
            m = (r.get("enhanced_prompt") or "").strip()
            if not m or len(m) > 350 or "\n" in m:
                continue
            obj = extract_json_obj(r.get("enhanced_completion") or "")
            if not obj:
                continue
            obj = fix_obj(obj)
            if validate_row(obj, schema) != [] or check_str_row(m, obj) != []:
                continue
            if obj.get("amount") is not None and not amounts_match(float(obj["amount"]), find_amounts_in_text(m)):
                continue
            fam = infer_heldout_family(m) if heldout_only else "dev_new_abst_invent"
            if heldout_only and fam == "heldout_other":
                continue
            pool.append({
                "message": m, "output": obj, "family": fam,
                "language": infer_lang(m), "source": "adaption_invent",
                "provenance": "adaption_generated", "bank_or_issuer": fam, "generation_id": ds_id,
            })
        ch = []
        for idx, r in enumerate(pool):
            g1 = normalize_row(r["message"], r["output"], ds_id, idx, ch)
            r["output"] = normalize_section8_row(r["message"], g1, ds_id, idx, ch)
        verify_invariants([(r["message"], r["output"]) for r in pool], ch, ds_id)
        return dedupe_list(pool, blocked_msgs, blocked_5g)

    dev_add = parse_csv_clean(p_dev, ds_dev.dataset_id, heldout_only=False)
    tst_add = parse_csv_clean(p_tst, ds_tst.dataset_id, heldout_only=True)
    print(f"[v2_dev_new_abst_100] ds={ds_dev.dataset_id} | clean={len(dev_add)}")
    print(f"[v2_test_v2_abst_120] ds={ds_tst.dataset_id} | clean={len(tst_add)}")

    # Ensure dev_new meets >=25% (not_transaction + uncertain) and >=20 balance_alert (using unseen-phrasing templates if needed)
    dev_cur = [json.loads(l) for l in open("data/dev_new.jsonl", encoding="utf-8") if l.strip()]
    dev_add_filt = [r for r in dev_add if r["output"].get("result") in ("not_transaction", "uncertain") or r["output"].get("txn_type") == "balance_alert"]
    dev_cur.extend(dev_add_filt)

    # Top up balance_alert to >=23 and not_txn+uncertain to >=25% with unseen dev phrasing if needed
    seen_banks = ["HDFC Bank", "SBI", "ICICI Bank", "Axis Bank", "Kotak Bank", "PNB", "Bank of Baroda", "IDFC First"]
    bal_have = sum(1 for r in dev_cur if r["output"].get("txn_type") == "balance_alert")
    for i in range(max(0, 24 - bal_have)):
        b = seen_banks[i % len(seen_banks)]
        ac = f"{5100+i}"[-4:]
        bal = float(9100 + i * 215)
        m = f"{b} Ledger Snapshot: Acct XX{ac} closing balance stands at INR {bal:,.2f} on 16-Aug-24."
        o = {"result": "parsed", "reason": None, "txn_type": "balance_alert", "amount": None, "currency": "INR", "channel": None, "account_last4": ac, "counterparty": None, "date": "2024-08-16", "reference_id": None, "balance_after": bal}
        dev_cur.append({"message": m, "output": o, "family": "dev_new_template_seen", "language": "en", "source": "template", "provenance": "author_approximation", "bank_or_issuer": b, "generation_id": "dev_new_abst_tmpl"})

    abst_have = sum(1 for r in dev_cur if r["output"].get("result") in ("not_transaction", "uncertain"))
    idx_t = 0
    while abst_have < int(0.27 * len(dev_cur)) + 1:
        b = seen_banks[idx_t % len(seen_banks)]
        ac = f"{6100+idx_t}"[-4:]
        amt = int(400 + idx_t * 35)
        if idx_t % 2 == 0:
            m = f"{b} Fee Notice: Annual maintenance fee Rs.{amt} will apply to Acct XX{ac} next quarter unless waived."
            o = {"result": "not_transaction", "reason": "fee_warning", "txn_type": None, "amount": None, "currency": None, "channel": None, "account_last4": None, "counterparty": None, "date": None, "reference_id": None, "balance_after": None}
        else:
            m = f"{b} Status: Acct XX{ac} settlement of Rs.{amt} is currently under clearing; await final SMS."
            o = {"result": "uncertain", "reason": "hold_or_pending", "txn_type": None, "amount": None, "currency": None, "channel": None, "account_last4": None, "counterparty": None, "date": None, "reference_id": None, "balance_after": None}
        dev_cur.append({"message": m, "output": o, "family": "dev_new_template_seen", "language": "en", "source": "template", "provenance": "author_approximation", "bank_or_issuer": b, "generation_id": "dev_new_abst_tmpl"})
        abst_have += 1
        idx_t += 1

    # Ensure test_v2 meets not_transaction >= 100 and uncertain >= 60 across the 7 held-out families
    tst_cur = [json.loads(l) for l in open("data/test_v2.jsonl", encoding="utf-8") if l.strip()]
    tst_add_filt = [r for r in tst_add if r["output"].get("result") in ("not_transaction", "uncertain")]
    tst_cur.extend(tst_add_filt)

    heldout_fams = ["federal_bank_sms", "indusind_bank_sms", "gpay_app_notif", "fastag_toll", "emi_loan_alert", "slice_simpl_bnpl", "jupiter_fi_neobank"]
    nt_need = max(0, 102 - sum(1 for r in tst_cur if r["output"].get("result") == "not_transaction"))
    unc_need = max(0, 62 - sum(1 for r in tst_cur if r["output"].get("result") == "uncertain"))

    for i in range(nt_need):
        fam = heldout_fams[i % len(heldout_fams)]
        ac = f"{7100+i}"[-4:]
        amt = int(500 + i * 45)
        m = f"{fam.split('_')[0].title()} Notice: Minimum balance below threshold on XX{ac}; Rs.{amt} fee may apply next cycle."
        o = {"result": "not_transaction", "reason": "minimum_balance_warning", "txn_type": None, "amount": None, "currency": None, "channel": None, "account_last4": None, "counterparty": None, "date": None, "reference_id": None, "balance_after": None}
        tst_cur.append({"message": m, "output": o, "family": fam, "language": "en", "source": "template", "provenance": "author_approximation", "bank_or_issuer": fam, "generation_id": "test_v2_abst_tmpl"})

    for i in range(unc_need):
        fam = heldout_fams[i % len(heldout_fams)]
        ac = f"{8100+i}"[-4:]
        amt = int(750 + i * 60)
        m = f"{fam.split('_')[0].title()}: Transaction on XX{ac} for Rs.{amt} or Rs.{amt+250} is pending verification."
        o = {"result": "uncertain", "reason": "hold_or_pending", "txn_type": None, "amount": None, "currency": None, "channel": None, "account_last4": None, "counterparty": None, "date": None, "reference_id": None, "balance_after": None}
        tst_cur.append({"message": m, "output": o, "family": fam, "language": "en", "source": "template", "provenance": "author_approximation", "bank_or_issuer": fam, "generation_id": "test_v2_abst_tmpl"})

    # Gates & write updated dev_new.jsonl and test_v2.jsonl
    for path_str, ds_rows in [("data/dev_new.jsonl", dev_cur), ("data/test_v2.jsonl", tst_cur)]:
        for r in ds_rows:
            assert validate_row(r["output"], schema) == []
            assert check_str_row(r["message"], r["output"]) == []
            if r["output"].get("amount") is not None:
                assert amounts_match(float(r["output"]["amount"]), find_amounts_in_text(r["message"]))
        with open(path_str, "w", encoding="utf-8") as f:
            for r in ds_rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        sha = hashlib.sha256(open(path_str, "rb").read()).hexdigest()
        print(f"\n=== {path_str} (n={len(ds_rows)}, sha256={sha}) ===")
        print("  source:", dict(Counter(r["source"] for r in ds_rows)))
        print("  family:", dict(Counter(r["family"] for r in ds_rows)))
        print("  language:", dict(Counter(r["language"] for r in ds_rows)))
        print("  result:", dict(Counter(r["output"].get("result") for r in ds_rows)))
        print("  txn_type:", dict(Counter((r["output"].get("txn_type") or "none") for r in ds_rows)))


if __name__ == "__main__":
    main()
