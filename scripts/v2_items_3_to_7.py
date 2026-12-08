#!/usr/bin/env python3
"""Execute Items 3, 4, 5, 6, 7 locally (0 credits, no test_v2 model scoring)."""

import csv
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from regex_baseline import parse_message
from result_sanity_flags import ACCT_OR_VPA_RE, AMT_RE
from run_v2_repilot import extract_json_obj
from v2_task1_task2_audit import jaccard, ngrams

CH_MAP = {
    "wallet": "OTHER", "nach": "OTHER", "rtgs": "OTHER", "ecs": "OTHER",
    "cheque": "OTHER", "card": "CARD", "upi": "UPI", "imps": "IMPS",
    "neft": "NEFT", "atm": "ATM", "netbanking": "NETBANKING",
}


def item3_repair_transparency():
    # Breakdown of "other" repairs in v2_test_heldout_420 (86) and v2_train_seen_banks_350 (32)
    # and counts per rule for repairs that changed result or txn_type across all Invent batches.
    batches = [
        ("train_v2_final", "v2_train_hinglish_100", "data/v2_scaleup/v2_train_hinglish_100.csv"),
        ("train_v2_final", "v2_train_seen_banks_350", "data/v2_scaleup/v2_train_seen_banks_350.csv"),
        ("train_v2_final", "v2_repilot_hi_30", "data/v2_repilot/v2_repilot_hi_30.csv"),
        ("train_v2_final", "v2_repilot_hinglish_30", "data/v2_repilot/v2_repilot_hinglish_30.csv"),
        ("train_v2_final", "v2_repilot_seen_banks_30", "data/v2_repilot/v2_repilot_seen_banks_30.csv"),
        ("dev_new", "v2_dev_new_invent_450", "data/v2_scaleup/v2_dev_new_invent_450.csv"),
        ("dev_new", "v2_dev_new_abst_100", "data/v2_abstention/v2_dev_new_abst_100.csv"),
        ("test_v2", "v2_test_heldout_420", "data/v2_test_gen/v2_test_heldout_420.csv"),
        ("test_v2", "v2_test_v2_abst_120", "data/v2_abstention/v2_test_v2_abst_120.csv"),
    ]

    md = [
        "# Deterministic Schema Repair Rules (`fix_obj`)\n",
        "Applied deterministically to raw Adaption `Invent` JSON outputs before schema validation and `normalize_labels.py`.\n",
        "## Exact Repair Rules (Input Pattern → Output)\n",
        "1. **`parsed(failed)` split (`parsed(<tt>)` → `result`, `txn_type`):**\n"
        "   - *Input:* `str(obj.get('result', '')).startswith('parsed(')` (e.g. `'parsed(failed)'`).\n"
        "   - *Output:* `obj['result'] = 'parsed'`, `obj['txn_type'] = <tt>` (e.g. `'failed'`). **Changes `result` & `txn_type`.**",
        "2. **`reason` on `parsed` (`reason != null` → `null`):**\n"
        "   - *Input:* `obj['result'] == 'parsed'` and `obj.get('reason') is not None`.\n"
        "   - *Output:* `obj['reason'] = None`. *(Does not change `result` or `txn_type`.)*",
        "3. **`channel` alias (`wallet`/`NACH`/`RTGS`/`ECS`/`cheque`/`card` → enum):**\n"
        "   - *Input:* `isinstance(obj.get('channel'), str)` and `ch.strip().lower() in CH_MAP` where `ch != CH_MAP[...]`.\n"
        "   - *Output:* `obj['channel'] = CH_MAP[ch.strip().lower()]` (`wallet`/`NACH`/`RTGS`/`ECS`/`cheque` → `'OTHER'`; lowercase `'card'`/`'upi'` → uppercase). *(Does not change `result` or `txn_type`.)*",
        "4. **`other` — `txn_type` on `not_transaction`/`uncertain` (`'not_transaction'`/non-null → `null`):**\n"
        "   - *Input:* `obj['result'] in ('not_transaction', 'uncertain')` and `obj.get('txn_type') is not None` (e.g., `txn_type: 'not_transaction'`).\n"
        "   - *Output:* Sets all 9 transaction fields (`txn_type`, `amount`, `currency`, `channel`, `account_last4`, `counterparty`, `date`, `reference_id`, `balance_after`) to `None`. **Changes `txn_type` when `txn_type` was non-null.**",
        "5. **`other` — missing `reason` on `not_transaction`/`uncertain` (`reason == null` → `result`):**\n"
        "   - *Input:* `obj['result'] in ('not_transaction', 'uncertain')` and `not obj.get('reason')`.\n"
        "   - *Output:* `obj['reason'] = obj['result']`. *(Does not change `result` or `txn_type`.)*\n",
    ]

    # Breakdown of "other" in v2_test_heldout_420 and v2_train_seen_banks_350
    md.append("## Breakdown of `other` Repairs (`v2_test_heldout_420` & `v2_train_seen_banks_350`)\n")
    for label, p in [("`v2_test_heldout_420` (`test_v2`)", "data/v2_test_gen/v2_test_heldout_420.csv"), ("`v2_train_seen_banks_350` (`train_v2_final`)", "data/v2_scaleup/v2_train_seen_banks_350.csv")]:
        sub_counts = Counter()
        sub_exs = defaultdict(list)
        for idx, r in enumerate(csv.DictReader(open(p, encoding="utf-8"))):
            o = extract_json_obj(r.get("enhanced_completion") or "")
            if not o:
                continue
            res = str(o.get("result", ""))
            if res in ("not_transaction", "uncertain"):
                if o.get("txn_type") is not None:
                    k = f"non_null_txn_type_on_{res} (txn_type={o.get('txn_type')!r}->None)"
                    sub_counts[k] += 1
                    if len(sub_exs[k]) < 5:
                        sub_exs[k].append((idx, r.get("enhanced_prompt", "")[:120], o))
                if not o.get("reason"):
                    k = f"missing_reason_on_{res}"
                    sub_counts[k] += 1
                    if len(sub_exs[k]) < 5:
                        sub_exs[k].append((idx, r.get("enhanced_prompt", "")[:120], o))
        md.append(f"### {label}\n")
        for k, cnt in sub_counts.most_common():
            md.append(f"- **`{k}`**: `{cnt}` rows")
            for idx, msg, o in sub_exs[k]:
                md.append(f"  - row `{idx}`: `{msg}` | raw `txn_type={o.get('txn_type')!r}, reason={o.get('reason')!r}`")
        md.append("")

    # Counts per rule for repairs that changed result or txn_type
    md.append("## Repairs That Changed `result` or `txn_type` (Counts per Rule per Batch)\n")
    md.append("| Split | Batch | `parsed(failed)` split | `non_null_txn_type` on `not_txn`/`uncertain` | Total Changed |")
    md.append("|---|---|---:|---:|---:|")
    for split, bname, p in batches:
        pf, nnt = 0, 0
        for r in csv.DictReader(open(p, encoding="utf-8")):
            o = extract_json_obj(r.get("enhanced_completion") or "")
            if not o:
                continue
            res = str(o.get("result", ""))
            if res.startswith("parsed("):
                pf += 1
            elif res in ("not_transaction", "uncertain") and o.get("txn_type") is not None:
                nnt += 1
        md.append(f"| `{split}` | `{bname}` | {pf} | {nnt} | {pf+nnt} |")

    Path("docs/REPAIR_RULES.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("Wrote docs/REPAIR_RULES.md")


def item4_regex_conditional():
    print("\n=== ITEM 4: CONDITIONAL STRONG REGEX AGREEMENT & ABSTENTION ===")
    for fn, out_csv in [("data/dev_new.jsonl", "results/v2/regex_disagreements_dev_new.csv"), ("data/test_v2.jsonl", "results/v2/regex_disagreements_test_v2.csv")]:
        rows = [json.loads(l) for l in open(fn, encoding="utf-8") if l.strip()]
        # Abstention rate by language and source
        by_lang = defaultdict(lambda: [0, 0])
        by_src = defaultdict(lambda: [0, 0])
        # Conditional agreement (only where regex gave a non-null / non-uncertain answer)
        cond = {f: [0, 0] for f in ("result", "amount", "txn_type", "channel")}
        disagrees = []

        for idx, r in enumerate(rows):
            msg, g = r["message"], r["output"]
            p = parse_message(msg, mode="strong")
            is_abst = (p.get("result") == "uncertain")
            by_lang[r.get("language", "unknown")][0] += int(is_abst)
            by_lang[r.get("language", "unknown")][1] += 1
            by_src[r.get("source", "unknown")][0] += int(is_abst)
            by_src[r.get("source", "unknown")][1] += 1

            if p.get("result") != "uncertain":
                cond["result"][1] += 1
                if p.get("result") == g.get("result"):
                    cond["result"][0] += 1
                elif len(disagrees) < 30:
                    disagrees.append({"row_idx": idx, "field": "result", "gold": g.get("result"), "regex": p.get("result"), "language": r.get("language"), "source": r.get("source"), "message": msg})

            for f in ("amount", "txn_type", "channel"):
                pv = p.get(f)
                gv = g.get(f)
                if pv is not None:
                    cond[f][1] += 1
                    eq = (gv is not None and abs(float(gv) - float(pv)) < 0.01) if f == "amount" else (gv == pv)
                    if eq:
                        cond[f][0] += 1
                    elif len(disagrees) < 30:
                        disagrees.append({"row_idx": idx, "field": f, "gold": gv, "regex": pv, "language": r.get("language"), "source": r.get("source"), "message": msg})

        print(f"  {fn} (n={len(rows)}):")
        print("    Regex abstention by language:", {k: f"{v[0]}/{v[1]} ({v[0]/v[1]*100:.1f}%)" for k, v in sorted(by_lang.items())})
        print("    Regex abstention by source:  ", {k: f"{v[0]}/{v[1]} ({v[0]/v[1]*100:.1f}%)" for k, v in sorted(by_src.items())})
        print("    Conditional agreement (non-null/non-uncertain regex):", {f: f"{v[0]}/{v[1]} ({v[0]/v[1]*100:.1f}%)" if v[1] else "0/0" for f, v in cond.items()})
        with open(out_csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["row_idx", "field", "gold", "regex", "language", "source", "message"])
            w.writeheader()
            w.writerows(disagrees)
        print(f"    Saved {len(disagrees)} disagreements to {out_csv}")


def item5_jaccard_split():
    print("\n=== ITEM 5: MAX 5-GRAM JACCARD > 0.5 VS train_v2_final ===")
    tr_msgs = [r["prompt"].replace("Parse bank/UPI SMS to JSON:\n", "", 1).strip() for r in csv.DictReader(open("data/train_v2_final.csv", encoding="utf-8"))]
    tr_5g = [ngrams(m, 5) for m in tr_msgs]
    idx_tr = defaultdict(list)
    for ti, g in enumerate(tr_5g):
        for tg in g:
            idx_tr[tg].append(ti)

    for fn in ("data/dev_new.jsonl", "data/test_v2.jsonl"):
        rows = [json.loads(l) for l in open(fn, encoding="utf-8") if l.strip()]
        gt_05, le_05 = [], []
        for r in rows:
            g = ngrams(r["message"], 5)
            cands = set()
            for tg in g:
                cands.update(idx_tr.get(tg, ()))
            mj = max((jaccard(g, tr_5g[ci]) for ci in cands), default=0.0)
            r_copy = dict(r)
            r_copy["max_5gram_jaccard_train"] = round(mj, 4)
            if mj > 0.5:
                gt_05.append(r_copy)
            else:
                le_05.append(r_copy)
        print(f"  {fn} (n={len(rows)}): >0.5 = {len(gt_05)} ({len(gt_05)/len(rows)*100:.1f}%), <=0.5 = {len(le_05)} ({len(le_05)/len(rows)*100:.1f}%)")
        if fn == "data/dev_new.jsonl":
            with open("results/v2/dev_new_jaccard_le05.jsonl", "w", encoding="utf-8") as f:
                for r in le_05:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
            with open("results/v2/dev_new_with_jaccard.jsonl", "w", encoding="utf-8") as f:
                for r in (gt_05 + le_05):
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")


def item6_and_7_handcheck_and_flags():
    # Build lookup of repaired messages from v2_test_heldout_420 & v2_test_v2_abst_120 where result/txn_type changed
    repaired_msgs = {}
    for p in ("data/v2_test_gen/v2_test_heldout_420.csv", "data/v2_abstention/v2_test_v2_abst_120.csv"):
        for r in csv.DictReader(open(p, encoding="utf-8")):
            m = (r.get("enhanced_prompt") or "").strip()
            o = extract_json_obj(r.get("enhanced_completion") or "")
            if not o:
                continue
            res = str(o.get("result", ""))
            flags = []
            if res.startswith("parsed("):
                flags.append("parsed(failed)_split")
            elif res in ("not_transaction", "uncertain") and o.get("txn_type") is not None:
                flags.append(f"non_null_txn_type_on_{res}")
            if flags:
                repaired_msgs[m.lower()] = "|".join(flags)

    rows = [json.loads(l) for l in open("data/test_v2.jsonl", encoding="utf-8") if l.strip()]
    rng = random.Random(2026)
    g_rep = [r for r in rows if r["message"].strip().lower() in repaired_msgs]
    used = {r["message"] for r in rng.sample(g_rep, min(20, len(g_rep)))}
    s_rep = [r for r in rows if r["message"] in used]

    g_abst = [r for r in rows if r["message"] not in used and r["output"].get("result") in ("not_transaction", "uncertain") and r.get("generation_id") in ("test_v2_abst_tmpl", "5aa691fd-31cd-4e41-aa5a-3e333352f1ca")]
    if len(g_abst) < 20:
        g_abst = [r for r in rows if r["message"] not in used and r["output"].get("result") in ("not_transaction", "uncertain")]
    s_abst = rng.sample(g_abst, min(20, len(g_abst)))
    used.update(r["message"] for r in s_abst)

    g_oth = [r for r in rows if r["message"] not in used]
    s_oth = rng.sample(g_oth, min(20, len(g_oth)))

    hc = []
    for stratum, grp in [("repaired_res_or_txn", s_rep), ("added_abstention", s_abst), ("random_other", s_oth)]:
        for r in grp:
            hc.append({
                "stratum": stratum,
                "family": r.get("family", ""),
                "source": r.get("source", ""),
                "language": r.get("language", ""),
                "repair_flags": repaired_msgs.get(r["message"].strip().lower(), "none"),
                "message": r["message"],
                "gold_json": json.dumps(r["output"], ensure_ascii=False),
            })
    out_hc = Path("results/v2/test_v2_handcheck_60.csv")
    with open(out_hc, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["stratum", "family", "source", "language", "repair_flags", "message", "gold_json"])
        w.writeheader()
        w.writerows(hc)
    print(f"\n=== ITEM 6: Wrote {len(hc)} stratified rows to {out_hc} ===")

    print("\n=== ITEM 7: parsed_no_currency_amount ROWS (NO EDITS) ===")
    for fn in ("data/dev_new.jsonl", "data/test_v2.jsonl"):
        rs = [json.loads(l) for l in open(fn, encoding="utf-8") if l.strip()]
        print(f"  {fn}:")
        for idx, r in enumerate(rs):
            g = r["output"]
            if g.get("result") == "parsed" and g.get("txn_type") != "balance_alert" and not AMT_RE.search(r["message"]):
                print(f"    row {idx} ({g.get('txn_type')} | {r.get('source')}): {r['message']}")


if __name__ == "__main__":
    item3_repair_transparency()
    item4_regex_conditional()
    item5_jaccard_split()
    item6_and_7_handcheck_and_flags()
