# Evaluation Results: Regex (Strong) on Dev

Test set size: 300

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 100.0% |  |
| Constrained/Final JSON Schema Validity | 100.0% |  |
| Record Exact Match | 40.7% | [35.0%, 46.3%] |
| Result-Class Macro-F1 | 59.0% | [52.9%, 64.9%] |
| Abstention Precision | 35.8% |  |
| Abstention Coverage | 78.0% |  |
| Wrong-but-Confident Rate (% of parsed) | 33.8% | [26.5%, 41.3%] |
| Wrong-but-Confident Rate (% of all) | 17.0% | [13.0%, 21.3%] |

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 86.2% |
| amount | 88.8% |
| currency | 100.0% |
| channel | 82.8% |
| account_last4 | 80.2% |
| date | 83.6% |
| reference_id | 84.5% |
| balance_after | 86.2% |
| counterparty | 59.5% |

## By Language

| Language | Count | Record Exact Match |
|----------|-------|--------------------|
| en | 221 | 48.4% |
| hi | 55 | 20.0% |
| hinglish | 24 | 16.7% |

## Seen vs Unseen Template Families

| Slice | Count | Record Exact Match |
|-------|-------|--------------------|
| seen | 266 | 44.4% |
| unseen | 34 | 11.8% |

## By Result Class

| Class | Count | Record Exact Match |
|-------|-------|--------------------|
| not_transaction | 94 | 37.2% |
| parsed | 156 | 30.8% |
| uncertain | 50 | 78.0% |

## By Transaction Type (Gold)

| txn_type | Count | Record Exact Match |
|----------|-------|--------------------|
| credit | 58 | 37.9% |
| debit | 85 | 29.4% |
| mandate | 6 | 0.0% |
| none | 145 | 51.0% |
| refund | 6 | 16.7% |

## Gold vs Template-Synthetic Subset

| Subset | Count | Record Exact Match |
|--------|-------|--------------------|
| template_synthetic | 300 | 40.7% |
