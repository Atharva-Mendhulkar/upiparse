#!/usr/bin/env python3
"""Deduplicate UPIParse JSONL rows.

Two-stage deduplication:
  1. Exact: normalised-text hashing (lowercase, collapse whitespace, strip punctuation).
  2. Near-duplicate: 5-gram character Jaccard above 0.8 is a duplicate.

Usage:
    python scripts/dedupe.py data/train.jsonl -o data/train_deduped.jsonl
    python scripts/dedupe.py data/train.jsonl --dry-run         # report only
    python scripts/dedupe.py data/train.jsonl data/test.jsonl --cross-check  # test-vs-train overlap
"""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path


def normalise(text: str) -> str:
    """Lowercase, collapse whitespace, strip punctuation (preserving Unicode letters/digits)."""
    text = text.lower()
    text = re.sub(r"[^\w\s]", "", text, flags=re.UNICODE)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def text_hash(text: str) -> str:
    return hashlib.sha256(normalise(text).encode()).hexdigest()


def char_ngrams(text: str, n: int = 5) -> set[str]:
    normed = normalise(text)
    if len(normed) < n:
        return {normed}
    return {normed[i:i + n] for i in range(len(normed) - n + 1)}


def jaccard(a: set, b: set) -> float:
    if not a and not b:
        return 1.0
    intersection = len(a & b)
    union = len(a | b)
    return intersection / union if union else 0.0


def load_rows(path: Path) -> list[dict]:
    rows = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def deduplicate(rows: list[dict], threshold: float = 0.8) -> tuple[list[dict], list[int]]:
    """Return (kept_rows, dropped_indices)."""
    seen_hashes: set[str] = set()
    kept_ngrams: list[tuple[int, set[str]]] = []
    kept: list[dict] = []
    dropped: list[int] = []

    for idx, row in enumerate(rows):
        message = row.get("message", "")
        h = text_hash(message)

        # Exact duplicate
        if h in seen_hashes:
            dropped.append(idx)
            continue

        # Near duplicate
        ngrams = char_ngrams(message)
        is_near_dup = False
        for kept_idx, kept_ng in kept_ngrams:
            if jaccard(ngrams, kept_ng) >= threshold:
                is_near_dup = True
                dropped.append(idx)
                break

        if is_near_dup:
            continue

        seen_hashes.add(h)
        kept_ngrams.append((idx, ngrams))
        kept.append(row)

    return kept, dropped


def cross_check(train_rows: list[dict], test_rows: list[dict], threshold: float = 0.8) -> list[tuple[int, int, float]]:
    """Find test rows that overlap with train rows. Returns (test_idx, train_idx, jaccard)."""
    overlaps = []
    train_data = [(i, char_ngrams(r.get("message", ""))) for i, r in enumerate(train_rows)]

    for test_idx, test_row in enumerate(test_rows):
        test_ng = char_ngrams(test_row.get("message", ""))
        for train_idx, train_ng in train_data:
            j = jaccard(test_ng, train_ng)
            if j >= threshold:
                overlaps.append((test_idx, train_idx, j))
                break

    return overlaps


def main():
    parser = argparse.ArgumentParser(description="Deduplicate UPIParse JSONL rows.")
    parser.add_argument("input", type=Path, help="Primary JSONL file (train).")
    parser.add_argument("second", type=Path, nargs="?", help="Second file for --cross-check (test).")
    parser.add_argument("-o", "--output", type=Path, help="Output path for deduped JSONL.")
    parser.add_argument("--dry-run", action="store_true", help="Report duplicates without writing.")
    parser.add_argument("--cross-check", action="store_true", help="Check second file against first for overlap.")
    parser.add_argument("--threshold", type=float, default=0.8, help="Jaccard threshold (default 0.8).")
    args = parser.parse_args()

    if args.cross_check:
        if not args.second:
            sys.exit("--cross-check requires two input files (train then test).")
        train_rows = load_rows(args.input)
        test_rows = load_rows(args.second)
        overlaps = cross_check(train_rows, test_rows, args.threshold)

        print(f"--- Cross-check: {args.second.name} vs {args.input.name} ---")
        print(f"Test rows:    {len(test_rows)}")
        print(f"Overlapping:  {len(overlaps)}")
        if overlaps:
            for test_idx, train_idx, j in overlaps[:20]:
                print(f"  test[{test_idx}] ~ train[{train_idx}]  jaccard={j:.3f}")
                print(f"    test:  {test_rows[test_idx].get('message', '')[:80]}...")
                print(f"    train: {train_rows[train_idx].get('message', '')[:80]}...")
            if len(overlaps) > 20:
                print(f"  ... and {len(overlaps) - 20} more")
        return

    rows = load_rows(args.input)
    kept, dropped = deduplicate(rows, args.threshold)

    print(f"--- Deduplication ---")
    print(f"Input:   {len(rows)}")
    print(f"Kept:    {len(kept)}")
    print(f"Dropped: {len(dropped)}")

    if args.dry_run:
        return

    out_path = args.output or args.input.with_stem(args.input.stem + "_deduped")
    with open(out_path, "w") as f:
        for row in kept:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"Written: {out_path}")


if __name__ == "__main__":
    main()
