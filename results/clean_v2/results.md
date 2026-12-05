# Evaluation Results: UPIParse Clean-v2 (1,702 rows, 3ep)

Test set size: 400

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| JSON Schema Validity | 93.8% |  |
| Record Exact Match | 72.2% | [68.0%, 76.5%] |
| Result-Class Macro-F1 | 82.5% | [78.4%, 86.8%] |
| Abstention Precision | 55.1% |  |
| Abstention Coverage | 86.0% |  |
| Wrong-but-Confident Rate | 20.3% | [14.9%, 25.8%] |

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 79.7% |
| amount | 100.0% |
| currency | 100.0% |
| channel | 92.6% |
| account_last4 | 98.5% |
| date | 99.5% |
| reference_id | 98.5% |
| balance_after | 98.0% |
| counterparty | 98.0% |

## By Language

| Language | Count | Record Exact Match |
|----------|-------|--------------------|
| en | 255 | 72.5% |
| hi | 76 | 78.9% |
| hinglish | 69 | 63.8% |

## Seen vs Unseen Template Families

| Slice | Count | Record Exact Match |
|-------|-------|--------------------|
| seen | 293 | 79.2% |
| unseen | 107 | 53.3% |

## Gold vs Template-Synthetic Subset

| Subset | Count | Record Exact Match |
|--------|-------|--------------------|
| gold | 100 | 75.0% |
| template_synthetic | 300 | 71.3% |
