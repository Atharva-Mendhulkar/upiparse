#!/usr/bin/env bash
# reproduce.sh — reproduce UPIParse evaluation results from a clean clone.
#
# Usage:
#   git clone <repo-url> && cd upiparse && bash scripts/reproduce.sh
#
# Requirements:
#   - Python 3.10+
#   - pip install jsonschema transformers torch  (for model inference)
#
# This script:
#   1. Validates the test set against the schema
#   2. Runs the regex baseline and evaluates it
#   3. (If model weights are available) Runs inference and evaluates
#   4. Prints the results table

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_DIR"

echo "=== UPIParse Reproduce Script ==="
echo "Working directory: $(pwd)"
echo ""

# --- Step 1: Validate test set ---
echo "--- Step 1: Validate test set against schema ---"
python3 scripts/validate_schema.py data/test.jsonl --strict
echo ""

# --- Step 2: Run string-in-text check ---
echo "--- Step 2: Check string fields in test set ---"
python3 scripts/check_strings_in_text.py data/test.jsonl --strict
echo ""

# --- Step 3: Run amount check ---
echo "--- Step 3: Check amounts in test set ---"
python3 scripts/check_amount.py data/test.jsonl --strict
echo ""

# --- Step 4: Run regex baseline ---
echo "--- Step 4: Run regex baseline ---"
python3 scripts/regex_baseline.py data/test.jsonl -o results/regex_results.jsonl --mode strong
python3 scripts/eval.py \
    --predictions results/regex_results.jsonl \
    --test data/test.jsonl \
    --system-name "Regex Baseline (Strong)" \
    --output-dir results/
echo ""

# --- Step 5: Run model inference (if available) ---
ADAPTER_PATH="${1:-}"
if [ -n "$ADAPTER_PATH" ]; then
    echo "--- Step 5: Run model inference ---"
    echo "Adapter path: $ADAPTER_PATH"
    python3 scripts/eval_adapter_local.py --adapter "$ADAPTER_PATH" --test data/test.jsonl --constrained -o results/model_preds.jsonl
    python3 scripts/eval.py \
        --predictions results/model_preds.jsonl \
        --test data/test.jsonl \
        --baseline results/regex_results.jsonl \
        --system-name "UPIParse" \
        --output-dir results/
else
    echo "--- Step 5: Skipped (no adapter path provided) ---"
    echo "  Usage: bash scripts/reproduce.sh <adapter-path>"
fi

echo ""
echo "=== Done ==="
echo "Results written to results/"
