# Evaluation Results: v4-fixed s202 (test)

Test set size: 400

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 100.0% |  |
| Constrained/Final JSON Schema Validity | 100.0% |  |
| Record Exact Match | 81.8% | [78.2%, 85.2%] |
| Result-Class Macro-F1 | 90.3% | [86.8%, 93.7%] |
| Abstention Precision | 69.0% |  |
| Abstention Coverage | 98.0% |  |
| Critical-Field Wrong-but-Confident (% of parsed) | 10.1% | [6.5%, 13.9%] |
| Critical-Field Wrong-but-Confident (% of all) | 5.8% | [3.8%, 8.0%] |
| Any-Field Error Rate (% of parsed) | 19.7% | [14.4%, 25.0%] |

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 89.9% |
| amount | 98.7% |
| currency | 100.0% |
| channel | 93.4% |
| account_last4 | 99.1% |
| date | 99.6% |
| reference_id | 99.6% |
| balance_after | 96.5% |
| counterparty | 98.7% |

## By Language

| Language | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| en | 255 | 83.9% |  |
| hi | 76 | 84.2% |  |
| hinglish | 69 | 71.0% |  |

## Seen vs Unseen Template Families

| Slice | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| seen | 293 | 87.4% |  |
| unseen | 107 | 66.4% |  |

## By Result Class

| Class | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| not_transaction | 100 | 95.0% |  |
| parsed | 250 | 73.2% |  |
| uncertain | 50 | 98.0% |  |

## By Transaction Type (Gold)

| txn_type | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| balance_alert | 22 | 90.9% | unreliable (n<30) |
| credit | 42 | 66.7% |  |
| debit | 99 | 72.7% |  |
| failed | 36 | 83.3% |  |
| mandate | 24 | 54.2% | unreliable (n<30) |
| none | 150 | 96.0% |  |
| refund | 27 | 74.1% | unreliable (n<30) |

## Gold vs Template-Synthetic Subset

| Subset | n | Record Exact Match | Note |
|--------|---|--------------------|------|
| gold | 100 | 89.0% |  |
| template_synthetic | 300 | 79.3% |  |
