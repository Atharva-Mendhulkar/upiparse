#!/usr/bin/env python3
"""Prepare train_v2_final_s101.csv & s202.csv and train v2b on Adaption."""

import csv
import os
import random
import subprocess
from pathlib import Path
from adaption import Adaption

rows = list(csv.DictReader(open("data/train_v2_final.csv", encoding="utf-8")))
for seed in (101, 202):
    sub = list(rows)
    random.Random(seed).shuffle(sub)
    p = f"data/train_v2_final_s{seed}.csv"
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["prompt", "completion"])
        w.writeheader()
        w.writerows(sub)
    print(f"Prepared {p}: {len(sub)} rows", flush=True)

for line in open(".env"):
    if "=" in line and not line.startswith("#"):
        k, v = line.strip().split("=", 1)
        os.environ.setdefault(k, v)
c = Adaption(api_key=os.environ["ADAPTION_API_KEY"])
hp = {
    "training_type": "lora", "n_epochs": 6.0, "learning_rate": 2e-4, "batch_size": 8,
    "lora_r": 16.0, "lora_alpha": 32.0, "lora_trainable_modules": "all-linear",
    "lr_scheduler_type": "cosine", "min_lr_ratio": 0.1, "warmup_ratio": 0.05, "train_on_inputs": False,
}
up = c.datasets.upload_file("data/train_v2_final.csv", name="upiparse-train-v2-final", processing_mode="raw", column_mapping={"prompt": "prompt", "completion": "completion"})
ds = c.datasets.wait_for_completion(dataset_id=up.dataset_id)
run = c.autoscientist.create(dataset_id=ds.dataset_id, model="Qwen/Qwen3.5-2B", max_iterations=1, training_method="instruction", data_format="chat", hyperparams=hp)
print(f"Launched v2b: {run.id} (dataset={ds.dataset_id})", flush=True)
res = c.autoscientist.wait_for_completion(experiment_id=run.id, initial_interval=20.0, max_interval=60.0)
print("v2b done:", res.status, "win=", res.best_win_rate, flush=True)
if res.status != "succeeded":
    raise SystemExit(f"v2b failed: {res.error}")
out_dir = Path("models/v2b")
out_dir.mkdir(parents=True, exist_ok=True)
(out_dir / "download.bin").write_bytes(c.autoscientist.download(run.id).read())
subprocess.run(["tar", "--zstd", "-xf", str(out_dir / "download.bin"), "-C", str(out_dir)], check=True)
print("Extracted v2b to", out_dir, flush=True)
