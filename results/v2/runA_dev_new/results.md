# Evaluation Results: Run A (dev_new n=521)

Test set size: 521

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 99.4% |  |
| Constrained/Final JSON Schema Validity | 99.4% |  |
| Record Exact Match | 51.2% | [47.0%, 55.7%] |
| Result-Class Macro-F1 | 90.2% | [86.4%, 93.3%] |
| Abstention Precision | 92.0% |  |
| Abstention Coverage | 88.5% |  |
| Critical-Field Wrong-but-Confident (% of parsed) | 17.5% | [14.0%, 21.2%] |
| Critical-Field Wrong-but-Confident (% of all) | 13.4% | [10.6%, 16.5%] |
| Any-Field Error Rate (% of parsed) | 61.6% | [56.7%, 66.7%] |

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 88.3% |
| amount | 98.4% |
| currency | 99.5% |
| channel | 55.5% |
| account_last4 | 83.7% |
| date | 93.6% |
| reference_id | 97.9% |
| balance_after | 93.6% |
| counterparty | 81.9% |

## By Language

| Language | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| en | 435 | 53.3% |  |
| hi | 86 | 40.7% |  |

## Seen vs Unseen Template Families

| Slice | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| seen | 521 | 51.2% |  |

## By Result Class

| Class | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| not_transaction | 89 | 75.3% |  |
| parsed | 380 | 40.5% |  |
| uncertain | 52 | 88.5% |  |

## By Transaction Type (Gold)

| txn_type | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| balance_alert | 24 | 50.0% | unreliable (n<30) |
| credit | 49 | 81.6% |  |
| debit | 125 | 36.0% |  |
| failed | 82 | 40.2% |  |
| mandate | 40 | 0.0% |  |
| none | 141 | 80.1% |  |
| refund | 60 | 40.0% |  |

## Gold vs Template-Synthetic Subset

| Subset | n | Record Exact Match | Note |
|--------|---|--------------------|------|
| template_synthetic | 521 | 51.2% |  |
