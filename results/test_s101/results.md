# Evaluation Results: v4-fixed s101 (test)

Test set size: 400

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 100.0% |  |
| Constrained/Final JSON Schema Validity | 100.0% |  |
| Record Exact Match | 82.2% | [78.8%, 86.0%] |
| Result-Class Macro-F1 | 90.8% | [87.2%, 94.1%] |
| Abstention Precision | 69.0% |  |
| Abstention Coverage | 98.0% |  |
| Critical-Field Wrong-but-Confident (% of parsed) | 9.2% | [5.7%, 13.1%] |
| Critical-Field Wrong-but-Confident (% of all) | 5.2% | [3.2%, 7.5%] |
| Any-Field Error Rate (% of parsed) | 19.7% | [14.4%, 24.9%] |

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 91.2% |
| amount | 98.2% |
| currency | 99.6% |
| channel | 93.0% |
| account_last4 | 97.8% |
| date | 100.0% |
| reference_id | 99.1% |
| balance_after | 97.4% |
| counterparty | 98.2% |

## By Language

| Language | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| en | 255 | 82.7% |  |
| hi | 76 | 85.5% |  |
| hinglish | 69 | 76.8% |  |

## Seen vs Unseen Template Families

| Slice | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| seen | 293 | 88.1% |  |
| unseen | 107 | 66.4% |  |

## By Result Class

| Class | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| not_transaction | 100 | 97.0% |  |
| parsed | 250 | 73.2% |  |
| uncertain | 50 | 98.0% |  |

## By Transaction Type (Gold)

| txn_type | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| balance_alert | 22 | 90.9% | unreliable (n<30) |
| credit | 42 | 71.4% |  |
| debit | 99 | 67.7% |  |
| failed | 36 | 86.1% |  |
| mandate | 24 | 50.0% | unreliable (n<30) |
| none | 150 | 97.3% |  |
| refund | 27 | 85.2% | unreliable (n<30) |

## Gold vs Template-Synthetic Subset

| Subset | n | Record Exact Match | Note |
|--------|---|--------------------|------|
| gold | 100 | 90.0% |  |
| template_synthetic | 300 | 79.7% |  |
