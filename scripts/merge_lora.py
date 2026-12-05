#!/usr/bin/env python3
"""Merge a PEFT LoRA adapter into cached HuggingFace Qwen3.5-2B weights (no torch needed).

Reads base safetensors directly from the local HuggingFace cache, merges
W += (lora_alpha / r) * (B @ A) in float32 using MLX, casts back to base dtype,
and saves a standalone HF checkpoint directory ready for upload and transformers reload.

Usage:
    python scripts/merge_lora.py --adapter models/clean_v2 -o models/upiparse-merged
"""

import argparse
import json
import shutil
from pathlib import Path

import mlx.core as mx


def find_base_snapshot(base_model: str) -> Path:
    slug = base_model.replace("/", "--")
    snaps = sorted((Path.home() / ".cache/huggingface/hub" / f"models--{slug}" / "snapshots").glob("*"))
    if not snaps:
        raise FileNotFoundError(f"Base model {base_model} not found in HF cache. Download it first.")
    return snaps[-1]


def main():
    parser = argparse.ArgumentParser(description="Merge PEFT LoRA adapter into HF safetensors checkpoint.")
    parser.add_argument("--base-model", default="Qwen/Qwen3.5-2B")
    parser.add_argument("--adapter", type=Path, required=True)
    parser.add_argument("-o", "--output", type=Path, required=True)
    args = parser.parse_args()

    snap = find_base_snapshot(args.base_model)
    cfg = json.loads((args.adapter / "adapter_config.json").read_text())
    scale = float(cfg["lora_alpha"]) / float(cfg["r"])

    st_files = sorted(snap.glob("*.safetensors"))
    if not st_files:
        raise FileNotFoundError(f"No .safetensors files found in {snap}")

    print(f"Loading base weights from {snap} ({len(st_files)} shard(s))...")
    weights: dict[str, mx.array] = {}
    for sf in st_files:
        weights.update(mx.load(str(sf)))

    print(f"Loading LoRA adapter from {args.adapter} (scale={scale})...")
    lora_tensors = mx.load(str(args.adapter / "adapter_model.safetensors"))
    lora_pairs: dict[str, dict[str, mx.array]] = {}
    for k, v in lora_tensors.items():
        clean_k = k.removeprefix("base_model.model.")
        if clean_k.endswith(".lora_A.weight"):
            mod_key = clean_k.removesuffix(".lora_A.weight") + ".weight"
            lora_pairs.setdefault(mod_key, {})["A"] = v
        elif clean_k.endswith(".lora_B.weight"):
            mod_key = clean_k.removesuffix(".lora_B.weight") + ".weight"
            lora_pairs.setdefault(mod_key, {})["B"] = v

    merged = 0
    for mod_key, ab in lora_pairs.items():
        if mod_key not in weights:
            raise KeyError(f"Base weight key not found in HF safetensors: {mod_key}")
        w = weights[mod_key]
        delta = (ab["B"].astype(mx.float32) @ ab["A"].astype(mx.float32)) * scale
        weights[mod_key] = (w.astype(mx.float32) + delta).astype(w.dtype)
        merged += 1

    mx.eval(*weights.values())
    print(f"Merged {merged} LoRA layers.")

    args.output.mkdir(parents=True, exist_ok=True)
    mx.save_safetensors(str(args.output / "model.safetensors"), weights)

    # Copy base config/tokenizer files, letting adapter tokenizer/chat_template override if present
    for f in snap.iterdir():
        if f.is_file() and f.suffix != ".safetensors" and f.name != "model.safetensors.index.json":
            shutil.copy2(f, args.output / f.name)
    for name in ("chat_template.jinja", "tokenizer_config.json", "special_tokens_map.json", "tokenizer.json"):
        src = args.adapter / name
        if src.exists():
            shutil.copy2(src, args.output / name)

    print(f"Saved merged HF checkpoint to {args.output}")


if __name__ == "__main__":
    main()
