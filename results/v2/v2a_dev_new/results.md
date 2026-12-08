# Evaluation Results: UPIParse v2a (dev_new n=521)

Test set size: 521

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 98.8% |  |
| Constrained/Final JSON Schema Validity | 98.8% |  |
| Record Exact Match | 56.4% | [52.0%, 61.0%] |
| Result-Class Macro-F1 | 89.1% | [85.0%, 92.3%] |
| Abstention Precision | 83.9% |  |
| Abstention Coverage | 90.4% |  |
| Critical-Field Wrong-but-Confident (% of parsed) | 12.2% | [8.9%, 15.3%] |
| Critical-Field Wrong-but-Confident (% of all) | 9.2% | [6.7%, 11.5%] |
| Any-Field Error Rate (% of parsed) | 54.3% | [49.4%, 59.4%] |

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 92.8% |
| amount | 98.9% |
| currency | 98.9% |
| channel | 65.7% |
| account_last4 | 95.4% |
| date | 95.2% |
| reference_id | 97.6% |
| balance_after | 93.6% |
| counterparty | 80.7% |

## By Language

| Language | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| en | 435 | 56.8% |  |
| hi | 86 | 54.7% |  |

## Seen vs Unseen Template Families

| Slice | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| seen | 521 | 56.4% |  |

## By Result Class

| Class | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| not_transaction | 89 | 75.3% |  |
| parsed | 380 | 47.4% |  |
| uncertain | 52 | 90.4% |  |

## By Transaction Type (Gold)

| txn_type | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| balance_alert | 24 | 66.7% | unreliable (n<30) |
| credit | 49 | 77.6% |  |
| debit | 125 | 40.0% |  |
| failed | 82 | 52.4% |  |
| mandate | 40 | 0.0% |  |
| none | 141 | 80.9% |  |
| refund | 60 | 55.0% |  |

## Gold vs Template-Synthetic Subset

| Subset | n | Record Exact Match | Note |
|--------|---|--------------------|------|
| template_synthetic | 521 | 56.4% |  |
