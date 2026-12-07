#!/usr/bin/env python3
"""Launch the 200-row v2 Invent pilot (4x50 rows, ~20 credits), run gates + normalizer compliance check."""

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
from normalize_labels import normalize_row, normalize_section8_row, verify_invariants
from validate_schema import load_schema, validate_row


def check_amount_row(msg: str, out: dict) -> list[str]:
    amt = out.get("amount")
    if amt is None:
        return []
    found = find_amounts_in_text(msg)
    return [] if amounts_match(float(amt), found) else [f"amount {amt} not in {found}"]

for line in open(".env"):
    if "=" in line and not line.startswith("#"):
        k, v = line.strip().split("=", 1)
        os.environ.setdefault(k, v)

CONVENTIONS_BRIEF = """
Follow these FROZEN v2 conventions strictly:
1. Output ONLY a JSON object matching the 11-field schema: result, reason, txn_type, amount, currency, channel, account_last4, counterparty, date, reference_id, balance_after.
2. date: YYYY-MM-DD ONLY if an explicit year is in the message; yearless dates (e.g. 26-JAN, 14 जनवरी) MUST be null.
3. counterparty: payee, payer, or merchant name as in text (null if none). ATM locations (ATM NAGPUR, ATM withdrawal) and standalone bank names (SBI, HDFC Bank) are NOT counterparties (null).
4. account_last4: any 4 masked digits identifying the account or card (XX1234, Card 5512). null if none.
5. reference_id: exact standalone token from message, or null.
6. result & txn_type:
   - Confirmed money-movement alerts (including failed/declined, fee debits, and failed+"will be refunded") -> result="parsed".
   - Balance-info alerts -> result="parsed", txn_type="balance_alert", amount=null. Minimum-balance penalty warnings -> result="not_transaction".
   - Mandate registration/activation/reminder notices (no money moved) -> result="not_transaction". Executed mandate debits -> result="parsed", txn_type="mandate".
   - Completed cashback/refund/reversal -> result="parsed", txn_type="refund". Cashback promos -> result="not_transaction".
   - Transaction holds/pending ("on hold", "transaction pending", "under clearing") -> result="uncertain".
   - OTPs, promos, KYC phishing, links, bill-due reminders -> result="not_transaction".
7. channel: null when no payment rail is stated (never use OTHER unless RTGS/ECS/NACH/cheque/wallet is explicitly named).
8. credit card "Available limit" -> balance_after=null.
"""

BATCHES = [
    ("v2_pilot_hi_50", "hi", "Generate 50 diverse Indian bank/UPI SMS messages in Devanagari Hindi (hi) across HDFC, SBI, ICICI, Axis, Kotak, Paytm, PhonePe. Include debits, credits, failed, refunds, mandates, balance alerts, OTP/KYC/bill-due not_transaction, and transaction holds (uncertain). Use realistic synthetic values.\n" + CONVENTIONS_BRIEF),
    ("v2_pilot_hinglish_50", "hinglish", "Generate 50 diverse Indian bank/UPI SMS messages in Romanised Hinglish (hinglish, e.g. 'A/c XX1234 se Rs.500 UPI se Zomato ko gaya') across seen banks/apps. Include debits, credits, failed, refunds, mandates, and hard-negative not_transaction/uncertain rows.\n" + CONVENTIONS_BRIEF),
    ("v2_pilot_failed_hardneg_50", "en", "Generate 50 diverse Indian bank/UPI SMS messages focusing on: (a) failed/declined transactions (including failed + 'will be refunded'), and (b) hard-negative not_transaction messages containing rupee amounts (OTPs with amounts, KYC phishing with links, credit card minimum-due reminders, mandate registration/upcoming reminders, cashback promos).\n" + CONVENTIONS_BRIEF),
    ("v2_pilot_seen_banks_50", "en", "Generate 50 diverse Indian bank/UPI SMS messages across PNB, Bank of Baroda, Canara Bank, IDFC First, Yes Bank, Kotak, Paytm, and PhonePe covering debits, credits, ATM withdrawals, card spends with 'Available limit', fee debits, and refunds.\n" + CONVENTIONS_BRIEF),
]


def parse_item_row(r: dict, lang_default: str, batch_name: str, ds_id: str) -> dict | None:
    msg = r.get("message") or r.get("prompt") or ""
    msg = msg.replace("Parse bank/UPI SMS to JSON:\n", "", 1).strip()
    out = r.get("output") or r.get("completion")
    if isinstance(out, str):
        try:
            out = json.loads(out)
        except json.JSONDecodeError:
            return None
    if not msg or not isinstance(out, dict):
        return None
    return {
        "message": msg,
        "output": out,
        "family": r.get("family") or batch_name,
        "language": r.get("language") or lang_default,
        "source": "adaption_invent",
        "bank_or_issuer": r.get("bank_or_issuer") or "various_seen",
        "generation_id": ds_id,
    }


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

    out_dir = Path("data/v2_pilot")
    out_dir.mkdir(parents=True, exist_ok=True)
    all_pilot = []

    existing_ds = {d.name: d.dataset_id for d in c.datasets.list().datasets if d.status in ("running", "succeeded")}
    for bname, lang_def, brief in BATCHES:
        if bname in existing_ds:
            ds_id = existing_ds[bname]
            print(f"Reusing existing {bname} ({ds_id})...")
        else:
            print(f"Launching {bname} (50 rows)...")
            task = c.datasets.invent(
                name=bname,
                dataset_prompt=brief,
                rows=50,
                training_type="instruction_dataset",
            )
            ds_id = getattr(task, "dataset_id", None) or getattr(task, "id", None) or task.model_dump().get("dataset_id") or task.model_dump().get("id")
        ds = c.datasets.wait_for_completion(dataset_id=ds_id)
        raw_path = out_dir / f"{bname}.csv"
        raw_path.write_bytes(c.datasets.download(dataset_id=ds.dataset_id).read())
        print(f"  Downloaded {bname} ({ds.dataset_id}) -> {raw_path}")

        rows = []
        with open(raw_path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                parsed = parse_item_row(r, lang_def, bname, ds.dataset_id)
                if parsed:
                    rows.append(parsed)

        # Gate pass rates
        g_schema = sum(1 for r in rows if validate_row(r["output"], schema) == [])
        g_str = sum(1 for r in rows if check_str_row(r["message"], r["output"]) == [])
        g_amt = sum(1 for r in rows if check_amount_row(r["message"], r["output"]) == [])
        g_ov = sum(1 for r in rows if r["message"].strip().lower() not in existing_msgs)
        clean = [
            r for r in rows
            if validate_row(r["output"], schema) == []
            and check_str_row(r["message"], r["output"]) == []
            and check_amount_row(r["message"], r["output"]) == []
            and r["message"].strip().lower() not in existing_msgs
        ]
        # Normalizer compliance check
        ch1, ch2 = [], []
        for idx, r in enumerate(clean):
            g1 = normalize_row(r["message"], r["output"], bname, idx, ch1)
            normalize_section8_row(r["message"], g1, bname, idx, ch2)
        rule_counts = Counter(x["rule_id"] for x in (ch1 + ch2))
        print(f"  [{bname}] parsed={len(rows)} | schema={g_schema}/{len(rows)} | str={g_str}/{len(rows)} | amt={g_amt}/{len(rows)} | no_overlap={g_ov}/{len(rows)} | clean={len(clean)}")
        print(f"  [{bname}] normalizer changes (compliance check): {dict(rule_counts)}")
        all_pilot.extend(clean)

    out_jsonl = out_dir / "pilot_clean.jsonl"
    with open(out_jsonl, "w", encoding="utf-8") as f:
        for r in all_pilot:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"\nSaved {len(all_pilot)} clean pilot rows to {out_jsonl}")

    # Write 15 random rows per batch to results/v2/pilot_review.md
    rng = random.Random(42)
    md = ["# v2 Pilot Review (15 random rows per batch)\n"]
    for bname, _, _ in BATCHES:
        b_rows = [r for r in all_pilot if r["family"] == bname]
        sample = rng.sample(b_rows, min(15, len(b_rows)))
        md.append(f"## {bname} (clean={len(b_rows)}, showing {len(sample)})\n")
        for i, r in enumerate(sample, 1):
            md.append(f"{i}. `{r['message']}`\n   - `{json.dumps(r['output'], ensure_ascii=False)}`")
        md.append("")
    Path("results/v2/pilot_review.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("Wrote results/v2/pilot_review.md")


if __name__ == "__main__":
    main()
