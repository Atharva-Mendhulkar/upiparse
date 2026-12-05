# Evaluation Results: Regex Baseline (Narrow)

Test set size: 400

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| JSON Schema Validity | 100.0% |  |
| Record Exact Match | 18.2% | [14.5%, 22.0%] |
| Result-Class Macro-F1 | 41.4% | [36.1%, 46.7%] |
| Abstention Precision | 19.1% |  |
| Abstention Coverage | 96.0% |  |
| Wrong-but-Confident Rate | 15.3% | [10.0%, 21.6%] |

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 94.1% |
| amount | 99.2% |
| currency | 100.0% |
| channel | 96.6% |
| account_last4 | 92.4% |
| date | 89.0% |
| reference_id | 97.5% |
| balance_after | 95.8% |
| counterparty | 9.3% |

## By Language

| Language | Count | Record Exact Match |
|----------|-------|--------------------|
| en | 255 | 20.8% |
| hi | 76 | 11.8% |
| hinglish | 69 | 15.9% |

## Seen vs Unseen Template Families

| Slice | Count | Record Exact Match |
|-------|-------|--------------------|
| seen | 293 | 24.6% |
| unseen | 107 | 0.9% |

## Gold vs Template-Synthetic Subset

| Subset | Count | Record Exact Match |
|--------|-------|--------------------|
| gold | 100 | 53.0% |
| template_synthetic | 300 | 6.7% |
