#!/usr/bin/env python3
"""Items 2, 3, and 4: Repair audit, sanity flags + strong regex agreement, and leakage/overlap audit."""

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from regex_baseline import parse_message
from result_sanity_flags import ACCT_OR_VPA_RE, AMT_RE, HOLD_PENDING_INCOMPLETE_RE, VERB_RE
from run_v2_repilot import extract_json_obj
from v2_task1_task2_audit import jaccard, ngrams

CH_MAP = {
    "wallet": "OTHER", "nach": "OTHER", "rtgs": "OTHER", "ecs": "OTHER", "cheque": "OTHER",
    "card": "CARD", "upi": "UPI", "imps": "IMPS", "neft": "NEFT", "atm": "ATM", "netbanking": "NETBANKING",
}


def audit_repairs():
    print("=== ITEM 2: DETERMINISTIC SCHEMA REPAIR AUDIT ===")
    batches = [
        ("train_v2_final", "v2_train_hinglish_100", "data/v2_scaleup/v2_train_hinglish_100.csv", "invent"),
        ("train_v2_final", "v2_train_seen_banks_350", "data/v2_scaleup/v2_train_seen_banks_350.csv", "invent"),
        ("train_v2_final", "v2_repilot_hi_30", "data/v2_repilot/v2_repilot_hi_30.csv", "invent"),
        ("train_v2_final", "v2_repilot_hinglish_30", "data/v2_repilot/v2_repilot_hinglish_30.csv", "invent"),
        ("train_v2_final", "v2_repilot_seen_banks_30", "data/v2_repilot/v2_repilot_seen_banks_30.csv", "invent"),
        ("train_v2_final", "v2_train_expand_hi_350", "data/v2_scaleup/v2_train_expand_hi_350.csv", "expand"),
        ("dev_new", "v2_dev_new_invent_450", "data/v2_scaleup/v2_dev_new_invent_450.csv", "invent"),
        ("dev_new", "v2_dev_new_expand_hi_100", "data/v2_scaleup/v2_dev_new_expand_hi_100.csv", "expand"),
        ("test_v2", "v2_test_heldout_420", "data/v2_test_gen/v2_test_heldout_420.csv", "invent"),
        ("test_v2", "v2_test_expand_hi_70", "data/v2_test_gen/v2_test_expand_hi_70.csv", "expand"),
    ]
    for split, name, path, kind in batches:
        rows = list(csv.DictReader(open(path, encoding="utf-8")))
        if kind == "expand":
            rows = [r for r in rows if r.get("target_language_code") == "hi"]
        c = Counter()
        changed_res_tt = 0
        for r in rows:
            txt = r["original_completion"] if kind == "expand" else r.get("enhanced_completion", "")
            o = json.loads(txt) if kind == "expand" else extract_json_obj(txt)
            if not o:
                continue
            repaired = False
            res = str(o.get("result", ""))
            if res.startswith("parsed("):
                c["parsed(failed)_split"] += 1
                changed_res_tt += 1
                repaired = True
                res = "parsed"
            if res == "parsed" and o.get("reason") is not None:
                c["reason_on_parsed"] += 1
                repaired = True
            if res in ("not_transaction", "uncertain"):
                if o.get("txn_type") == "not_transaction":
                    c["other_txn_type_on_non_parsed"] += 1
                    changed_res_tt += 1
                    repaired = True
                if not o.get("reason"):
                    c["other_missing_reason"] += 1
                    repaired = True
            ch = o.get("channel")
            if isinstance(ch, str) and ch.strip().lower() in CH_MAP and ch != CH_MAP[ch.strip().lower()]:
                c["channel_alias"] += 1
                repaired = True
            if repaired:
                c["rows_repaired"] += 1
        print(f"  [{split:14s} | {name:25s}] total={len(rows):3d} | repaired={c['rows_repaired']:3d} | parsed(failed)={c['parsed(failed)_split']:2d} | channel_alias={c['channel_alias']:2d} | reason_on_parsed={c['reason_on_parsed']:3d} | other={c['other_txn_type_on_non_parsed']+c['other_missing_reason']:2d} | changed_result_or_txn_type={changed_res_tt}")


def audit_sanity_and_regex():
    print("\n=== ITEM 3a: SANITY FLAGS ON dev_new & test_v2 ===")
    for fn in ("data/dev_new.jsonl", "data/test_v2.jsonl"):
        rows = [json.loads(l) for l in open(fn, encoding="utf-8") if l.strip()]
        counts = Counter()
        exs = defaultdict(list)
        for i, r in enumerate(rows):
            msg, g = r["message"], r["output"]
            gr, gt = g.get("result"), g.get("txn_type")
            has_amt, has_verb, has_acct = bool(AMT_RE.search(msg)), bool(VERB_RE.search(msg)), bool(ACCT_OR_VPA_RE.search(msg))
            flag = None
            if gr == "not_transaction" and has_amt and has_verb and has_acct:
                flag = "not_txn_with_amt_verb_acct"
            elif gr == "parsed" and not has_amt and gt != "balance_alert":
                flag = "parsed_no_currency_amount"
            elif gr == "uncertain" and has_amt and has_verb and has_acct and not HOLD_PENDING_INCOMPLETE_RE.search(msg):
                flag = "uncertain_all_fields_no_hold"
            if flag:
                counts[flag] += 1
                if len(exs[flag]) < 10:
                    exs[flag].append((i, gr, gt, msg))
        print(f"  {fn} (n={len(rows)}): {dict(counts)}")
        for fl, items in exs.items():
            print(f"    [{fl}]:")
            for idx, gr, gt, m in items:
                print(f"      row {idx} ({gr}/{gt}): {m}")

    print("\n=== ITEM 3b: STRONG REGEX vs GOLD (Adaption-generated rows only) ===")
    disagreements = []
    for fn in ("data/dev_new.jsonl", "data/test_v2.jsonl"):
        rows = [json.loads(l) for l in open(fn, encoding="utf-8") if l.strip() and json.loads(l)["source"].startswith("adaption")]
        agree = Counter()
        for idx, r in enumerate(rows):
            g = r["output"]
            p = parse_message(r["message"], mode="strong")
            for f in ("result", "amount", "txn_type", "channel"):
                gv, pv = g.get(f), p.get(f)
                eq = (gv is None and pv is None) or (gv is not None and pv is not None and abs(float(gv) - float(pv)) < 0.01) if f == "amount" else (gv == pv)
                agree[f] += int(eq)
                if not eq and len(disagreements) < 30:
                    disagreements.append((fn, idx, f, gv, pv, r["message"]))
        n = len(rows)
        print(f"  {fn} (adaption n={n}): " + ", ".join(f"{f}={agree[f]}/{n} ({agree[f]/n*100:.1f}%)" for f in ("result", "amount", "txn_type", "channel")))
    print(f"  Showing {len(disagreements)} disagreements:")
    for i, (fn, idx, f, gv, pv, m) in enumerate(disagreements, 1):
        print(f"    {i:2d}. [{fn} #{idx}] {f}: gold={gv!r} vs regex={pv!r} | {m[:120]}")


def audit_overlaps():
    print("\n=== ITEM 4: LEAKAGE & OVERLAP AUDIT ===")
    sets = {}
    sets["train_v2_final"] = [r["prompt"].replace("Parse bank/UPI SMS to JSON:\n", "", 1).strip() for r in csv.DictReader(open("data/train_v2_final.csv", encoding="utf-8"))]
    for name, p in [("dev_new", "data/dev_new.jsonl"), ("test_v2", "data/test_v2.jsonl"), ("dev_v2", "data/dev_v2.jsonl"), ("dev2_v2", "data/dev2_v2.jsonl"), ("test.jsonl", "data/test.jsonl")]:
        sets[name] = [json.loads(l)["message"].strip() for l in open(p, encoding="utf-8") if l.strip()]

    norm_sets = {k: {m.lower() for m in v} for k, v in sets.items()}
    ng_sets = {k: [ngrams(m, 5) for m in v] for k, v in sets.items()}
    names = list(sets.keys())
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            exact = len(norm_sets[a] & norm_sets[b])
            max_j = 0.0
            # Fast check via inverted index on 5-grams
            idx_b = defaultdict(list)
            for bi, g in enumerate(ng_sets[b]):
                for tg in g:
                    idx_b[tg].append(bi)
            for ga in ng_sets[a]:
                cands = set()
                for tg in ga:
                    cands.update(idx_b.get(tg, ()))
                for ci in cands:
                    max_j = max(max_j, jaccard(ga, ng_sets[b][ci]))
            print(f"  {a:14s} vs {b:11s}: exact_dups={exact:3d} | max_5gram_jaccard={max_j:.3f}")

    # Expand source disjointness check
    dev_test_msgs = norm_sets["dev_new"] | norm_sets["test_v2"] | norm_sets["dev_v2"] | norm_sets["dev2_v2"] | norm_sets["test.jsonl"]
    train_expand_src = [r["prompt"].strip().lower() for r in csv.DictReader(open("data/v2_scaleup/train_expand_src_350.csv", encoding="utf-8"))]
    overlap_src = sum(1 for m in train_expand_src if m in dev_test_msgs)
    print(f"  train_expand_src_350 overlap with any dev/test set: {overlap_src}/350")

    # Check dev_new and test_v2 Expand(hi) translation_join_id vs train Expand
    tr_ids = {r["translation_join_id"] for r in csv.DictReader(open("data/v2_scaleup/v2_train_expand_hi_350.csv", encoding="utf-8")) if r.get("translation_join_id")}
    dn_ids = {r["translation_join_id"] for r in csv.DictReader(open("data/v2_scaleup/v2_dev_new_expand_hi_100.csv", encoding="utf-8")) if r.get("translation_join_id")}
    tv2_ids = {r["translation_join_id"] for r in csv.DictReader(open("data/v2_test_gen/v2_test_expand_hi_70.csv", encoding="utf-8")) if r.get("translation_join_id")}
    print(f"  translation_join_id overlaps: train∩dev_new={len(tr_ids & dn_ids)}, train∩test_v2={len(tr_ids & tv2_ids)}, dev_new∩test_v2={len(dn_ids & tv2_ids)}")


if __name__ == "__main__":
    audit_repairs()
    audit_sanity_and_regex()
    audit_overlaps()
