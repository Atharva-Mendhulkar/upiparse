#!/usr/bin/env python3
"""Adaption API helper for UPIParse project.

Wraps the Adaption SDK for the common operations in our pipeline:
  - Invent a dataset (generate training rows)
  - Expand (localise to other languages)
  - Launch AutoScientist training
  - Check status and download results

Usage:
    python scripts/adaption_helper.py models           # list available models
    python scripts/adaption_helper.py datasets          # list datasets
    python scripts/adaption_helper.py status <id>       # check dataset/run status
    python scripts/adaption_helper.py invent <name> <description> <num_rows>
    python scripts/adaption_helper.py expand <dataset_id> <language>
    python scripts/adaption_helper.py train <dataset_id> [--model MODEL] [--iterations N]
    python scripts/adaption_helper.py train-status <experiment_id>
    python scripts/adaption_helper.py download <experiment_id|dataset_id> -o <path>
"""

import argparse
import json
import os
import sys
from pathlib import Path

# Load API key from .env
ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
if ENV_PATH.exists():
    for line in ENV_PATH.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, val = line.split("=", 1)
            os.environ.setdefault(key.strip(), val.strip())

API_KEY = os.environ.get("ADAPTION_API_KEY")
if not API_KEY:
    sys.exit("Set ADAPTION_API_KEY in .env or environment.")

from adaption import Adaption

client = Adaption(api_key=API_KEY)


def cmd_models(args):
    """List available base models for training."""
    models = client.autoscientist.list_models()
    print(f"{'ID':<55} {'Size':<8} {'Methods':<12} {'Training':<15} {'Reasoning'}")
    print("-" * 110)
    for m in models.models:
        methods = ", ".join(m.methods)
        ttypes = ", ".join(m.training_types)
        print(f"{m.id:<55} {m.model_size:<8} {methods:<12} {ttypes:<15} {m.train_with_reasoning}")


def cmd_datasets(args):
    """List all datasets."""
    result = client.datasets.list()
    for ds in result.datasets:
        print(f"  {ds.dataset_id}  {ds.status:<12}  {ds.name}  rows={ds.row_count}")


def cmd_status(args):
    """Check dataset status."""
    ds = client.datasets.get(dataset_id=args.id)
    print(f"ID:      {ds.dataset_id}")
    print(f"Name:    {ds.name}")
    print(f"Status:  {ds.status}")
    print(f"Rows:    {ds.row_count}")
    print(f"Kind:    {ds.kind}")
    print(f"Created: {ds.created_at}")
    print(f"Updated: {ds.updated_at}")
    if ds.error_data:
        print(f"Error:   {ds.error_data}")
    if ds.progress:
        print(f"Progress: {ds.progress}")


def cmd_invent(args):
    """Invent a dataset using Adaption's data generation."""
    print(f"Inventing dataset: {args.name}")
    print(f"  Prompt: {args.prompt[:120]}{'...' if len(args.prompt) > 120 else ''}")
    print(f"  Rows:   {args.rows}")
    if args.estimate:
        print("  Mode:   ESTIMATE ONLY (no credits spent)")

    result = client.datasets.invent(
        name=args.name,
        dataset_prompt=args.prompt,
        rows=args.rows,
        training_type="instruction_dataset",
        estimate=args.estimate,
    )
    print(f"\nResponse:")
    print(f"  {result}")


def cmd_expand(args):
    """Expand a dataset to other languages."""
    print(f"Expanding dataset {args.dataset_id} to {args.languages} (rows={args.rows})")
    if args.estimate:
        print("  Mode: ESTIMATE ONLY (no credits spent)")

    kwargs = {
        "dataset_id": args.dataset_id,
        "languages": args.languages,
        "estimate": args.estimate,
    }
    if args.rows is not None:
        kwargs["rows"] = args.rows

    result = client.datasets.expand(**kwargs)
    print(f"\nResponse:")
    print(f"  {result}")


def cmd_train(args):
    """Launch an AutoScientist training run."""
    model = args.model or "Qwen/Qwen3.5-2B"  # Default: smallest model under 3B
    iterations = args.iterations or 3

    print(f"Launching AutoScientist:")
    print(f"  Dataset:    {args.dataset_id}")
    print(f"  Model:      {model}")
    print(f"  Iterations: {iterations}")
    print(f"  Method:     instruction (SFT)")

    run = client.autoscientist.create(
        dataset_id=args.dataset_id,
        model=model,
        max_iterations=iterations,
        training_method="instruction",
    )
    print(f"\nRun launched:")
    print(f"  ID: {run.id}")
    print(f"\nMonitor with: python scripts/adaption_helper.py train-status {run.id}")


def cmd_train_status(args):
    """Check AutoScientist run status."""
    run = client.autoscientist.get(experiment_id=args.experiment_id)
    print(f"Experiment: {run}")


def cmd_download(args):
    """Download dataset or model weights."""
    out_path = args.output or "download"
    try:
        result = client.datasets.download(dataset_id=args.id)
        print(f"Downloaded dataset to {out_path}")
    except Exception:
        try:
            result = client.autoscientist.download(experiment_id=args.id)
            print(f"Downloaded model to {out_path}")
        except Exception as e:
            print(f"Download failed: {e}")


def main():
    parser = argparse.ArgumentParser(description="Adaption API helper for UPIParse.")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("models", help="List available base models")
    sub.add_parser("datasets", help="List all datasets")

    p_status = sub.add_parser("status", help="Check dataset status")
    p_status.add_argument("id", help="Dataset ID")

    p_invent = sub.add_parser("invent", help="Invent a dataset")
    p_invent.add_argument("name", help="Dataset name")
    p_invent.add_argument("prompt", help="Behaviour/dataset prompt for generation")
    p_invent.add_argument("rows", type=int, help="Number of rows to generate")
    p_invent.add_argument("--estimate", action="store_true", help="Estimate credits without running")

    p_expand = sub.add_parser("expand", help="Expand dataset to other languages")
    p_expand.add_argument("dataset_id", help="Source dataset ID")
    p_expand.add_argument("languages", nargs="+", help="Target languages (e.g. hi mr ta)")
    p_expand.add_argument("--rows", type=int, help="Target row count")
    p_expand.add_argument("--estimate", action="store_true", help="Estimate credits without running")

    p_train = sub.add_parser("train", help="Launch AutoScientist")
    p_train.add_argument("dataset_id", help="Adapted dataset ID")
    p_train.add_argument("--model", help="Base model ID (default: Qwen/Qwen3.5-2B)")
    p_train.add_argument("--iterations", type=int, help="Max iterations (default: 3)")

    p_tstatus = sub.add_parser("train-status", help="Check AutoScientist run")
    p_tstatus.add_argument("experiment_id", help="Experiment ID")

    p_dl = sub.add_parser("download", help="Download dataset or model")
    p_dl.add_argument("id", help="Dataset or experiment ID")
    p_dl.add_argument("-o", "--output", help="Output path")

    args = parser.parse_args()
    cmds = {
        "models": cmd_models,
        "datasets": cmd_datasets,
        "status": cmd_status,
        "invent": cmd_invent,
        "expand": cmd_expand,
        "train": cmd_train,
        "train-status": cmd_train_status,
        "download": cmd_download,
    }
    if args.command in cmds:
        cmds[args.command](args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
