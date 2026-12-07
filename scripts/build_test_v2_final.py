#!/usr/bin/env python3
"""Generate the Adaption part of test_v2 (held-out families ONLY), combine with 224 template rows -> data/test_v2.jsonl, and export 40-row hand-check CSV."""

import csv
import json
import os
import random
import sys
from collections import Counter
from pathlib import Path
from adaption import Adaption

sys.path.insert(0, str(Path(__file__).resolve().parent))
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

HELD_OUT_BRIEF = """Generate 420 synthetic Indian bank/UPI/fintech SMS and notification examples EXCLUSIVELY from these 7 held-out families (~60 each):
1. federal_bank_sms (Federal Bank SMS: "FedBank: Acct XX4812 debited...")
2. indusind_bank_sms (IndusInd Bank SMS: "IndusInd Bank A/c *3921...")
3. gpay_app_notif (Google Pay notification: "Google Pay: Paid ₹320.00 to...")
4. fastag_toll (NETC FASTag toll/recharge: "NETC FASTag: INR 115.00 deducted at ... Plaza...")
5. emi_loan_alert (Bajaj Finserv / Tata Capital / HDFC Credila EMI alert via NACH)
6. slice_simpl_bnpl (slice / Simpl BNPL spend, bill reminder, available credit limit)
7. jupiter_fi_neobank (Jupiter / Fi Money neobank transfer/balance alert)

Include ~70% parsed (debit, credit, failed, refund, mandate, balance_alert), ~15% not_transaction (OTP, KYC, bill-due reminder, promo), and ~15% uncertain (on hold, pending, under clearing). Use realistic synthetic numbers, dates, and VPAs.
""" + STRICT_HEADER + """
EXAMPLES:
Input: FedBank: Acct XX4812 debited with INR 1,450.00 on 18-May-24; Avl Bal INR 23,810.50. Info: UPI/P2M/4139102831/ZOMATO.
Output: {"result":"parsed","reason":null,"txn_type":"debit","amount":1450.0,"currency":"INR","channel":"UPI","account_last4":"4812","counterparty":"ZOMATO","date":"2024-05-18","reference_id":"4139102831","balance_after":23810.5}
Input: NETC FASTag: INR 115.00 deducted at Khalapur Toll Plaza on 20-05-2024 for MH02AB1234. Tag Bal: INR 485.00. Ref FT991827.
Output: {"result":"parsed","reason":null,"txn_type":"debit","amount":115.0,"currency":"INR","channel":"OTHER","account_last4":null,"counterparty":"Khalapur Toll Plaza","date":"2024-05-20","reference_id":"FT991827","balance_after":485.0}
Input: slice: You spent ₹749.00 at Blinkit on 21-May-2024. Available credit limit: ₹14,251.00. Order ID SL992817.
Output: {"result":"parsed","reason":null,"txn_type":"debit","amount":749.0,"currency":"INR","channel":"CARD","account_last4":null,"counterparty":"Blinkit","date":"2024-05-21","reference_id":"SL992817","balance_after":null}
Input: Bajaj Finserv: EMI of Rs. 4,850.00 for Loan A/c XX7710 due on 05-Jun-2024 debited via NACH. Ref NACH881209.
Output: {"result":"parsed","reason":null,"txn_type":"mandate","amount":4850.0,"currency":"INR","channel":"OTHER","account_last4":"7710","counterparty":"Bajaj Finserv","date":"2024-06-05","reference_id":"NACH881209","balance_after":null}
"""


def infer_heldout_family(msg: str) -> str:
    low = msg.lower()
    if "fedbank" in low or "federal bank" in low and "jupiter" not in low:
        return "federal_bank_sms"
    if "indusind" in low:
        return "indusind_bank_sms"
    if "google pay" in low or "gpay" in low:
        return "gpay_app_notif"
    if "fastag" in low or "toll" in low:
        return "fastag_toll"
    if any(k in low for k in ("bajaj", "tata capital", "credila", "l&t finance", "loan a/c", "emi")):
        return "emi_loan_alert"
    if "slice" in low or "simpl" in low:
        return "slice_simpl_bnpl"
    if "jupiter" in low or "fi money" in low:
        return "jupiter_fi_neobank"
    return "heldout_other"


def main():
    c = Adaption(api_key=os.environ["ADAPTION_API_KEY"])
    schema = load_schema()
    rng = random.Random(2026)

    out_dir = Path("data/v2_test_gen")
    out_dir.mkdir(parents=True, exist_ok=True)

    # Blocked messages: test.jsonl, dev_v2, dev2_v2, dev_new, train_v2_final, test_v2_templates
    blocked_msgs = set()
    blocked_5g = []
    for p in ["data/test.jsonl", "data/dev_v2.jsonl", "data/dev2_v2.jsonl", "data/dev_new.jsonl", "data/test_v2_templates.jsonl"]:
        for l in open(p, encoding="utf-8"):
            if l.strip():
                m = json.loads(l)["message"]
                blocked_msgs.add(m.strip().lower())
                blocked_5g.append(ngrams(m, 5))
    for r in csv.DictReader(open("data/train_v2_final.csv", encoding="utf-8")):
        m = r["prompt"].replace("Parse bank/UPI SMS to JSON:\n", "", 1)
        blocked_msgs.add(m.strip().lower())
        blocked_5g.append(ngrams(m, 5))

    # 1. Invent 420 EN rows on the 7 held-out families (~42 credits)
    print("Launching v2_test_heldout_420 (420 rows)...")
    t = c.datasets.invent(name="v2_test_heldout_420", dataset_prompt=HELD_OUT_BRIEF, rows=420, training_type="instruction_dataset")
    ds_id = getattr(t, "dataset_id", None) or getattr(t, "id", None) or t.model_dump().get("dataset_id")
    ds = c.datasets.wait_for_completion(dataset_id=ds_id)
    p_inv = out_dir / "v2_test_heldout_420.csv"
    p_inv.write_bytes(c.datasets.download(dataset_id=ds.dataset_id).read())

    adapt_pool = []
    for r in csv.DictReader(open(p_inv, encoding="utf-8")):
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
        fam = infer_heldout_family(m)
        if fam == "heldout_other":
            continue
        adapt_pool.append({
            "message": m, "output": obj, "family": fam,
            "language": infer_lang(m), "source": "adaption_invent",
            "provenance": "adaption_generated", "bank_or_issuer": fam, "generation_id": ds.dataset_id,
        })

    ch = []
    for idx, r in enumerate(adapt_pool):
        g1 = normalize_row(r["message"], r["output"], "test_v2_adapt", idx, ch)
        r["output"] = normalize_section8_row(r["message"], g1, "test_v2_adapt", idx, ch)
    verify_invariants([(r["message"], r["output"]) for r in adapt_pool], ch, "test_v2_adapt")
    adapt_pool = dedupe_list(adapt_pool, blocked_msgs, blocked_5g)
    print(f"[v2_test_heldout_420] ds={ds.dataset_id} | clean held-out={len(adapt_pool)}")

    # 2. Expand 70 clean EN parsed rows -> Hindi (~0.7 credits) so test_v2 has >=100 HI/Hinglish total
    en_parsed = [{"prompt": r["message"], "completion": json.dumps(r["output"], ensure_ascii=False)} for r in adapt_pool if r["output"].get("result") == "parsed"]
    exp_src = rng.sample(en_parsed, min(70, len(en_parsed)))
    p_src = out_dir / "test_v2_expand_src_70.csv"
    with open(p_src, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["prompt", "completion"])
        w.writeheader()
        w.writerows(exp_src)
    up = c.datasets.upload_file(str(p_src), name="v2_test_expand_src_70", processing_mode="raw", column_mapping={"prompt": "prompt", "completion": "completion"})
    ds_up = c.datasets.wait_for_completion(dataset_id=up.dataset_id)
    exp = c.datasets.expand(dataset_id=ds_up.dataset_id, languages=["hi"], rows=len(exp_src))
    exp_id = getattr(exp, "dataset_id", None) or getattr(exp, "id", None) or exp.model_dump().get("dataset_id")
    ds_exp = c.datasets.wait_for_completion(dataset_id=exp_id)
    p_exp = out_dir / "v2_test_expand_hi_70.csv"
    p_exp.write_bytes(c.datasets.download(dataset_id=ds_exp.dataset_id).read())

    hi_adapt = []
    for r in csv.DictReader(open(p_exp, encoding="utf-8")):
        if r.get("target_language_code") != "hi":
            continue
        m = r["original_prompt"].strip()
        o = fix_obj(json.loads(r["original_completion"]))
        if validate_row(o, schema) == [] and check_str_row(m, o) == [] and (o.get("amount") is None or amounts_match(float(o["amount"]), find_amounts_in_text(m))):
            fam = infer_heldout_family(m)
            if fam != "heldout_other":
                hi_adapt.append({
                    "message": m, "output": o, "family": fam,
                    "language": "hi", "source": "adaption_expand",
                    "provenance": "adaption_generated", "bank_or_issuer": fam, "generation_id": ds_exp.dataset_id,
                })
    hi_adapt = dedupe_list(hi_adapt, blocked_msgs | {r["message"].strip().lower() for r in adapt_pool}, blocked_5g)

    # Combine 224 template/hand_authored rows + ~276 Adaption rows -> 500 rows
    tmpl_rows = [json.loads(l) for l in open("data/test_v2_templates.jsonl", encoding="utf-8") if l.strip()]
    need_adapt = max(0, 500 - len(tmpl_rows))
    chosen_adapt = hi_adapt + [r for r in adapt_pool if r["message"] not in {x["message"] for x in hi_adapt}]
    chosen_adapt = chosen_adapt[:need_adapt]
    test_v2 = tmpl_rows + chosen_adapt
    rng.shuffle(test_v2)

    with open("data/test_v2.jsonl", "w", encoding="utf-8") as f:
        for r in test_v2:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"\n=== TEST_V2.JSONL (n={len(test_v2)}) ===")
    print("By source:", dict(Counter(r["source"] for r in test_v2)))
    print("By provenance:", dict(Counter(r.get("provenance", "") for r in test_v2)))
    print("By language:", dict(Counter(r["language"] for r in test_v2)))
    print("By family:", dict(Counter(r["family"] for r in test_v2)))
    print("By result:", dict(Counter(r["output"].get("result") for r in test_v2)))

    # Write 40 random test_v2 rows for manual hand-check
    hc_path = Path("results/v2/test_v2_handcheck_40.csv")
    hc_sample = rng.sample(test_v2, min(40, len(test_v2)))
    with open(hc_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["idx", "family", "language", "source", "provenance", "message", "output_json"])
        w.writeheader()
        for idx, r in enumerate(hc_sample, 1):
            w.writerow({
                "idx": idx, "family": r["family"], "language": r["language"],
                "source": r["source"], "provenance": r.get("provenance", ""),
                "message": r["message"], "output_json": json.dumps(r["output"], ensure_ascii=False),
            })
    print(f"Wrote 40-row hand-check CSV to {hc_path}")


if __name__ == "__main__":
    main()
