#!/usr/bin/env python3
"""Run v2 train scale-up (Expand hi 350, Hinglish 100, Seen banks 350) + dev_new generation (450 Invent + 120 Expand)."""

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
from normalize_labels import normalize_row, normalize_section8_row, verify_invariants
from run_v2_repilot import FEW_SHOT_HINGLISH, FEW_SHOT_SEEN_BANKS, STRICT_HEADER, extract_json_obj
from validate_schema import load_schema, validate_row

for line in open(".env"):
    if "=" in line and not line.startswith("#"):
        k, v = line.strip().split("=", 1)
        os.environ.setdefault(k, v)


def gate_and_normalize(raw_rows: list[tuple[str, dict | None]], existing_msgs: set[str], schema: dict, bname: str, default_lang: str, source: str, gen_id: str):
    clean = []
    fails = Counter()
    ch1, ch2 = [], []
    for idx, (msg, obj) in enumerate(raw_rows):
        if not msg or len(msg) > 350 or "\n" in msg:
            fails["bad_prompt_format"] += 1
            continue
        if obj is None:
            fails["invalid_json"] += 1
            continue
        if validate_row(obj, schema) != []:
            fails["schema_fail"] += 1
            continue
        if check_str_row(msg, obj) != []:
            fails["string_in_text_fail"] += 1
            continue
        if obj.get("amount") is not None and not amounts_match(float(obj["amount"]), find_amounts_in_text(msg)):
            fails["amount_fail"] += 1
            continue
        low = msg.strip().lower()
        if low in existing_msgs:
            fails["overlap_or_dup"] += 1
            continue
        existing_msgs.add(low)
        g1 = normalize_row(msg, obj, bname, len(clean), ch1)
        g2 = normalize_section8_row(msg, g1, bname, len(clean), ch2)
        clean.append({
            "message": msg,
            "output": g2,
            "family": bname,
            "language": default_lang,
            "source": source,
            "bank_or_issuer": "various_seen",
            "generation_id": gen_id,
        })
    verify_invariants([(r["message"], r["output"]) for r in clean], ch1 + ch2, bname)
    return clean, fails


def main():
    c = Adaption(api_key=os.environ["ADAPTION_API_KEY"])
    schema = load_schema()
    rng = random.Random(2026)

    # Load all existing messages for overlap checks
    existing_msgs = set()
    for p in ["data/test.jsonl", "data/dev_v2.jsonl", "data/dev2_v2.jsonl", "data/test_v2_templates.jsonl", "data/train_v2_templates.jsonl", "data/train_v2_rule_templates.jsonl"]:
        for l in open(p, encoding="utf-8"):
            if l.strip():
                existing_msgs.add(json.loads(l)["message"].strip().lower())
    train_v2_rows = list(csv.DictReader(open("data/train_clean_v4_fixed_v2.csv", encoding="utf-8")))
    for r in train_v2_rows:
        existing_msgs.add(r["prompt"].replace("Parse bank/UPI SMS to JSON:\n", "", 1).strip().lower())

    out_dir = Path("data/v2_scaleup")
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Stratified 350 EN parsed rows from TRAIN ONLY -> Expand (hi)
    by_tt = defaultdict(list)
    for r in train_v2_rows:
        m = r["prompt"].replace("Parse bank/UPI SMS to JSON:\n", "", 1).strip()
        o = json.loads(r["completion"])
        if o.get("result") == "parsed" and not re.search(r"[\u0900-\u097F]", m):
            by_tt[o.get("txn_type")].append({"prompt": m, "completion": r["completion"]})

    strat = []
    for tt in ("failed", "refund", "mandate", "balance_alert"):
        take = rng.sample(by_tt[tt], min(50, len(by_tt[tt])))
        strat.extend(take)
    rem = 350 - len(strat)
    dc_pool = by_tt["debit"] + by_tt["credit"]
    strat.extend(rng.sample(dc_pool, rem))
    rng.shuffle(strat)

    src_350_path = out_dir / "train_expand_src_350.csv"
    with open(src_350_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["prompt", "completion"])
        w.writeheader()
        w.writerows(strat)
    print(f"Prepared {len(strat)} stratified EN train sources for Expand (hi)")

    up = c.datasets.upload_file(str(src_350_path), name="v2_train_expand_src_350", processing_mode="raw", column_mapping={"prompt": "prompt", "completion": "completion"})
    ds_up = c.datasets.wait_for_completion(dataset_id=up.dataset_id)
    exp = c.datasets.expand(dataset_id=ds_up.dataset_id, languages=["hi"], rows=350)
    exp_id = getattr(exp, "dataset_id", None) or getattr(exp, "id", None) or exp.model_dump().get("dataset_id")
    ds_exp = c.datasets.wait_for_completion(dataset_id=exp_id)
    exp_path = out_dir / "v2_train_expand_hi_350.csv"
    exp_path.write_bytes(c.datasets.download(dataset_id=ds_exp.dataset_id).read())
    exp_raw = [
        (r["original_prompt"].strip(), extract_json_obj(r["original_completion"]))
        for r in csv.DictReader(open(exp_path, encoding="utf-8"))
        if r.get("target_language_code") == "hi"
    ]
    clean_exp, fails_exp = gate_and_normalize(exp_raw, existing_msgs, schema, "v2_train_expand_hi_350", "hi", "adaption_expand", ds_exp.dataset_id)
    print(f"[v2_train_expand_hi_350] ds={ds_exp.dataset_id} | raw={len(exp_raw)} | clean={len(clean_exp)} ({len(clean_exp)/max(1,len(exp_raw))*100:.1f}%) | fails={dict(fails_exp)}")

    # 2. Hinglish +100 Invent & Seen Banks +350 Invent
    invent_jobs = [
        ("v2_train_hinglish_100", 100, "hinglish", "Generate 100 synthetic Indian bank/UPI SMS examples in Romanised Hinglish (hinglish) across seen banks (HDFC, SBI, ICICI, Axis, Kotak, Paytm, PhonePe).\n" + STRICT_HEADER + "\n" + FEW_SHOT_HINGLISH),
        ("v2_train_seen_banks_350", 350, "en", "Generate 350 synthetic Indian bank/UPI SMS examples across PNB, Bank of Baroda, Canara Bank, IDFC First, Yes Bank, Paytm, and PhonePe.\n" + STRICT_HEADER + "\n" + FEW_SHOT_SEEN_BANKS),
    ]
    invent_clean = {}
    for bname, nrows, lang, brief in invent_jobs:
        print(f"Launching {bname} ({nrows} rows)...")
        task = c.datasets.invent(name=bname, dataset_prompt=brief, rows=nrows, training_type="instruction_dataset")
        ds_id = getattr(task, "dataset_id", None) or getattr(task, "id", None) or task.model_dump().get("dataset_id")
        ds = c.datasets.wait_for_completion(dataset_id=ds_id)
        p = out_dir / f"{bname}.csv"
        p.write_bytes(c.datasets.download(dataset_id=ds.dataset_id).read())
        raw = [(r.get("enhanced_prompt", "").strip(), extract_json_obj(r.get("enhanced_completion", ""))) for r in csv.DictReader(open(p, encoding="utf-8"))]
        cl, fl = gate_and_normalize(raw, existing_msgs, schema, bname, lang, "adaption_invent", ds.dataset_id)
        invent_clean[bname] = cl
        print(f"[{bname}] ds={ds.dataset_id} | raw={len(raw)} | clean={len(cl)} ({len(cl)/max(1,len(raw))*100:.1f}%) | fails={dict(fl)}")

    # Save all train scale-up clean rows
    train_add = clean_exp + invent_clean["v2_train_hinglish_100"] + invent_clean["v2_train_seen_banks_350"]
    with open(out_dir / "train_adaption_clean.jsonl", "w", encoding="utf-8") as f:
        for r in train_add:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    # 3. Separate dev_new Invent (450 rows) + Expand (120 rows from dev_new clean EN parsed)
    dev_brief = (
        "Generate 450 synthetic Indian bank/UPI SMS examples across HDFC, SBI, ICICI, Axis, Kotak, PNB, BoB, Paytm, and PhonePe. "
        "Include ~25% failed/declined, ~25% refund/reversal, ~20% AutoPay/mandate debits, ~15% debit/credit, and ~15% uncertain/not_transaction.\n"
        + STRICT_HEADER + "\n" + FEW_SHOT_SEEN_BANKS
    )
    print("Launching v2_dev_new_invent_450 (450 rows)...")
    t_dev = c.datasets.invent(name="v2_dev_new_invent_450", dataset_prompt=dev_brief, rows=450, training_type="instruction_dataset")
    ds_dev_id = getattr(t_dev, "dataset_id", None) or getattr(t_dev, "id", None) or t_dev.model_dump().get("dataset_id")
    ds_dev = c.datasets.wait_for_completion(dataset_id=ds_dev_id)
    p_dev = out_dir / "v2_dev_new_invent_450.csv"
    p_dev.write_bytes(c.datasets.download(dataset_id=ds_dev.dataset_id).read())
    raw_dev = [(r.get("enhanced_prompt", "").strip(), extract_json_obj(r.get("enhanced_completion", ""))) for r in csv.DictReader(open(p_dev, encoding="utf-8"))]
    cl_dev, fl_dev = gate_and_normalize(raw_dev, existing_msgs, schema, "v2_dev_new_invent_450", "en", "adaption_invent", ds_dev.dataset_id)
    print(f"[v2_dev_new_invent_450] ds={ds_dev.dataset_id} | raw={len(raw_dev)} | clean={len(cl_dev)} ({len(cl_dev)/max(1,len(raw_dev))*100:.1f}%) | fails={dict(fl_dev)}")

    # Expand 120 clean parsed rows from cl_dev (NOT in train_v2!) -> Hindi
    dev_en_parsed = [{"prompt": r["message"], "completion": json.dumps(r["output"], ensure_ascii=False)} for r in cl_dev if r["output"].get("result") == "parsed"]
    dev_exp_src = rng.sample(dev_en_parsed, min(120, len(dev_en_parsed)))
    p_dev_src = out_dir / "dev_new_expand_src_120.csv"
    with open(p_dev_src, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["prompt", "completion"])
        w.writeheader()
        w.writerows(dev_exp_src)
    up_d = c.datasets.upload_file(str(p_dev_src), name="v2_dev_new_expand_src", processing_mode="raw", column_mapping={"prompt": "prompt", "completion": "completion"})
    ds_upd = c.datasets.wait_for_completion(dataset_id=up_d.dataset_id)
    exp_d = c.datasets.expand(dataset_id=ds_upd.dataset_id, languages=["hi"], rows=len(dev_exp_src))
    exp_did = getattr(exp_d, "dataset_id", None) or getattr(exp_d, "id", None) or exp_d.model_dump().get("dataset_id")
    ds_expd = c.datasets.wait_for_completion(dataset_id=exp_did)
    p_expd = out_dir / "v2_dev_new_expand_hi.csv"
    p_expd.write_bytes(c.datasets.download(dataset_id=ds_expd.dataset_id).read())
    raw_expd = [
        (r["original_prompt"].strip(), extract_json_obj(r["original_completion"]))
        for r in csv.DictReader(open(p_expd, encoding="utf-8"))
        if r.get("target_language_code") == "hi"
    ]
    cl_expd, fl_expd = gate_and_normalize(raw_expd, existing_msgs, schema, "v2_dev_new_expand_hi", "hi", "adaption_expand", ds_expd.dataset_id)
    print(f"[v2_dev_new_expand_hi] ds={ds_expd.dataset_id} | raw={len(raw_expd)} | clean={len(cl_expd)} ({len(cl_expd)/max(1,len(raw_expd))*100:.1f}%) | fails={dict(fl_expd)}")

    with open(out_dir / "dev_new_adaption_clean.jsonl", "w", encoding="utf-8") as f:
        for r in (cl_dev + cl_expd):
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("Scale-up + dev_new Adaption generation complete!")


if __name__ == "__main__":
    main()
