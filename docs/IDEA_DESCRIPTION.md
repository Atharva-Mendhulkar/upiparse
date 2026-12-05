# UPIParse — Idea Description

## Problem
Indian bank and UPI SMS notifications arrive in noisy English, Hindi (Devanagari), and Hinglish templates. Rule-based regex parsers break when banks change wording or send unfamiliar formats, while untuned small language models often hallucinate JSON fields or guess instead of abstaining on ambiguous messages.

## What Was Built
**UPIParse** is an open-weights 2B-parameter model (`Qwen/Qwen3.5-2B`, LoRA fine-tuned on `2,331` clean synthetic rows across English, Hindi, and Hinglish) that converts bank/UPI SMS into strict JSON matching `schema/output.schema.json`. It uses **enum-constrained decoding** (`SchemaEnumLogitsProcessor` for `result`, `txn_type`, `currency`, and `channel`) and explicitly predicts `uncertain` on truncated, multi-amount, or ambiguous messages.

## Headline Results (`test.jsonl`, 400 rows)
- **UPIParse (`v4-fixed Run A`, enum-constrained):** **80.2%** Record Exact Match (`95% CI [76.5%, 84.0%]`), **90.6%** Macro-F1 (`[86.9%, 93.8%]`), **100.0%** JSON schema validity.
- **vs. Untuned Base (`54.0% [48.8%, 59.0%]`, `86.2%` schema validity):** **+26.2%** EM (`[+21.0%, +32.0%]`, McNemar `p = 7.362e-19`).
- **vs. Strong Regex (`68.0% [63.0%, 72.8%]`):** **+12.2%** EM (`[+7.2%, +18.0%]`, McNemar `p = 1.17e-05`).
- **Seen vs. Unseen:** `85.0%` (`n=293`) on seen template families vs. `67.3%` (`n=107`) on unseen families (`hinglish_sms` `65.9%` is flagged as potentially contaminated by `v4` Hinglish training rows). Across 3 shuffled seeds, test EM averages `81.4%` (`80.2%–82.2%`).
- **Error Rates & Risk-Coverage:** Critical-field wrong-but-confident (`result`, `txn_type`, `amount`) is `11.3% [7.3%, 15.5%]` vs. Strong Regex `5.4%` — Strong Regex is safer on critical fields when it answers. Any-field error among parsed outputs is `23.0% [17.7%, 28.6%]` vs. Strong Regex `30.4%`. Adding a min-token log-probability threshold (`-0.50`) reduces Crit-WbC to `8.4%` on dev (`55.3%` coverage, `70.3%` EM) and `6.5%` on test (`46.0%` coverage, `74.5%` EM); stricter `-0.10` disagrees between dev (`7.7%`) and test (`0.0% [0.0%, 3.6%]`).

## Adaption Tools Used
- **Invent a Dataset & Expand:** Generated English, Hinglish, and Hindi (Devanagari) training and dev batches (`data/train_clean_v4_fixed.csv`, `data/dev.jsonl`).
- **AutoScientist:** Co-optimised LoRA hyperparameters and selected the `v4-fixed Run A` recipe (`n_epochs=6.0`, `lr=2e-4`, `batch_size=8`) on `dev.jsonl` (`72.7%` Dev EM).
- **Blueprint & Visualize:** Local rules in `adaption/blueprint.md`; platform `Visualize` screenshot and `Blueprint` verification _unverified / pending screenshot capture_.
- **Export:** Colab/Kaggle merge and private Hugging Face / Kaggle upload prepared (_pending execution_).

## Who Benefits
Personal finance apps, expense trackers, and micro-merchant bookkeeping tools needing on-device or low-cost structured SMS parsing without sending raw financial messages to external APIs.

## Limitations
All training, dev, and test data are synthetic (`100` `gold` test rows were written by the AI coding assistant from Indian bank formats with fake values); evaluation on anonymised real-world SMS (`real_anon.txt`) is _pending_. `txn_type` (`mandate↔debit`) and `channel` (`null→OTHER`) remain the primary error sources.
