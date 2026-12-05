#!/usr/bin/env python3
"""Evaluate untuned Qwen/Qwen3.5-2B (or any HF/MLX model) locally on Apple Silicon via mlx-lm.

Uses greedy decoding (temp=0.0), fixed seed=42, and a careful 4-shot schema prompt.

Usage:
    python scripts/eval_base_local.py --test data/test.jsonl -o results/base_qwen35_2b.jsonl
    python scripts/eval_base_local.py --model Qwen/Qwen3.5-2B --limit 20  # smoke test
"""

import argparse
import json
import re
import time
from pathlib import Path

from mlx_lm import generate, load
from mlx_lm.sample_utils import make_sampler

SYSTEM_PROMPT = """You are a strict Indian bank SMS and UPI notification parser.
Given a single SMS/notification, output ONLY one valid JSON object matching this schema:
{
  "result": "parsed" | "not_transaction" | "uncertain",
  "reason": string | null,
  "txn_type": "debit" | "credit" | "refund" | "failed" | "mandate" | "balance_alert" | null,
  "amount": number | null,
  "currency": "INR" | null,
  "channel": "UPI" | "CARD" | "IMPS" | "NEFT" | "ATM" | "NETBANKING" | "OTHER" | null,
  "account_last4": "4 digits" | null,
  "counterparty": string | null,
  "date": "YYYY-MM-DD" | null,
  "reference_id": string | null,
  "balance_after": number | null
}

Rules:
- "not_transaction": OTP, promo, loan offer, bill/EMI reminder, scam, or service alert. Set all transaction fields to null and provide "reason".
- "uncertain": Looks like a transaction but amount or txn_type cannot be determined with confidence (truncated, competing amounts, pending/hold, unclear direction). Provide "reason".
- "parsed": Valid transaction or balance_alert. Set "reason" to null.
- Never invent values. Missing fields must be null. String fields (account_last4, counterparty, reference_id) must appear verbatim in the message.
- Output ONLY the JSON object, no markdown fences or explanation."""

FEW_SHOT = [
    (
        "Rs.500.00 debited from A/c XX1234 on 15/12/26 to merchant@upi via UPI. Avl Bal Rs.9,500.00. Ref 412345678901.",
        '{"result":"parsed","reason":null,"txn_type":"debit","amount":500.0,"currency":"INR","channel":"UPI","account_last4":"1234","counterparty":"merchant@upi","date":"2026-12-15","reference_id":"412345678901","balance_after":9500.0}',
    ),
    (
        "629104 is your OTP for Rs.4,500.00 transaction on FakeBank Card XX1234. Never share OTP.",
        '{"result":"not_transaction","reason":"OTP verification message.","txn_type":null,"amount":null,"currency":null,"channel":null,"account_last4":null,"counterparty":null,"date":null,"reference_id":null,"balance_after":null}',
    ),
    (
        "आपके खाते XX3412 से ₹620.00 UPI द्वारा medical@oksbi को भेजे गए। शेष ₹11,380.00। संदर्भ 637788990011।",
        '{"result":"parsed","reason":null,"txn_type":"debit","amount":620.0,"currency":"INR","channel":"UPI","account_last4":"3412","counterparty":"medical@oksbi","date":null,"reference_id":"637788990011","balance_after":11380.0}',
    ),
    (
        "Rs.1,850 or Rs.2,150 adjusted on A/c XX4411 — check statement.",
        '{"result":"uncertain","reason":"Two competing amounts and unclear direction.","txn_type":null,"amount":null,"currency":null,"channel":null,"account_last4":null,"counterparty":null,"date":null,"reference_id":null,"balance_after":null}',
    ),
]


def build_prompt(tokenizer, message: str) -> str:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for ex_in, ex_out in FEW_SHOT:
        messages.append({"role": "user", "content": ex_in})
        messages.append({"role": "assistant", "content": ex_out})
    messages.append({"role": "user", "content": message})

    kwargs = {"tokenize": False, "add_generation_prompt": True}
    # Disable thinking mode on Qwen3/3.5 if supported so it outputs JSON directly
    try:
        return tokenizer.apply_chat_template(messages, enable_thinking=False, **kwargs)
    except TypeError:
        return tokenizer.apply_chat_template(messages, **kwargs)


def extract_json(text: str) -> dict:
    # Strip <think>...</think> if present
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return {"_raw": text, "result": "__invalid__"}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {"_raw": text, "result": "__invalid__"}


def main():
    parser = argparse.ArgumentParser(description="Run untuned local baseline via mlx-lm.")
    parser.add_argument("--model", default="Qwen/Qwen3.5-2B", help="HF or MLX model ID.")
    parser.add_argument("--test", type=Path, default=Path("data/test.jsonl"))
    parser.add_argument("-o", "--output", type=Path, default=Path("results/base_qwen35_2b.jsonl"))
    parser.add_argument("--limit", type=int, default=0, help="Optional row limit for smoke test.")
    parser.add_argument("--max-tokens", type=int, default=256)
    args = parser.parse_args()

    print(f"Loading {args.model}...")
    model, tokenizer = load(args.model)
    sampler = make_sampler(temp=0.0)

    rows = [json.loads(l) for l in open(args.test) if l.strip()]
    if args.limit > 0:
        rows = rows[:args.limit]

    args.output.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    preds = []

    with open(args.output, "w") as out_f:
        for i, r in enumerate(rows, 1):
            prompt = build_prompt(tokenizer, r["message"])
            raw_out = generate(model, tokenizer, prompt=prompt, max_tokens=args.max_tokens, sampler=sampler, verbose=False)
            pred = extract_json(raw_out)
            rec = {"message": r["message"], "output": r["output"], "prediction": pred}
            out_f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            out_f.flush()
            preds.append(pred)
            if i % 25 == 0 or i == len(rows):
                elapsed = time.time() - t0
                print(f"  [{i}/{len(rows)}] {elapsed:.1f}s ({i/elapsed:.2f} rows/s)")

    print(f"Wrote {len(preds)} predictions to {args.output}")


if __name__ == "__main__":
    main()
