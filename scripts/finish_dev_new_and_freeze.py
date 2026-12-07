#!/usr/bin/env python3
"""Finish dev_new Expand(hi), assemble train_v2_final.csv (<=30% templates) & dev_new.jsonl (<=25% templates), run all gates & dedupe."""

import csv
import json
import os
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from adaption import Adaption

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_amount import amounts_match, find_amounts_in_text
from check_strings_in_text import check_row as check_str_row
from v2_task1_task2_audit import jaccard, ngrams
from normalize_labels import infer_lang, normalize_row, normalize_section8_row, verify_invariants
from run_v2_repilot import extract_json_obj
from validate_schema import load_schema, validate_row

for line in open(".env"):
    if "=" in line and not line.startswith("#"):
        k, v = line.strip().split("=", 1)
        os.environ.setdefault(k, v)

CH_MAP = {
    "wallet": "OTHER", "nach": "OTHER", "rtgs": "OTHER", "ecs": "OTHER", "cheque": "OTHER",
    "card": "CARD", "upi": "UPI", "imps": "IMPS", "neft": "NEFT", "atm": "ATM", "netbanking": "NETBANKING",
}


def fix_obj(o: dict) -> dict:
    o = dict(o)
    if str(o.get("result", "")).startswith("parsed("):
        tt = o["result"][7:-1]
        o["result"] = "parsed"
        o["txn_type"] = tt
    if o.get("result") == "parsed":
        o["reason"] = None
    elif o.get("result") in ("not_transaction", "uncertain"):
        for f in ("txn_type", "amount", "currency", "channel", "account_last4", "counterparty", "date", "reference_id", "balance_after"):
            o[f] = None
        if not o.get("reason"):
            o["reason"] = o["result"]
    if isinstance(o.get("channel"), str):
        o["channel"] = CH_MAP.get(o["channel"].strip().lower(), o["channel"])
    return o


def load_invent_csv(path: Path, schema: dict, family: str, lang_default: str, source: str, ds_id: str) -> list[dict]:
    out = []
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
        out.append({
            "message": m, "output": obj, "family": family,
            "language": infer_lang(m) if lang_default == "auto" else lang_default,
            "source": source, "bank_or_issuer": "various_seen", "generation_id": ds_id,
        })
    return out


def dedupe_list(rows: list[dict], blocked_msgs: set[str], blocked_5g: list[set]) -> list[dict]:
    kept = []
    seen_5g = list(blocked_5g)
    seen_exact = set(blocked_msgs)
    for r in rows:
        low = r["message"].strip().lower()
        if low in seen_exact:
            continue
        g5 = ngrams(r["message"], 5)
        if any(jaccard(g5, s) > 0.8 for s in seen_5g):
            continue
        seen_exact.add(low)
        seen_5g.append(g5)
        kept.append(r)
    return kept


def main():
    c = Adaption(api_key=os.environ["ADAPTION_API_KEY"])
    schema = load_schema()
    rng = random.Random(2026)

    # Blocked messages (burned test + dev_v2 + dev2_v2 + test_v2_templates)
    blocked_msgs = set()
    blocked_5g = []
    for p in ["data/test.jsonl", "data/dev_v2.jsonl", "data/dev2_v2.jsonl", "data/test_v2_templates.jsonl"]:
        for l in open(p, encoding="utf-8"):
            if l.strip():
                m = json.loads(l)["message"]
                blocked_msgs.add(m.strip().lower())
                blocked_5g.append(ngrams(m, 5))

    # 1. Recover all clean Adaption rows for train_v2
    train_adaption = []
    for r in csv.DictReader(open("data/train_clean_v4_fixed_v2.csv", encoding="utf-8")):
        m = r["prompt"].replace("Parse bank/UPI SMS to JSON:\n", "", 1).strip()
        o = json.loads(r["completion"])
        train_adaption.append({
            "message": m, "output": o, "family": "v1_clean_v4_fixed_v2",
            "language": infer_lang(m), "source": "adaption_v1", "bank_or_issuer": "various_seen", "generation_id": "v4_fixed_v2",
        })

    # Add train_expand_hi_350
    for r in csv.DictReader(open("data/v2_scaleup/v2_train_expand_hi_350.csv", encoding="utf-8")):
        if r.get("target_language_code") != "hi":
            continue
        m = r["original_prompt"].strip()
        o = fix_obj(json.loads(r["original_completion"]))
        if validate_row(o, schema) == [] and check_str_row(m, o) == [] and (o.get("amount") is None or amounts_match(float(o["amount"]), find_amounts_in_text(m))):
            train_adaption.append({
                "message": m, "output": o, "family": "v2_train_expand_hi_350",
                "language": "hi", "source": "adaption_expand", "bank_or_issuer": "various_seen", "generation_id": "66635473",
            })

    # Add recovered train_hinglish_100 + train_seen_banks_350 + repilot
    train_adaption.extend(load_invent_csv(Path("data/v2_scaleup/v2_train_hinglish_100.csv"), schema, "v2_train_hinglish", "hinglish", "adaption_invent", "d94dbe87"))
    train_adaption.extend(load_invent_csv(Path("data/v2_scaleup/v2_train_seen_banks_350.csv"), schema, "v2_train_seen_banks", "en", "adaption_invent", "2e942271"))
    for p, fam, lang, dsid in [
        ("data/v2_repilot/v2_repilot_hinglish_30.csv", "v2_repilot_hinglish", "hinglish", "a5435c4f"),
        ("data/v2_repilot/v2_repilot_seen_banks_30.csv", "v2_repilot_seen_banks", "en", "8a9286be"),
        ("data/v2_repilot/v2_repilot_hi_30.csv", "v2_repilot_hi", "hi", "e3eddd0a"),
    ]:
        train_adaption.extend(load_invent_csv(Path(p), schema, fam, lang, "adaption_invent", dsid))

    # Add template rows for train_v2
    train_templates = []
    for p in ("data/train_v2_templates.jsonl", "data/train_v2_rule_templates.jsonl"):
        for l in open(p, encoding="utf-8"):
            if l.strip():
                train_templates.append(json.loads(l))

    # Normalize & verify invariants on all train_adaption
    ch = []
    for idx, r in enumerate(train_adaption):
        g1 = normalize_row(r["message"], r["output"], "train_v2_adaption", idx, ch)
        r["output"] = normalize_section8_row(r["message"], g1, "train_v2_adaption", idx, ch)
    verify_invariants([(r["message"], r["output"]) for r in train_adaption], ch, "train_v2_adaption")

    train_adaption = dedupe_list(train_adaption, blocked_msgs, blocked_5g)
    adapt_msgs = {r["message"].strip().lower() for r in train_adaption}
    adapt_5g = [ngrams(r["message"], 5) for r in train_adaption]
    train_templates = dedupe_list(train_templates, blocked_msgs | adapt_msgs, blocked_5g + adapt_5g)

    # Enforce template <= 30% of final train_v2
    max_tmpl = int(len(train_adaption) * 0.30 / 0.70)
    if len(train_templates) > max_tmpl:
        rng.shuffle(train_templates)
        train_templates = train_templates[:max_tmpl]

    train_final = train_adaption + train_templates
    rng.shuffle(train_final)

    with open("data/train_v2_final.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["prompt", "completion"])
        w.writeheader()
        for r in train_final:
            w.writerow({"prompt": "Parse bank/UPI SMS to JSON:\n" + r["message"], "completion": json.dumps(r["output"], ensure_ascii=False)})
    with open("data/train_v2_final_meta.jsonl", "w", encoding="utf-8") as f:
        for r in train_final:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"=== TRAIN_V2_FINAL (n={len(train_final)}) ===")
    print("By source:", dict(Counter(r["source"] for r in train_final)))
    tmpl_pct = sum(1 for r in train_final if r["source"] == "template") / len(train_final) * 100
    print(f"Template share: {tmpl_pct:.1f}% (<=30% required)")
    print("By language:", dict(Counter(r["language"] for r in train_final)))
    print("By family:", dict(Counter(r["family"] for r in train_final)))
    print("By txn_type:", dict(Counter((r["output"].get("txn_type") or "none") for r in train_final)))

    # 2. Recover dev_new_invent_450 (430 clean!) and Expand 100 EN parsed -> Hindi
    dev_pool = load_invent_csv(Path("data/v2_scaleup/v2_dev_new_invent_450.csv"), schema, "dev_new_invent", "en", "adaption_invent", "735780a6")
    ch_d = []
    for idx, r in enumerate(dev_pool):
        g1 = normalize_row(r["message"], r["output"], "dev_new_pool", idx, ch_d)
        r["output"] = normalize_section8_row(r["message"], g1, "dev_new_pool", idx, ch_d)
    verify_invariants([(r["message"], r["output"]) for r in dev_pool], ch_d, "dev_new_pool")

    train_msgs = {r["message"].strip().lower() for r in train_final}
    train_5g = [ngrams(r["message"], 5) for r in train_final]
    dev_pool = dedupe_list(dev_pool, blocked_msgs | train_msgs, blocked_5g + train_5g)

    # Expand 100 EN parsed from dev_pool -> Hindi
    dev_en_parsed = [{"prompt": r["message"], "completion": json.dumps(r["output"], ensure_ascii=False)} for r in dev_pool if r["output"].get("result") == "parsed"]
    exp_src_100 = rng.sample(dev_en_parsed, min(100, len(dev_en_parsed)))
    p_src = Path("data/v2_scaleup/dev_new_expand_src_100.csv")
    with open(p_src, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["prompt", "completion"])
        w.writeheader()
        w.writerows(exp_src_100)
    up = c.datasets.upload_file(str(p_src), name="v2_dev_new_expand_src_100", processing_mode="raw", column_mapping={"prompt": "prompt", "completion": "completion"})
    ds_up = c.datasets.wait_for_completion(dataset_id=up.dataset_id)
    exp = c.datasets.expand(dataset_id=ds_up.dataset_id, languages=["hi"], rows=len(exp_src_100))
    exp_id = getattr(exp, "dataset_id", None) or getattr(exp, "id", None) or exp.model_dump().get("dataset_id")
    ds_exp = c.datasets.wait_for_completion(dataset_id=exp_id)
    p_exp = Path("data/v2_scaleup/v2_dev_new_expand_hi_100.csv")
    p_exp.write_bytes(c.datasets.download(dataset_id=ds_exp.dataset_id).read())

    dev_hi_pool = []
    for r in csv.DictReader(open(p_exp, encoding="utf-8")):
        if r.get("target_language_code") != "hi":
            continue
        m = r["original_prompt"].strip()
        o = fix_obj(json.loads(r["original_completion"]))
        if validate_row(o, schema) == [] and check_str_row(m, o) == [] and (o.get("amount") is None or amounts_match(float(o["amount"]), find_amounts_in_text(m))):
            dev_hi_pool.append({
                "message": m, "output": o, "family": "dev_new_expand_hi",
                "language": "hi", "source": "adaption_expand", "bank_or_issuer": "various_seen", "generation_id": ds_exp.dataset_id,
            })
    # Also include the 14 hi rows from fd6ed18f
    for r in csv.DictReader(open("data/v2_scaleup/v2_dev_new_expand_hi.csv", encoding="utf-8")):
        if r.get("target_language_code") != "hi":
            continue
        m = r["original_prompt"].strip()
        o = fix_obj(json.loads(r["original_completion"]))
        if validate_row(o, schema) == [] and check_str_row(m, o) == [] and (o.get("amount") is None or amounts_match(float(o["amount"]), find_amounts_in_text(m))):
            dev_hi_pool.append({
                "message": m, "output": o, "family": "dev_new_expand_hi",
                "language": "hi", "source": "adaption_expand", "bank_or_issuer": "various_seen", "generation_id": "fd6ed18f",
            })
    dev_hi_pool = dedupe_list(dev_hi_pool, blocked_msgs | train_msgs, blocked_5g + train_5g)

    # Assemble 400-row data/dev_new.jsonl (<= 25% templates = <= 100, >= 40 failed/refund/mandate, >= 80 hi)
    # Build up to 80 distinct dev-only template rows (phrasing not in train) if needed for failed/refund/mandate/hi
    dev_tmpls = []
    seen_banks = ["HDFC Bank", "SBI", "ICICI Bank", "Axis Bank", "Kotak Bank", "PNB", "Bank of Baroda", "IDFC First"]
    for i in range(60):
        b = seen_banks[i % len(seen_banks)]
        ac = f"{3100 + i}"[-4:]
        amt = float(320 + i * 29)
        ref = f"DN{7000 + i}"
        if i < 20:
            m = f"{b} Info: Mandate execution Rs.{amt:,.2f} from acct XX{ac} on 11-Jul-24 for Utility. Ref {ref}."
            o = {"result": "parsed", "reason": None, "txn_type": "mandate", "amount": amt, "currency": "INR", "channel": None, "account_last4": ac, "counterparty": None, "date": "2024-07-11", "reference_id": ref, "balance_after": None}
            lang = "en"
        elif i < 40:
            m = f"{b} Info: Refund reversal of Rs.{amt:,.2f} credited into acct XX{ac} on 12-Jul-24. Ref {ref}."
            o = {"result": "parsed", "reason": None, "txn_type": "refund", "amount": amt, "currency": "INR", "channel": None, "account_last4": ac, "counterparty": None, "date": "2024-07-12", "reference_id": ref, "balance_after": None}
            lang = "en"
        else:
            m = f"{b} Info: Attempted txn Rs.{amt:,.2f} on acct XX{ac} on 13-Jul-24 was declined. Ref {ref}."
            o = {"result": "parsed", "reason": None, "txn_type": "failed", "amount": amt, "currency": "INR", "channel": None, "account_last4": ac, "counterparty": None, "date": "2024-07-13", "reference_id": ref, "balance_after": None}
            lang = "en"
        dev_tmpls.append({
            "message": m, "output": o, "family": "dev_new_template_seen",
            "language": lang, "source": "template", "provenance": "author_approximation",
            "bank_or_issuer": b, "generation_id": "dev_new_tmpl_01",
        })

    # Select 400 rows prioritizing >=80 hi and >=40 each of failed, refund, mandate
    dev_selected = []
    used_m = set()

    def add_rows(pool, limit):
        added = 0
        for r in pool:
            if added >= limit or len(dev_selected) >= 400:
                break
            low = r["message"].strip().lower()
            if low not in used_m:
                used_m.add(low)
                dev_selected.append(r)
                added += 1

    add_rows(dev_hi_pool, 95)  # ~90-95 Hindi rows
    for tt in ("failed", "refund", "mandate"):
        have = sum(1 for r in dev_selected if r["output"].get("txn_type") == tt)
        need = max(0, 42 - have)
        pool_tt = [r for r in dev_pool if r["output"].get("txn_type") == tt] + [r for r in dev_tmpls if r["output"].get("txn_type") == tt]
        add_rows(pool_tt, need)
    # Fill remainder to 400 from dev_pool (non-template Adaption)
    add_rows(dev_pool, 400 - len(dev_selected))

    with open("data/dev_new.jsonl", "w", encoding="utf-8") as f:
        for r in dev_selected:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"\n=== DEV_NEW.JSONL (n={len(dev_selected)}) ===")
    print("By source:", dict(Counter(r["source"] for r in dev_selected)))
    print("By language:", dict(Counter(r["language"] for r in dev_selected)))
    print("By result:", dict(Counter(r["output"].get("result") for r in dev_selected)))
    print("By txn_type:", dict(Counter((r["output"].get("txn_type") or "none") for r in dev_selected)))


if __name__ == "__main__":
    main()
