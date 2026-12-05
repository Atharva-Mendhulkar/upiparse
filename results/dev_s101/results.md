# Evaluation Results: v4-fixed s101 (dev)

Test set size: 300

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 99.3% |  |
| Constrained/Final JSON Schema Validity | 99.3% |  |
| Record Exact Match | 72.7% | [67.7%, 77.3%] |
| Result-Class Macro-F1 | 88.9% | [84.3%, 92.7%] |
| Abstention Precision | 80.8% |  |
| Abstention Coverage | 85.7% |  |
| Wrong-but-Confident Rate (% of parsed) | 11.3% | [7.0%, 16.2%] |
| Wrong-but-Confident Rate (% of all) | 7.0% | [4.3%, 10.0%] |

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 95.9% |
| amount | 99.4% |
| currency | 100.0% |
| channel | 97.1% |
| account_last4 | 95.3% |
| date | 89.0% |
| reference_id | 98.3% |
| balance_after | 96.5% |
| counterparty | 86.6% |

## By Language

| Language | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| en | 221 | 73.3% |  |
| hi | 55 | 63.6% |  |
| hinglish | 24 | 87.5% | unreliable (n<30) |

## Seen vs Unseen Template Families

| Slice | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| seen | 266 | 72.2% |  |
| unseen | 34 | 76.5% |  |

## By Result Class

| Class | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| not_transaction | 73 | 82.2% |  |
| parsed | 178 | 65.2% |  |
| uncertain | 49 | 85.7% |  |

## By Transaction Type (Gold)

| txn_type | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| balance_alert | 1 | 0.0% | unreliable (n<30) |
| credit | 59 | 71.2% |  |
| debit | 90 | 66.7% |  |
| failed | 9 | 22.2% | unreliable (n<30) |
| mandate | 7 | 71.4% | unreliable (n<30) |
| none | 122 | 83.6% |  |
| refund | 12 | 58.3% | unreliable (n<30) |

## Gold vs Template-Synthetic Subset

| Subset | n | Record Exact Match | Note |
|--------|---|--------------------|------|
| template_synthetic | 300 | 72.7% |  |
