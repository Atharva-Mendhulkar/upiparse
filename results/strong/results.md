# Evaluation Results: Regex Baseline (Strong)

Test set size: 400

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| JSON Schema Validity | 100.0% |  |
| Record Exact Match | 68.0% | [63.0%, 72.8%] |
| Result-Class Macro-F1 | 76.4% | [71.2%, 81.1%] |
| Abstention Precision | 46.5% |  |
| Abstention Coverage | 92.0% |  |
| Wrong-but-Confident Rate | 5.4% | [2.8%, 8.2%] |

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 98.3% |
| amount | 100.0% |
| currency | 100.0% |
| channel | 98.3% |
| account_last4 | 100.0% |
| date | 100.0% |
| reference_id | 98.7% |
| balance_after | 99.1% |
| counterparty | 77.5% |

## By Language

| Language | Count | Record Exact Match |
|----------|-------|--------------------|
| en | 255 | 76.5% |
| hi | 76 | 56.6% |
| hinglish | 69 | 49.3% |

## Seen vs Unseen Template Families

| Slice | Count | Record Exact Match |
|-------|-------|--------------------|
| seen | 293 | 71.3% |
| unseen | 107 | 58.9% |

## Gold vs Template-Synthetic Subset

| Subset | Count | Record Exact Match |
|--------|-------|--------------------|
| gold | 100 | 74.0% |
| template_synthetic | 300 | 66.0% |
