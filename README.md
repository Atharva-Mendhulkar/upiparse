# UPIParse

An open-weights small language model (≤3B parameters) that parses Indian bank SMS and UPI notifications into structured JSON — and says "uncertain" when it should.

Built for the [Adaptive Intelligence Challenge](https://hackculture.io) using [Adaption](https://adaption.ai)'s data pipeline.

## Quick Start

### 1. Install
```bash
pip install jsonschema transformers peft accelerate torch
```

### 2. Fixed Instruction & Usage Example
Every prompt uses the exact fixed instruction line `Parse bank/UPI SMS to JSON:\n`:

```python
import json, re, torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

INSTRUCTION = "Parse bank/UPI SMS to JSON:\n"
sms = "Rs.500.00 debited from A/c XX1234 on 15/12/26 to merchant@upi via UPI. Avl Bal Rs.9,500.00. Ref 412345678901."

tok = AutoTokenizer.from_pretrained("Qwen/Qwen3.5-2B")
base = AutoModelForCausalLM.from_pretrained("Qwen/Qwen3.5-2B", torch_dtype=torch.bfloat16, device_map="auto")
model = PeftModel.from_pretrained(base, "models/clean_v4_fixed_runA").eval()

prompt = tok.apply_chat_template(
    [{"role": "user", "content": INSTRUCTION + sms}],
    tokenize=False, add_generation_prompt=True, enable_thinking=False,
)
inputs = tok(prompt, return_tensors="pt").to(model.device)
with torch.no_grad():
    out = model.generate(**inputs, max_new_tokens=256, do_sample=False)
text = tok.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
print(json.loads(re.search(r"\{.*\}", text, re.S).group(0)))
```

### 3. Reproduce & Evaluate
```bash
# Validate test set, run strong regex baseline, and score it:
bash scripts/reproduce.sh

# Score any prediction JSONL with paired bootstrap CIs & McNemar test:
python3 scripts/eval.py \
  --predictions results/regex_results.jsonl \
  --test data/test.jsonl \
  --system-name "Regex Baseline (Strong)" \
  --output-dir results/regex_check
```

## Results — v1 (test set scored once)

**Headline:** **80.2%** Record Exact Match overall | **85.0%** Seen (`n=293`) | **67.3%** Unseen (`n=107`). Enum-constrained decoding (`SchemaEnumLogitsProcessor`) masks `result`, `txn_type`, `currency`, and `channel` tokens only.

| System | Record Exact Match | Macro-F1 | Crit-WbC (`parsed` / `all`) | Any-Field Error (`parsed`) |
|--------|-------------------|----------|-----------------------------|----------------------------|
| Regex Baseline (Strong) | 68.0% | 76.4% | **5.4%** / 3.2% | 30.4% |
| Base Model (`Qwen/Qwen3.5-2B`, 4-shot, enum-constrained) | 54.0% | 73.6% | 13.7% / 8.0% | 48.7% |
| **UPIParse (`v4-fixed Run A`, enum-constrained)** | **80.2%** | **90.6%** | 11.3% / 6.5% | **23.0%** |

Strong Regex has lower critical-field wrong-but-confident (`5.4%` vs `11.3%`), while UPIParse has lower any-field error among parsed outputs (`23.0%` vs `30.4%`) and wins on Record Exact Match (`+12.2%`, `p = 1.17e-05`) and Macro-F1. See [MODEL_CARD.md](MODEL_CARD.md) for per-family unseen breakdowns, full risk-coverage tables, and caveats.

## What It Does

Takes a message like:

```
Rs.500.00 debited from A/c XX1234 on 15/12/26 to merchant@upi via UPI. Avl Bal Rs.9,500.00. Ref 412345678901.
```

And outputs:

```json
{
  "result": "parsed",
  "txn_type": "debit",
  "amount": 500.00,
  "currency": "INR",
  "channel": "UPI",
  "account_last4": "1234",
  "counterparty": "merchant@upi",
  "date": "2026-12-15",
  "reference_id": "412345678901",
  "balance_after": 9500.00
}
```

For non-transactions (OTPs, promos), it returns `{"result": "not_transaction", ...}`.
For ambiguous messages, it returns `{"result": "uncertain", ...}` instead of guessing.

## Repository Structure

```
upiparse/
  README.md                   ← you are here
  MODEL_CARD.md               model card with results, limitations, and usage
  schema/output.schema.json   frozen output schema
  data/
    test.jsonl                400-row hand-built benchmark
    train_sample.jsonl        public sample of synthetic training data
    DATASET_CARD.md           dataset card for the benchmark
  adaption/
    blueprint.md              Blueprint rules for data generation
    generation_prompts/       one file per template-family batch
    autoscientist.md          outcome statement, run IDs, chosen recipe
    credits_log.csv           credit usage log
  scripts/
    validate_schema.py        validate JSONL against the output schema
    check_strings_in_text.py  check string fields appear in message text
    check_amount.py           check labelled amounts match text
    dedupe.py                 exact + near-duplicate removal
    regex_baseline.py         regex baseline parser
    eval.py                   full evaluation with CIs and slices
    reproduce.sh              one command to reproduce results
  results/
    results.json              machine-readable evaluation output
    results.md                markdown table for the model card
```

## Benchmark

The 400-row test set is a synthetic benchmark (`300` template-synthetic rows + `100` gold rows written by the AI coding assistant from real Indian bank/UPI formats with synthetic values). See `data/DATASET_CARD.md` for details. It is split by template family so unseen-format generalisation is measurable.

## Languages

- **English** — standard Indian bank SMS style
- **Hindi (Devanagari)** — Hindi bank notifications
- **Hinglish** — romanised Hindi mixed with English banking terms
- Marathi and Tamil are stretch goals

## Adaption Tools Used

| Tool | Purpose |
|------|---------|
| Blueprint | Schema enforcement, fake-data rules, class balance |
| Invent a Dataset | Generate training rows per template family |
| Forge | Grounded examples from template-spec documents |
| Expand | Localise to Hindi, Marathi, Tamil |
| Visualize | Find data gaps, label errors, failure patterns |
| AutoScientist | Train the model with co-optimised data and recipe |
| Export | Publish weights to Hugging Face and Kaggle |

## Privacy

All data is synthetic. No real account numbers, names, UPI IDs, or phone numbers appear anywhere in this repository.

## Licence

Apache License 2.0 (inherited from `Qwen/Qwen3.5-2B`).
