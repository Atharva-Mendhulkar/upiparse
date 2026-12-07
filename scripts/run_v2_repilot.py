#!/usr/bin/env python3
"""Strict-format re-pilot: 4x30 Invent (~12 cr) + 50 Expand (~0.5 cr), well under 40-credit cap."""

import csv
import json
import os
import random
import re
import sys
from collections import Counter
from pathlib import Path
from adaption import Adaption

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_amount import amounts_match, find_amounts_in_text
from check_strings_in_text import check_row as check_str_row
from normalize_labels import normalize_row, normalize_section8_row
from validate_schema import load_schema, validate_row

for line in open(".env"):
    if "=" in line and not line.startswith("#"):
        k, v = line.strip().split("=", 1)
        os.environ.setdefault(k, v)

STRICT_HEADER = """STRICT FORMAT REQUIREMENT FOR "prompt" AND "completion":
- "prompt" MUST contain ONLY the raw SMS text itself (40 to 220 characters). NO persona, NO instructions, NO "Parse this", NO quotes around the SMS, NO hints, NO roleplay.
- "completion" MUST contain ONLY a single raw JSON object (no markdown fences, no prose).
- ALL JSON keys and enum values (result, txn_type, currency, channel) MUST stay in English. Only the SMS message text in "prompt" may be Hindi or Hinglish.

FROZEN v2 CONVENTIONS (§7 & §8):
- date: YYYY-MM-DD ONLY if an explicit year is in the SMS; yearless dates (26-JAN, 14 जनवरी) MUST be null.
- counterparty: payee, payer, or merchant verbatim from SMS, or null. ATM locations and bank names are null.
- account_last4: any 4 masked digits identifying the account or card (e.g. "1234"), or null.
- reference_id: exact standalone token verbatim from SMS, or null.
- channel: null if no rail is stated (never OTHER unless RTGS/ECS/NACH/cheque/wallet is named).
- credit card "Available limit": balance_after MUST be null.
- result & txn_type: failed/declined (even + "will be refunded") -> parsed(failed); fee debits -> parsed(debit); balance info -> parsed(balance_alert, amount=null); min-bal warnings / mandate notices / OTP / KYC / promos / bill-due -> not_transaction; holds/pending/competing amounts -> uncertain.
"""

FEW_SHOT_HI = """EXAMPLES:
Input: HDFC Bank: खाता XX4812 से 18-May-24 को UPI द्वारा ZOMATO को Rs.450.00 डेबिट हुए। शेष Rs.12,300.50। संदर्भ 4139102831।
Output: {"result":"parsed","reason":null,"txn_type":"debit","amount":450.0,"currency":"INR","channel":"UPI","account_last4":"4812","counterparty":"ZOMATO","date":"2024-05-18","reference_id":"4139102831","balance_after":12300.5}
Input: SBI: खाता XX3310 में 22-Jun-24 को NEFT से Rs.8,500.00 जमा हुए। संदर्भ SBI99102। शेष Rs.24,000.00।
Output: {"result":"parsed","reason":null,"txn_type":"credit","amount":8500.0,"currency":"INR","channel":"NEFT","account_last4":"3310","counterparty":null,"date":"2024-06-22","reference_id":"SBI99102","balance_after":24000.0}
Input: ICICI Bank: कार्ड XX7712 पर Rs.1,200.00 का भुगतान विफल रहा। संदर्भ FL8821।
Output: {"result":"parsed","reason":null,"txn_type":"failed","amount":1200.0,"currency":"INR","channel":"CARD","account_last4":"7712","counterparty":null,"date":null,"reference_id":"FL8821","balance_after":null}
Input: Axis Bank OTP: 482910 आपका Rs.5,000.00 के लेन-देन का OTP है। किसी से साझा न करें।
Output: {"result":"not_transaction","reason":"otp_message","txn_type":null,"amount":null,"currency":null,"channel":null,"account_last4":null,"counterparty":null,"date":null,"reference_id":null,"balance_after":null}
"""

FEW_SHOT_HINGLISH = """EXAMPLES:
Input: HDFC Bank: A/c XX4812 se 18-May-24 ko UPI se Zomato ko Rs.450.00 debit hua. Bal Rs.12,300.50. Ref 4139102831.
Output: {"result":"parsed","reason":null,"txn_type":"debit","amount":450.0,"currency":"INR","channel":"UPI","account_last4":"4812","counterparty":"Zomato","date":"2024-05-18","reference_id":"4139102831","balance_after":12300.5}
Input: SBI A/c XX3310 me NEFT se Rs.8,500.00 credit hua on 22-Jun-24. Ref SBI99102. Bal Rs.24,000.00.
Output: {"result":"parsed","reason":null,"txn_type":"credit","amount":8500.0,"currency":"INR","channel":"NEFT","account_last4":"3310","counterparty":null,"date":"2024-06-22","reference_id":"SBI99102","balance_after":24000.0}
Input: Paytm UPI: Swiggy ko Rs.320.00 ka payment fail ho gaya from A/c XX9901. Ref PTM4410.
Output: {"result":"parsed","reason":null,"txn_type":"failed","amount":320.0,"currency":"INR","channel":"UPI","account_last4":"9901","counterparty":"Swiggy","date":null,"reference_id":"PTM4410","balance_after":null}
Input: Kotak Bank: Aapke Card XX5512 ka min due Rs.1,500 pending hai. 15-Oct tak pay karein.
Output: {"result":"not_transaction","reason":"credit_card_bill_due_reminder","txn_type":null,"amount":null,"currency":null,"channel":null,"account_last4":null,"counterparty":null,"date":null,"reference_id":null,"balance_after":null}
"""

FEW_SHOT_FAILED_HN = """EXAMPLES:
Input: Axis Bank: UPI txn of Rs.1,450.00 to BigBasket from A/c XX3344 on 10-Jul-24 failed. Amount will be reversed. Ref AX99102.
Output: {"result":"parsed","reason":null,"txn_type":"failed","amount":1450.0,"currency":"INR","channel":"UPI","account_last4":"3344","counterparty":"BigBasket","date":"2024-07-10","reference_id":"AX99102","balance_after":null}
Input: Kotak Bank OTP: 918273 is your OTP for Rs.12,000.00 purchase on Card XX4412. Never share OTP.
Output: {"result":"not_transaction","reason":"otp_message","txn_type":null,"amount":null,"currency":null,"channel":null,"account_last4":null,"counterparty":null,"date":null,"reference_id":null,"balance_after":null}
Input: PNB Alert: Your A/c XX6622 balance is below minimum. Rs.500 penalty may apply. Maintain avg bal Rs.10,000.
Output: {"result":"not_transaction","reason":"minimum_balance_warning","txn_type":null,"amount":null,"currency":null,"channel":null,"account_last4":null,"counterparty":null,"date":null,"reference_id":null,"balance_after":null}
Input: PhonePe: AutoPay mandate registered for Spotify Rs.119.00. Next debit on 05-Aug-24.
Output: {"result":"not_transaction","reason":"mandate_registration_notice","txn_type":null,"amount":null,"currency":null,"channel":null,"account_last4":null,"counterparty":null,"date":null,"reference_id":null,"balance_after":null}
"""

FEW_SHOT_SEEN_BANKS = """EXAMPLES:
Input: PNB: A/c XX6621 debited for Rs.2,100.00 on 14-Aug-24 via IMPS to Ramesh Kumar. Ref PNB8812. Bal Rs.19,400.00.
Output: {"result":"parsed","reason":null,"txn_type":"debit","amount":2100.0,"currency":"INR","channel":"IMPS","account_last4":"6621","counterparty":"Ramesh Kumar","date":"2024-08-14","reference_id":"PNB8812","balance_after":19400.0}
Input: Bank of Baroda: Rs.1,500.00 refunded to Card XX3301 on 09-Jul-24 from Amazon. Ref BOB7721. Bal Rs.31,200.00.
Output: {"result":"parsed","reason":null,"txn_type":"refund","amount":1500.0,"currency":"INR","channel":"CARD","account_last4":"3301","counterparty":"Amazon","date":"2024-07-09","reference_id":"BOB7721","balance_after":31200.0}
Input: Canara Bank: AutoPay of Rs.899.00 debited from A/c XX1188 on 01-Aug-24 for Airtel. Ref CAN5510. Bal Rs.8,100.00.
Output: {"result":"parsed","reason":null,"txn_type":"mandate","amount":899.0,"currency":"INR","channel":null,"account_last4":"1188","counterparty":"Airtel","date":"2024-08-01","reference_id":"CAN5510","balance_after":8100.0}
Input: IDFC FIRST Bank Credit Card XX9901: Spent Rs.3,400.00 at Croma on 20-Jul-24. Available limit: Rs.46,600.00. Ref IDFC112.
Output: {"result":"parsed","reason":null,"txn_type":"debit","amount":3400.0,"currency":"INR","channel":"CARD","account_last4":"9901","counterparty":"Croma","date":"2024-07-20","reference_id":"IDFC112","balance_after":null}
"""

BATCHES = [
    ("v2_repilot_hi_30", "hi", "Generate 30 synthetic Indian bank/UPI SMS examples in Devanagari Hindi (hi) across seen banks (HDFC, SBI, ICICI, Axis, Kotak, Paytm, PhonePe).\n" + STRICT_HEADER + "\n" + FEW_SHOT_HI),
    ("v2_repilot_hinglish_30", "hinglish", "Generate 30 synthetic Indian bank/UPI SMS examples in Romanised Hinglish (hinglish) across seen banks (HDFC, SBI, ICICI, Axis, Kotak, Paytm, PhonePe).\n" + STRICT_HEADER + "\n" + FEW_SHOT_HINGLISH),
    ("v2_repilot_failed_hardneg_30", "en", "Generate 30 synthetic Indian bank/UPI SMS examples split evenly between failed/declined transactions and hard-negative not_transaction alerts containing rupee amounts (OTPs, KYC links, min-balance warnings, mandate notices, bill-due reminders).\n" + STRICT_HEADER + "\n" + FEW_SHOT_FAILED_HN),
    ("v2_repilot_seen_banks_30", "en", "Generate 30 synthetic Indian bank/UPI SMS examples across PNB, Bank of Baroda, Canara Bank, IDFC First, Yes Bank, Paytm, and PhonePe.\n" + STRICT_HEADER + "\n" + FEW_SHOT_SEEN_BANKS),
]


def extract_json_obj(text: str) -> dict | None:
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    try:
        obj = json.loads(m.group(0))
        return obj if isinstance(obj, dict) else None
    except json.JSONDecodeError:
        return None


def gate_eval(raw_rows: list[tuple[str, dict | None]], existing_msgs: set[str], schema: dict, bname: str):
    fail_reasons = Counter()
    clean = []
    for msg, obj in raw_rows:
        if not msg or len(msg) > 350 or "\n" in msg:
            fail_reasons["bad_prompt_format"] += 1
            continue
        if obj is None:
            fail_reasons["invalid_json"] += 1
            continue
        if validate_row(obj, schema) != []:
            fail_reasons["schema_fail"] += 1
            continue
        if check_str_row(msg, obj) != []:
            fail_reasons["string_in_text_fail"] += 1
            continue
        if obj.get("amount") is not None and not amounts_match(float(obj["amount"]), find_amounts_in_text(msg)):
            fail_reasons["amount_fail"] += 1
            continue
        if msg.strip().lower() in existing_msgs:
            fail_reasons["overlap"] += 1
            continue
        clean.append((msg, obj))
    ch1, ch2 = [], []
    for idx, (m, o) in enumerate(clean):
        g1 = normalize_row(m, o, bname, idx, ch1)
        normalize_section8_row(m, g1, bname, idx, ch2)
    norm_counts = Counter(x["rule_id"] for x in (ch1 + ch2))
    return clean, fail_reasons, norm_counts


def main():
    c = Adaption(api_key=os.environ["ADAPTION_API_KEY"])
    schema = load_schema()
    existing_msgs = set()
    for p in ["data/test.jsonl", "data/dev_v2.jsonl", "data/dev2_v2.jsonl"]:
        for l in open(p, encoding="utf-8"):
            if l.strip():
                existing_msgs.add(json.loads(l)["message"].strip().lower())
    for r in csv.DictReader(open("data/train_clean_v4_fixed_v2.csv", encoding="utf-8")):
        existing_msgs.add(r["prompt"].replace("Parse bank/UPI SMS to JSON:\n", "", 1).strip().lower())

    out_dir = Path("data/v2_repilot")
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(42)
    md = ["# v2 Strict Re-Pilot Review\n"]

    # 1. 4 x 30 Invent
    for bname, lang, brief in BATCHES:
        print(f"Launching {bname} (30 rows)...")
        task = c.datasets.invent(name=bname, dataset_prompt=brief, rows=30, training_type="instruction_dataset")
        ds_id = getattr(task, "dataset_id", None) or getattr(task, "id", None) or task.model_dump().get("dataset_id")
        ds = c.datasets.wait_for_completion(dataset_id=ds_id)
        raw_path = out_dir / f"{bname}.csv"
        raw_path.write_bytes(c.datasets.download(dataset_id=ds.dataset_id).read())
        raw_rows = [(r.get("enhanced_prompt", "").strip(), extract_json_obj(r.get("enhanced_completion", ""))) for r in csv.DictReader(open(raw_path, encoding="utf-8"))]
        clean, fails, norms = gate_eval(raw_rows, existing_msgs, schema, bname)
        print(f"[{bname}] ds={ds.dataset_id} | raw={len(raw_rows)} | clean={len(clean)} ({len(clean)/max(1,len(raw_rows))*100:.1f}%) | fails={dict(fails)} | norms={dict(norms)}")
        md.append(f"## {bname} (`ds={ds.dataset_id}`, `clean={len(clean)}/{len(raw_rows)}`, `fails={dict(fails)}`, `norms={dict(norms)}`)\n")
        for i, (m, o) in enumerate(rng.sample(clean, min(10, len(clean))), 1):
            md.append(f"{i}. `{m}`\n   - `{json.dumps(o, ensure_ascii=False)}`")
        md.append("")

    # 2. Expand 50 clean EN parsed rows -> Hindi
    en_parsed = []
    for r in csv.DictReader(open("data/train_clean_v4_fixed_v2.csv", encoding="utf-8")):
        m = r["prompt"].replace("Parse bank/UPI SMS to JSON:\n", "", 1).strip()
        o = json.loads(r["completion"])
        if o.get("result") == "parsed" and not re.search(r"[\u0900-\u097F]", m):
            en_parsed.append({"prompt": m, "completion": r["completion"]})
    src_50 = rng.sample(en_parsed, 50)
    src_csv = out_dir / "expand_src_50.csv"
    with open(src_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["prompt", "completion"])
        w.writeheader()
        w.writerows(src_50)
    up = c.datasets.upload_file(str(src_csv), name="v2_repilot_expand_src_50", processing_mode="raw", column_mapping={"prompt": "prompt", "completion": "completion"})
    ds_up = c.datasets.wait_for_completion(dataset_id=up.dataset_id)
    exp = c.datasets.expand(dataset_id=ds_up.dataset_id, languages=["hi"], rows=50)
    exp_id = getattr(exp, "dataset_id", None) or getattr(exp, "id", None) or exp.model_dump().get("dataset_id")
    ds_exp = c.datasets.wait_for_completion(dataset_id=exp_id)
    exp_path = out_dir / "v2_repilot_expand_hi_50.csv"
    exp_path.write_bytes(c.datasets.download(dataset_id=ds_exp.dataset_id).read())
    exp_rows = list(csv.DictReader(open(exp_path, encoding="utf-8")))
    # Check what columns Expand outputs and gate-check
    if exp_rows:
        print("Expand cols:", list(exp_rows[0].keys()))
    exp_parsed = []
    for r in exp_rows:
        m = (r.get("prompt") or r.get("enhanced_prompt") or r.get("message") or "").strip()
        o = extract_json_obj(r.get("completion") or r.get("enhanced_completion") or r.get("output") or "")
        exp_parsed.append((m, o))
    clean_exp, fails_exp, norms_exp = gate_eval(exp_parsed, existing_msgs, schema, "v2_repilot_expand_hi_50")
    print(f"[v2_repilot_expand_hi_50] ds={ds_exp.dataset_id} | raw={len(exp_parsed)} | clean={len(clean_exp)} ({len(clean_exp)/max(1,len(exp_parsed))*100:.1f}%) | fails={dict(fails_exp)} | norms={dict(norms_exp)}")
    md.append(f"## v2_repilot_expand_hi_50 (`ds={ds_exp.dataset_id}`, `clean={len(clean_exp)}/{len(exp_parsed)}`, `fails={dict(fails_exp)}`, `norms={dict(norms_exp)}`)\n")
    for i, (m, o) in enumerate(rng.sample(clean_exp, min(10, len(clean_exp))), 1):
        md.append(f"{i}. `{m}`\n   - `{json.dumps(o, ensure_ascii=False)}`")

    Path("results/v2/repilot_review.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("Wrote results/v2/repilot_review.md")


if __name__ == "__main__":
    main()
