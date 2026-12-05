#!/usr/bin/env python3
"""Pre-label locally anonymised SMS lines (data/real_anon.txt) per LABELING_GUIDE.md.

Never prints or logs message text. Flags uncertain/ambiguous rows for human review.
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from mlx_lm import generate, load
from mlx_lm.sample_utils import make_sampler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from constrained_decode import SchemaEnumLogitsProcessor
from eval_adapter_local import build_prompt, extract_json, merge_peft_lora


def main():
    p = argparse.ArgumentParser(description="Pre-label anonymised real SMS lines.")
    p.add_argument("--input", type=Path, default=Path("data/real_anon.txt"))
    p.add_argument("--out", type=Path, default=Path("data/real_anon_prelabeled.jsonl"))
    p.add_argument("--adapter", type=Path, default=Path("models/clean_v4_fixed_runA"))
    p.add_argument("--instruction", default="Parse bank/UPI SMS to JSON:\n")
    args = p.parse_args()

    if not args.input.exists():
        raise SystemExit(f"Input file not found: {args.input}")

    lines = [l.strip() for l in open(args.input, encoding="utf-8") if l.strip()]
    model, tok = load("Qwen/Qwen3.5-2B")
    ct = args.adapter / "chat_template.jinja"
    if ct.exists():
        tok.chat_template = ct.read_text()
    merge_peft_lora(model, args.adapter)

    sampler = make_sampler(temp=0.0)
    proc = SchemaEnumLogitsProcessor(tok)
    counts = Counter()
    flagged = 0

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        for idx, msg in enumerate(lines, 1):
            prompt = build_prompt(tok, msg, use_system=False, instruction=args.instruction)
            proc.set_prompt_len(len(tok.encode(prompt)))
            raw_out = generate(model, tok, prompt=prompt, max_tokens=256, sampler=sampler, logits_processors=[proc], verbose=False)
            pred = extract_json(raw_out)
            res = pred.get("result", "__invalid__")
            counts[res] += 1
            reasons = []
            if res in ("uncertain", "__invalid__"):
                reasons.append(f"result={res}")
            if pred.get("channel") == "OTHER":
                reasons.append("channel=OTHER (verify null vs OTHER)")
            if pred.get("txn_type") == "mandate":
                reasons.append("txn_type=mandate (verify mandate vs debit)")
            if reasons:
                flagged += 1
            row = {
                "id": f"real_anon_{idx:03d}",
                "message": msg,
                "output": pred,
                "needs_review": bool(reasons),
                "review_notes": reasons,
            }
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"Pre-labeled {len(lines)} anonymised messages -> {args.out}")
    print(f"Class counts: {dict(counts)}")
    print(f"Flagged for review: {flagged}/{len(lines)}")


if __name__ == "__main__":
    main()
