#!/usr/bin/env python3
"""Validate UPIParse JSONL rows against the frozen output schema.

Usage:
    python scripts/validate_schema.py data/train.jsonl
    python scripts/validate_schema.py data/test.jsonl --strict

Each line of the input JSONL must have:
  - "message": the original SMS / notification text
  - "output":  the expected (or predicted) JSON object matching schema/output.schema.json

With --strict, the script exits with code 1 on any validation failure.
"""

import argparse
import json
import sys
from pathlib import Path

try:
    import jsonschema
except ImportError:
    sys.exit("jsonschema is required: pip install jsonschema")


SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schema" / "output.schema.json"


def load_schema() -> dict:
    with open(SCHEMA_PATH) as f:
        schema = json.load(f)
    # Remove the custom key that is not standard JSON Schema
    for prop in schema.get("properties", {}).values():
        prop.pop("const_or_null", None)
    return schema


def validate_row(output: dict, schema: dict) -> list[str]:
    """Return a list of validation error messages for a single output object."""
    errors = []
    validator = jsonschema.Draft7Validator(schema)
    for err in validator.iter_errors(output):
        path = ".".join(str(p) for p in err.absolute_path) or "(root)"
        errors.append(f"  {path}: {err.message}")
    return errors


def main():
    parser = argparse.ArgumentParser(description="Validate UPIParse JSONL against the output schema.")
    parser.add_argument("input", type=Path, help="Path to a JSONL file.")
    parser.add_argument("--strict", action="store_true", help="Exit with code 1 on any failure.")
    args = parser.parse_args()

    schema = load_schema()
    total = 0
    failed = 0

    with open(args.input) as f:
        for lineno, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            total += 1
            try:
                row = json.loads(line)
            except json.JSONDecodeError as e:
                print(f"Line {lineno}: invalid JSON — {e}")
                failed += 1
                continue

            output = row.get("output", row)
            errs = validate_row(output, schema)
            if errs:
                failed += 1
                print(f"Line {lineno}: {len(errs)} schema error(s)")
                for e in errs:
                    print(e)

    valid = total - failed
    pct = (valid / total * 100) if total else 0
    print(f"\n--- Schema validation ---")
    print(f"Total:  {total}")
    print(f"Valid:  {valid} ({pct:.1f}%)")
    print(f"Failed: {failed}")

    if args.strict and failed > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
