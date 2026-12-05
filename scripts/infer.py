#!/usr/bin/env python3
"""Run UPIParse inference on a JSONL file using HuggingFace transformers (or mlx-lm).

Usage:
    python scripts/infer.py --model models/upiparse-merged --test data/test.jsonl -o results/model_preds.jsonl
    python scripts/infer.py --model your-username/upiparse-2b --test data/test.jsonl -o results/model_preds.jsonl
"""

import argparse
import json
import re
import time
from pathlib import Path

INSTRUCTION_LINE = "Parse bank/UPI SMS to JSON:\n"


def extract_json(text: str) -> dict:
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return {"_raw": text, "result": "__invalid__"}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {"_raw": text, "result": "__invalid__"}


def build_prompt(tokenizer, message: str) -> str:
    messages = [{"role": "user", "content": INSTRUCTION_LINE + message}]
    kwargs = {"tokenize": False, "add_generation_prompt": True}
    try:
        return tokenizer.apply_chat_template(messages, enable_thinking=False, **kwargs)
    except TypeError:
        return tokenizer.apply_chat_template(messages, **kwargs)


def run_transformers(model_id: str, rows: list[dict], max_tokens: int, out_path: Path):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForCausalLM.from_pretrained(
        model_id, torch_dtype=torch.bfloat16, device_map="auto"
    )
    model.eval()

    t0 = time.time()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w") as out_f:
        for i, r in enumerate(rows, 1):
            prompt = build_prompt(tokenizer, r["message"])
            inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
            with torch.no_grad():
                out_ids = model.generate(**inputs, max_new_tokens=max_tokens, do_sample=False)
            raw_out = tokenizer.decode(
                out_ids[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True
            )
            pred = extract_json(raw_out)
            out_f.write(
                json.dumps({"message": r["message"], "output": r["output"], "prediction": pred}, ensure_ascii=False)
                + "\n"
            )
            if i % 25 == 0 or i == len(rows):
                elapsed = time.time() - t0
                print(f"  [{i}/{len(rows)}] {elapsed:.1f}s ({i/elapsed:.2f} rows/s)")


def main():
    parser = argparse.ArgumentParser(description="UPIParse inference via transformers.")
    parser.add_argument("--model", required=True, help="HF repo ID or local merged checkpoint path.")
    parser.add_argument("--test", type=Path, default=Path("data/test.jsonl"))
    parser.add_argument("-o", "--output", type=Path, default=Path("results/model_preds.jsonl"))
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--max-tokens", type=int, default=256)
    args = parser.parse_args()

    rows = [json.loads(l) for l in open(args.test) if l.strip()]
    if args.limit > 0:
        rows = rows[:args.limit]

    run_transformers(args.model, rows, args.max_tokens, args.output)
    print(f"Wrote {len(rows)} predictions to {args.output}")


if __name__ == "__main__":
    main()
