# Evaluation Results: v4-fixed s202 (dev)

Test set size: 300

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 99.7% |  |
| Constrained/Final JSON Schema Validity | 99.7% |  |
| Record Exact Match | 70.7% | [66.0%, 75.7%] |
| Result-Class Macro-F1 | 87.6% | [82.7%, 91.9%] |
| Abstention Precision | 77.8% |  |
| Abstention Coverage | 85.7% |  |
| Wrong-but-Confident Rate (% of parsed) | 10.7% | [6.7%, 15.4%] |
| Wrong-but-Confident Rate (% of all) | 6.7% | [4.0%, 9.7%] |

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 96.5% |
| amount | 100.0% |
| currency | 100.0% |
| channel | 99.4% |
| account_last4 | 94.2% |
| date | 87.3% |
| reference_id | 97.7% |
| balance_after | 97.1% |
| counterparty | 86.7% |

## By Language

| Language | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| en | 221 | 71.0% |  |
| hi | 55 | 60.0% |  |
| hinglish | 24 | 91.7% | unreliable (n<30) |

## Seen vs Unseen Template Families

| Slice | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| seen | 266 | 69.5% |  |
| unseen | 34 | 79.4% |  |

## By Result Class

| Class | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| not_transaction | 73 | 78.1% |  |
| parsed | 178 | 63.5% |  |
| uncertain | 49 | 85.7% |  |

## By Transaction Type (Gold)

| txn_type | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| balance_alert | 1 | 0.0% | unreliable (n<30) |
| credit | 59 | 71.2% |  |
| debit | 90 | 65.6% |  |
| failed | 9 | 11.1% | unreliable (n<30) |
| mandate | 7 | 57.1% | unreliable (n<30) |
| none | 122 | 81.1% |  |
| refund | 12 | 58.3% | unreliable (n<30) |

## Gold vs Template-Synthetic Subset

| Subset | n | Record Exact Match | Note |
|--------|---|--------------------|------|
| template_synthetic | 300 | 70.7% |  |
