# v2 Model & Verification Selection (`v2-selection-frozen`, `2026-12-08`)

> Selected exclusively on `data/dev_new.jsonl` (`max 5-gram Jaccard <= 0.5`, `n=520`) + `data/dev_v2.jsonl` + `data/dev2_v2.jsonl` (`n=362`). `data/test_v2.jsonl` and `data/test.jsonl` were never used for selection.

## Chosen Model
- **Model:** `models/v2b` (`Qwen/Qwen3.5-2B` + LoRA trained on `data/train_v2_final.csv`, `4,163` rows, Exp ID `7cad3c93-886e-4a3e-a4da-f95e3e7c4fd7`, AutoScientist `best_win_rate = 0.6899`).
- **Decoding:** Enum-constrained (`SchemaEnumLogitsProcessor` for `result`, `txn_type`, `currency`, `channel`).

## Selection-Set Comparison (`v2b` vs. `v2a` vs. `Run A`)
- **`dev_v2 + dev2_v2` (`n=362`):**
  - `v2b`: **84.3%** EM `[80.1%, 87.8%]`, **92.3%** Macro-F1, **4.8%** Crit-WbC (`3.0%` of all), **19.8%** Any-Field Error (`+1.9%` vs. `v2a`, `16/9`, McNemar `p = 0.2295`).
  - `v2a`: **82.3%** EM, **91.2%** Macro-F1, **5.8%** Crit-WbC, **21.8%** Any-Field Error.
  - `Run A`: **73.5%** EM, **7.9%** Crit-WbC, **36.4%** Any-Field Error.
- **`dev_new <= 0.5` (`n=520`, primary dev; full `dev_new` `n=521` is `70.4%`):**
  - `v2b`: **70.4%** EM, **6.5%** Crit-WbC, **38.5%** Any-Field Error (`+14.0%` vs. `v2a` on `n=521`, `[+10.6%, +17.1%]`, `81/8`, McNemar `p = 2.525e-16`).
  - `v2a`: **56.3%** EM, **12.2%** Crit-WbC, **54.5%** Any-Field Error.
  - `Run A`: **51.2%** EM, **17.5%** Crit-WbC, **61.8%** Any-Field Error.

## 3-Seed Variance (`v2b`, `v2b_s101`, `v2b_s202`)
- `dev_v2 + dev2_v2` (`n=362`): EM **84.0%–84.3%** (mean `84.2%`), Crit-WbC **4.8%–4.9%** (mean `4.9%`).
- `dev_new <= 0.5` (`n=520`): EM **69.0%–70.4%** (mean `69.7%`), Crit-WbC **6.5%–8.6%** (mean `7.3%`).

## Chosen Verification Layer (`scripts/verify.py`, Combined Selection Set `n=882`)
- Target (`Crit-WbC <= 1.0%`) was not reached in `[-99.00, -0.05]`.
- **Lowest Crit-WbC achieved:** **`grounding+logprob` at `thr = -0.05`** → Crit-WbC **1.7%** `[0.7%, 3.9%]`, Coverage **33.6%** (`296/882`), Record EM **57.1%**, Any-Field Error **16.9%**.
- **Reference operating points (same `grounding+logprob` pipeline):**
  - `thr = -99.00` (grounding checks only): Cov `68.0%` (`600/882`), Crit-WbC `5.8% [4.2%, 8.0%]`, Record EM `76.0%`.
  - `thr = -0.50`: Cov `61.5%` (`542/882`), Crit-WbC `4.4% [3.0%, 6.5%]`, Record EM `73.2%`.
