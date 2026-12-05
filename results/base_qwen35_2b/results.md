# Evaluation Results: Qwen3.5-2B (Untuned Few-Shot)

Test set size: 400

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| JSON Schema Validity | 86.8% |  |
| Record Exact Match | 57.2% | [52.2%, 62.0%] |
| Result-Class Macro-F1 | 77.2% | [71.5%, 83.2%] |
| Abstention Precision | 95.7% |  |
| Abstention Coverage | 44.0% |  |
| Wrong-but-Confident Rate | 16.1% | [11.3%, 21.0%] |

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 88.7% |
| amount | 98.6% |
| currency | 98.1% |
| channel | 86.3% |
| account_last4 | 86.8% |
| date | 98.1% |
| reference_id | 100.0% |
| balance_after | 93.9% |
| counterparty | 89.6% |

## By Language

| Language | Count | Record Exact Match |
|----------|-------|--------------------|
| en | 255 | 54.5% |
| hi | 76 | 60.5% |
| hinglish | 69 | 63.8% |

## Seen vs Unseen Template Families

| Slice | Count | Record Exact Match |
|-------|-------|--------------------|
| seen | 293 | 59.0% |
| unseen | 107 | 52.3% |

## Gold vs Template-Synthetic Subset

| Subset | Count | Record Exact Match |
|--------|-------|--------------------|
| gold | 100 | 52.0% |
| template_synthetic | 300 | 59.0% |
