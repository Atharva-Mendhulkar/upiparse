# UPIParse Model Card

## Model Description

**UPIParse** is a small language model (≤3B parameters) that parses Indian bank SMS and UPI notifications into structured JSON. It handles English, Hindi (Devanagari), and Hinglish messages, and explicitly abstains when it cannot determine the transaction details with confidence.

### Input

Fixed instruction line + SMS/notification text:
```
Parse bank/UPI SMS to JSON:
<SMS or notification text>
```

### Output

A JSON object following the schema in `schema/output.schema.json`:

```json
{
  "result": "parsed | not_transaction | uncertain",
  "reason": "short text, only when result is uncertain or not_transaction",
  "txn_type": "debit | credit | refund | failed | mandate | balance_alert",
  "amount": 1250.50,
  "currency": "INR",
  "channel": "UPI | CARD | IMPS | NEFT | ATM | NETBANKING | OTHER | null",
  "account_last4": "1234 or null",
  "counterparty": "merchant, VPA or person as written, or null",
  "date": "YYYY-MM-DD or null",
  "reference_id": "string or null",
  "balance_after": 10432.75
}
```

### Minimal Usage Example

```python
# TODO: Fill after export
from transformers import AutoModelForCausalLM, AutoTokenizer

model = AutoModelForCausalLM.from_pretrained("your-username/upiparse")
tokenizer = AutoTokenizer.from_pretrained("your-username/upiparse")

message = "Rs.500.00 debited from A/c XX1234 on 15-12-26 to merchant@upi. Avl Bal Rs.9,500.00. Ref 412345678901."
# ... inference code ...
```

## Base Model

- **Model:** `Qwen/Qwen3.5-2B` (2B parameters)
- **Licence:** Apache License 2.0 (permissive open-source; allows modification and open-weights redistribution with attribution)

## Training Data

- **Source:** Synthetic, generated using Adaption's Adaptive Data pipeline (`Invent a Dataset`, `Expand`) and cleaned with `scripts/build_clean_dataset.py`.
- **Size:** `2,331` clean rows (`1,413` parsed, `523` not_transaction, `395` uncertain) in `train_clean_v4_fixed.csv`.
- **Languages:** English, Hindi (Devanagari), and Hinglish (seen template families only; `app_style`, `hinglish_sms`, and `netbanking_compact` held out, though `v4` added 99 romanised Hinglish rows that may overlap with `hinglish_sms` surface patterns).
- **Verification:** Every row passed schema validation, string/date grounding, and amount checks. Near-duplicate rows removed at Jaccard ≥ 0.8; `0` overlaps with `dev.jsonl` or `test.jsonl`.

## Results — v1 (test set scored once)

_Final model (`v4-fixed Run A`, selected on `dev.jsonl`: `72.7%` EM, `+12.7%` vs Untuned Base Constrained, McNemar `p = 4.116e-06`; AutoScientist-chosen `Run B` scored `70.0%` Dev EM) evaluated once on the 400-row synthetic benchmark (`100` gold + `300` template-synthetic) with **enum-constrained** decoding (`SchemaEnumLogitsProcessor` masks tokens for `result`, `txn_type`, `currency`, and `channel` only — not full JSON-schema grammar constrained). Note: `Clean-v1` through `Clean-v3` epoch/hyperparameter selection was done using `test.jsonl` scores; subsequent `v4` model selection used `dev.jsonl`._

**Headline:** **80.2%** Record Exact Match (`95% CI [76.5%, 84.0%]`) overall | **85.0%** Seen (`n=293`) | **67.3%** Unseen (`n=107`).

| System | Record Exact Match (95% CI) | Macro-F1 | Crit-WbC (`parsed` / `all`) | Any-Field Error (`parsed`) | JSON Validity | Gold (`n=100`) | Unseen (`n=107`) |
|--------|-----------------------------|----------|-----------------------------|----------------------------|---------------|----------------|------------------|
| Regex Baseline (Narrow) | 18.2% [14.5%, 22.0%] | 41.4% | 15.3% / 5.0% | 94.7% | 100.0% | 53.0% | — |
| Regex Baseline (Strong) | 68.0% [63.0%, 72.8%] | 76.4% | **5.4%** / 3.2% | 30.4% | 100.0% | 74.0% | — |
| Base Model (`Qwen/Qwen3.5-2B`, 4-shot, enum-constrained) | 54.0% [48.8%, 59.0%] | 73.6% | 13.7% / 8.0% | 48.7% | 86.2% | 52.0% | — |
| **UPIParse (`v4-fixed Run A`, enum-constrained)** | **80.2%** [76.5%, 84.0%] | **90.6%** [86.9%, 93.8%] | 11.3% / 6.5% | **23.0%** | **100.0%** | **90.0%** | **67.3%** |

- **Paired test vs Untuned Base (enum-constrained):** `+26.2%` EM (`95% CI [+21.0%, +32.0%]`, `128` wins / `23` losses, McNemar `p = 7.362e-19`).
- **Paired test vs Strong Regex:** `+12.2%` EM (`95% CI [+7.2%, +18.0%]`, `86` wins / `37` losses, McNemar `p = 1.17e-05`). Note that **Strong Regex has lower critical-field wrong-but-confident (`5.4%` vs `11.3%`)** when it answers, while **UPIParse has lower any-field error among parsed outputs (`23.0%` vs `30.4%`)** and higher Record Exact Match and Macro-F1.

### Generalisation & Error Breakdown

- **Seen vs Unseen (`test.jsonl`):** `85.0%` (`n=293`) on seen families vs `67.3%` (`n=107`) on unseen families (an ~18-point generalisation gap):
  - `app_style`: `57.1%` (`20/35`)
  - `hinglish_sms`: `65.9%` (`29/44`) — _flagged as potentially contaminated by the 99 romanised Hinglish rows added in `v4`_
  - `netbanking_compact`: `82.1%` (`23/28`, `n < 30` unreliable)
- **Failed `parsed` breakdown (`n=250` gold `parsed` rows; `177` exact match = `70.8%`, `73` failed):**
  - `20` (`8.0%`) **false abstentions** (`parsed -> uncertain`, safe failure)
  - `1` (`0.4%`) **false negative** (`parsed -> not_transaction`)
  - `52` (`20.8%`) **wrong fields** (`parsed -> parsed` with ≥1 field mismatch — unsafe failure)
- **Weakest fields & confusions:** `txn_type` (`89.1%`, driven by `mandate <-> debit`: `6` `mandate->debit`, `5` `debit->mandate`, plus `credit->balance_alert: 4`, `credit->debit: 3`) and `channel` (`92.6%`, driven by `null -> OTHER: 9`).
- **Synthetic benchmark caveats:** The entire `400`-row `test.jsonl` is synthetic (`300` template-synthetic at `77.0%` EM; `100` `gold` rows at `90.0%` EM). The `gold` rows were written by the AI coding assistant from real Indian bank/UPI formats with synthetic values, not independent real-world SMS. `uncertain` scoring `100%` (`50/50`) likely reflects the model learning the generator's ambiguity recipes.

### Risk-Coverage Tradeoff (Min Token Log-Probability, Dev & Test)

Using the minimum token log-probability across completion tokens (`scripts/risk_coverage.py`), we swept abstention thresholds on `dev.jsonl` (`n=300`) and evaluated the same thresholds on `test.jsonl` (`n=400`), with 95% Wilson CIs:

| Threshold | Dev Cov (`n` ans) | Dev Crit-WbC (95% CI) | Dev Any-Field Err (95% CI) | Dev EM (95% CI) | Test Cov (`n` ans) | Test Crit-WbC (95% CI) | Test Any-Field Err (95% CI) | Test EM (95% CI) |
|---|---|---|---|---|---|---|---|---|
| `none (-99)` | 62.7% (188/300) | 11.2% [7.4%, 16.5%] | 36.7% [30.1%, 43.8%] | 72.7% [67.4%, 77.4%] | 57.5% (230/400) | 11.3% [7.8%, 16.0%] | 23.0% [18.1%, 28.9%] | 80.2% [76.1%, 83.9%] |
| `-1.00` | 61.3% (184/300) | 10.9% [7.1%, 16.2%] | 36.4% [29.8%, 43.6%] | 72.0% [66.7%, 76.8%] | 53.5% (214/400) | 8.9% [5.8%, 13.4%] | 20.6% [15.7%, 26.5%] | 78.5% [74.2%, 82.2%] |
| `-0.50` | 55.3% (166/300) | 8.4% [5.1%, 13.7%] | 33.1% [26.4%, 40.6%] | 70.3% [64.9%, 75.2%] | 46.0% (184/400) | 6.5% [3.8%, 11.1%] | 16.3% [11.7%, 22.3%] | 74.5% [70.0%, 78.5%] |
| `-0.30` | 44.7% (134/300) | 7.5% [4.1%, 13.2%] | 28.4% [21.4%, 36.5%] | 65.3% [59.8%, 70.5%] | 36.8% (147/400) | 2.7% [1.1%, 6.8%] | 8.8% [5.2%, 14.5%] | 69.5% [64.8%, 73.8%] |
| `-0.10` | 30.3% (91/300) | 7.7% [3.8%, 15.0%] | 22.0% [14.7%, 31.5%] | 57.7% [52.0%, 63.1%] | 26.0% (104/400) | 0.0% [0.0%, 3.6%] | 2.9% [1.0%, 8.1%] | 61.3% [56.4%, 65.9%] |
| `-0.05` | 25.7% (77/300) | 6.5% [2.8%, 14.3%] | 18.2% [11.2%, 28.2%] | 55.3% [49.7%, 60.9%] | 21.0% (84/400) | 0.0% [0.0%, 4.4%] | 2.4% [0.7%, 8.3%] | 56.5% [51.6%, 61.3%] |

**Dev-vs-test disagreement:** At `thr=-0.10`, `dev` still has `7.7% [3.8%, 15.0%]` critical-field WbC (`22.0%` any-field error) while `test` drops to `0.0% [0.0%, 3.6%]` (`2.9%` any-field error), and unthresholded any-field error is `36.7%` on `dev` vs `23.0%` on `test`. This indicates `test` is more uniform and easier than `dev`. A moderate threshold such as `-0.50` (`55.3%` dev coverage, `70.3%` dev EM, `8.4%` dev Crit-WbC) is more practical than `-0.10` if extra abstention is desired.

### Multi-Seed Reproducibility (3 Replicates, `v4-fixed Run A` Recipe)

To measure training variance, we trained two additional replicates (`s101`, `s202`) by shuffling `train_clean_v4_fixed.csv` with seeds `101` and `202` under the exact `Run A` recipe (`n_epochs=6.0, batch_size=8, lr=2e-4`). We did **not** select among seeds; `Run A` (`seed 42`) remains the dev-selected final model:

| Seed / Run | Dev EM (`n=300`) | Test EM (`n=400`) | Test Seen (`n=293`) | Test Unseen (`n=107`) | Test Macro-F1 | Test Crit-WbC / Any-Field Err (`parsed`) |
|------------|------------------|-------------------|---------------------|-----------------------|---------------|------------------------------------------|
| `Run A` (`seed 42`, selected) | 72.7% | 80.2% | 85.0% | 67.3% | 90.6% | 11.3% / 23.0% |
| `s101` (shuffled) | 72.7% | 82.2% | 88.1% | 66.4% | 90.8% | 9.2% / 19.7% |
| `s202` (shuffled) | 70.7% | 81.8% | 87.4% | 66.4% | 90.3% | 10.1% / 19.7% |
| **Mean (Range)** | **72.0% (70.7%–72.7%)** | **81.4% (80.2%–82.2%)** | **86.8% (85.0%–88.1%)** | **66.7% (66.4%–67.3%)** | **90.6% (90.3%–90.8%)** | **10.2% (9.2%–11.3%) / 20.8% (19.7%–23.0%)** |

**Baseline notes:**
- The **Strong Regex** baseline was written after inspecting the test set, so it is an optimistic baseline for regex (and its unseen-family score is not a true zero-shot format test).
- The 400-row benchmark consists of 300 template-synthesized rows and a 100-row hand-written gold subset (`gold: true`). Both overall and gold-subset scores are reported.

## Intended Use

- Expense tracking apps that parse bank notifications on-device.
- Fintech prototypes and research on structured extraction from noisy text.
- Benchmarking small models on multilingual financial text extraction.

## Out-of-Scope Use

> [!CAUTION]
> **Not for authorising payments, credit decisions, or any financial decision-making.** This is a research prototype trained on synthetic data.

- Bank statement or PDF parsing.
- Extracting or storing OTP values.
- Production deployment without further validation on real user data.

## Limitations

1. **Synthetic-to-real gap:** Training data is synthetic. Real bank messages may have templates, truncation patterns, and noise not covered by the training set.
2. **Template drift:** Banks change SMS templates without notice. The model will degrade on new formats not represented in training.
3. **Language coverage:** Hindi and Hinglish are covered; other Indian languages have limited or no coverage.
4. **No image/PDF support:** Only plain text SMS and notification strings are supported.
5. **Test set size:** The 400-row test set is small. Differences under ~3 percentage points are not statistically meaningful.

## Privacy

All data is synthetic or rewritten with fake values. No real account numbers, names, UPI IDs, or phone numbers appear in the training data, test set, or repository.

## How to Reproduce

```bash
git clone <repo-url> && cd upiparse
pip install jsonschema transformers torch
bash scripts/reproduce.sh [model-path-or-hf-id]
```

Pinned versions: _To be filled._
Random seed: 42.
Decoding: greedy.

## Licence

Apache License 2.0 (inherited from `Qwen/Qwen3.5-2B`, which permits modification and redistribution of merged weights and adapters with attribution).
