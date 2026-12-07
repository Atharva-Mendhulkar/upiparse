# Evaluation Results: UPIParse v2a (vs Section 8 corrected dev_v2+dev2_v2)

Test set size: 362

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 100.0% |  |
| Constrained/Final JSON Schema Validity | 100.0% |  |
| Record Exact Match | 82.3% | [78.5%, 86.2%] |
| Result-Class Macro-F1 | 91.2% | [87.3%, 94.5%] |
| Abstention Precision | 79.4% |  |
| Abstention Coverage | 92.6% |  |
| Critical-Field Wrong-but-Confident (% of parsed) | 5.8% | [3.0%, 9.1%] |
| Critical-Field Wrong-but-Confident (% of all) | 3.6% | [1.9%, 5.5%] |
| Any-Field Error Rate (% of parsed) | 21.8% | [16.7%, 27.0%] |

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 98.1% |
| amount | 99.5% |
| currency | 100.0% |
| channel | 96.8% |
| account_last4 | 99.1% |
| date | 96.3% |
| reference_id | 98.1% |
| balance_after | 96.8% |
| counterparty | 90.7% |

## By Language

| Language | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| en | 221 | 82.4% |  |
| hi | 55 | 67.3% |  |
| hinglish | 24 | 91.7% | unreliable (n<30) |
| unknown | 62 | 91.9% |  |

## Seen vs Unseen Template Families

| Slice | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| seen | 328 | 81.7% |  |
| unseen | 34 | 88.2% |  |

## By Result Class

| Class | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| not_transaction | 82 | 87.8% |  |
| parsed | 226 | 77.9% |  |
| uncertain | 54 | 92.6% |  |

## By Transaction Type (Gold)

| txn_type | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| balance_alert | 1 | 0.0% | unreliable (n<30) |
| credit | 68 | 82.4% |  |
| debit | 117 | 82.1% |  |
| failed | 17 | 41.2% | unreliable (n<30) |
| mandate | 7 | 71.4% | unreliable (n<30) |
| none | 137 | 89.1% |  |
| refund | 15 | 80.0% | unreliable (n<30) |

## Gold vs Template-Synthetic Subset

| Subset | n | Record Exact Match | Note |
|--------|---|--------------------|------|
| template_synthetic | 362 | 82.3% |  |
