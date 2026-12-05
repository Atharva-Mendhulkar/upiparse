# UPIParse v2 Plan

> **Note:** The metrics below are **TARGETS** for v2, not achieved results. v1 (`v4-fixed Run A`, `80.2%` EM, `67.3%` unseen, `11.3%` Crit-WbC) is frozen at tag `v1-release` (`results/v1/`, `results/FROZEN.md`).

## v2 Targets (Not Results)

| Metric | v1 (Frozen Baseline) | v2 Target |
|---|---|---|
| Record Exact Match | `80.2%` | **> 90%** |
| Unseen-Format Accuracy | `67.3%` | **> 85%** |
| Critical Wrong-but-Confident (`result`, `txn_type`, `amount`) | `11.3%` (unthresholded) | **< 1%** at stated coverage |

## Rules for v2

1. **v1 is frozen:** Do not modify any file listed in `results/FROZEN.md`. All new work uses `_v2` / `-v2` paths.
2. **Test discipline:** `data/test.jsonl` is burned and will not be used for selection, tuning, thresholds, or error analysis. `data/dev.jsonl` and `data/dev2.jsonl` are used for decisions; final scoring happens once on `test_v2` and once on the real-SMS set.
3. **Adaption credit gate:** Every `Invent`, `Expand`, or `Forge` call requires explicit approval of row count and credit cost before launch and is logged in `adaption/credits_log.csv`.
4. **Quality gates:** Every generated row must pass schema validation, string-in-text, amount parse, date grounding, deduplication (5-gram Jaccard > 0.8), and overlap checks against all dev/test sets.
