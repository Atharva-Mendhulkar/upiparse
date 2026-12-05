# Evaluation Results: UPIParse Clean-v1 (1,702 rows, 1 iter)

Test set size: 400

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| JSON Schema Validity | 88.8% |  |
| Record Exact Match | 13.2% | [9.8%, 16.5%] |
| Result-Class Macro-F1 | 40.6% | [36.6%, 44.4%] |
| Abstention Precision | — |  |
| Abstention Coverage | 0.0% |  |
| Wrong-but-Confident Rate | 56.8% | [51.3%, 62.3%] |

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 57.4% |
| amount | 93.9% |
| currency | 98.0% |
| channel | 71.3% |
| account_last4 | 46.3% |
| date | 91.4% |
| reference_id | 98.8% |
| balance_after | 92.6% |
| counterparty | 84.0% |

## By Language

| Language | Count | Record Exact Match |
|----------|-------|--------------------|
| en | 255 | 9.0% |
| hi | 76 | 27.6% |
| hinglish | 69 | 13.0% |

## Seen vs Unseen Template Families

| Slice | Count | Record Exact Match |
|-------|-------|--------------------|
| seen | 293 | 14.0% |
| unseen | 107 | 11.2% |

## Gold vs Template-Synthetic Subset

| Subset | Count | Record Exact Match |
|--------|-------|--------------------|
| gold | 100 | 8.0% |
| template_synthetic | 300 | 15.0% |
