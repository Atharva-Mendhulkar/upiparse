#!/usr/bin/env python3
"""Evaluate an Adaption-exported PEFT LoRA adapter on Qwen/Qwen3.5-2B via mlx-lm.

Merges the PEFT LoRA weights (W += (alpha / r) * (B @ A)) in-memory into the
loaded mlx-lm model so no torch/peft installation is needed.

Usage:
    python scripts/eval_adapter_local.py --adapter models/pilot_1 --test data/test.jsonl -o results/pilot_1_preds.jsonl
    python scripts/eval_adapter_local.py --adapter models/pilot_1 --limit 5
"""

import argparse
import json
import re
import time
from pathlib import Path

import mlx.core as mx
from mlx.utils import tree_flatten, tree_unflatten
from mlx_lm import generate, load
from mlx_lm.sample_utils import make_sampler
from safetensors import safe_open


def merge_peft_lora(model, adapter_dir: Path):
    """Merge HF PEFT LoRA weights into an mlx-lm model in-memory."""
    cfg = json.loads((adapter_dir / "adapter_config.json").read_text())
    scale = float(cfg["lora_alpha"]) / float(cfg["r"])

    # Load all lora_A / lora_B pairs
    lora_pairs: dict[str, dict[str, mx.array]] = {}
    with safe_open(str(adapter_dir / "adapter_model.safetensors"), framework="numpy") as f:
        for k in f.keys():
            # Strip PEFT prefix: "base_model.model." -> "model." or "language_model."
            clean_k = k.removeprefix("base_model.model.")
            if clean_k.endswith(".lora_A.weight"):
                mod_key = clean_k.removesuffix(".lora_A.weight") + ".weight"
                lora_pairs.setdefault(mod_key, {})["A"] = mx.array(f.get_tensor(k))
            elif clean_k.endswith(".lora_B.weight"):
                mod_key = clean_k.removesuffix(".lora_B.weight") + ".weight"
                lora_pairs.setdefault(mod_key, {})["B"] = mx.array(f.get_tensor(k))

    flat_params = dict(tree_flatten(model.parameters()))
    merged_count = 0
    for mod_key, ab in lora_pairs.items():
        # Try exact key or with/without leading "model."
        target_key = None
        for candidate in (
            mod_key,
            mod_key.removeprefix("model."),
            f"model.{mod_key}",
            mod_key.replace("model.language_model.", "language_model.model."),
        ):
            if candidate in flat_params:
                target_key = candidate
                break
        if target_key is None:
            raise KeyError(f"Could not find base parameter for LoRA module {mod_key}")
        delta = (ab["B"] @ ab["A"]) * scale
        flat_params[target_key] = flat_params[target_key] + delta.astype(flat_params[target_key].dtype)
        merged_count += 1

    model.update(tree_unflatten(list(flat_params.items())))
    mx.eval(model.parameters())
    print(f"Merged {merged_count} LoRA layers (scale={scale})")


from constrained_decode import SchemaEnumLogitsProcessor
from eval_base_local import SYSTEM_PROMPT


def build_prompt(tokenizer, message: str, use_system: bool = False, instruction: str = "") -> str:
    messages = []
    if use_system:
        messages.append({"role": "system", "content": SYSTEM_PROMPT})
    messages.append({"role": "user", "content": f"{instruction}{message}"})
    kwargs = {"tokenize": False, "add_generation_prompt": True}
    try:
        return tokenizer.apply_chat_template(messages, enable_thinking=False, **kwargs)
    except TypeError:
        return tokenizer.apply_chat_template(messages, **kwargs)


def extract_json(text: str) -> dict:
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return {"_raw": text, "result": "__invalid__"}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {"_raw": text, "result": "__invalid__"}


def main():
    parser = argparse.ArgumentParser(description="Evaluate Adaption PEFT LoRA adapter via mlx-lm.")
    parser.add_argument("--base-model", default="Qwen/Qwen3.5-2B")
    parser.add_argument("--adapter", type=Path, required=True)
    parser.add_argument("--test", type=Path, default=Path("data/test.jsonl"))
    parser.add_argument("-o", "--output", type=Path, default=Path("results/adapter_preds.jsonl"))
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--max-tokens", type=int, default=256)
    parser.add_argument("--use-system", action="store_true", help="Prepend SYSTEM_PROMPT.")
    parser.add_argument("--instruction", default="Parse bank/UPI SMS to JSON:\n", help="Fixed instruction prefix.")
    parser.add_argument("--constrained", action="store_true", help="Enable token-level schema-constrained decoding.")
    parser.add_argument("--resume", action="store_true", help="Append remaining rows to existing output file.")
    args = parser.parse_args()

    print(f"Loading {args.base_model} + {args.adapter}...")
    model, tokenizer = load(args.base_model)
    ct_path = args.adapter / "chat_template.jinja"
    if ct_path.exists():
        tokenizer.chat_template = ct_path.read_text()
    merge_peft_lora(model, args.adapter)
    sampler = make_sampler(temp=0.0)
    proc = SchemaEnumLogitsProcessor(tokenizer) if args.constrained else None

    rows = [json.loads(l) for l in open(args.test) if l.strip()]
    if args.limit > 0:
        rows = rows[:args.limit]

    args.output.parent.mkdir(parents=True, exist_ok=True)
    done = 0
    if args.resume and args.output.exists():
        done = sum(1 for l in open(args.output) if l.strip())
        print(f"Resuming from row {done}/{len(rows)}")
    t0 = time.time()
    mode = "a" if (args.resume and done > 0) else "w"
    with open(args.output, mode) as out_f:
        for i, r in enumerate(rows[done:], done + 1):
            prompt = build_prompt(tokenizer, r["message"], use_system=args.use_system, instruction=args.instruction)
            if proc is not None:
                proc.set_prompt_len(len(tokenizer.encode(prompt)))
                raw_out = generate(model, tokenizer, prompt=prompt, max_tokens=args.max_tokens, sampler=sampler, logits_processors=[proc], verbose=False)
            else:
                raw_out = generate(model, tokenizer, prompt=prompt, max_tokens=args.max_tokens, sampler=sampler, verbose=False)
            pred = extract_json(raw_out)
            out_f.write(json.dumps({"message": r["message"], "output": r["output"], "prediction": pred}, ensure_ascii=False) + "\n")
            out_f.flush()
            if i % 25 == 0 or i == len(rows):
                elapsed = time.time() - t0
                print(f"  [{i}/{len(rows)}] {elapsed:.1f}s ({i/elapsed:.2f} rows/s)")

    print(f"Wrote {len(rows)} predictions to {args.output}")


if __name__ == "__main__":
    main()
