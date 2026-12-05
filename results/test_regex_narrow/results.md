# Evaluation Results: Regex Baseline (Narrow)

Test set size: 400

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 100.0% |  |
| Constrained/Final JSON Schema Validity | 100.0% |  |
| Record Exact Match | 18.2% | [14.5%, 22.0%] |
| Result-Class Macro-F1 | 41.4% | [36.1%, 46.7%] |
| Abstention Precision | 19.1% |  |
| Abstention Coverage | 96.0% |  |
| Critical-Field Wrong-but-Confident (% of parsed) | 15.3% | [10.0%, 21.6%] |
| Critical-Field Wrong-but-Confident (% of all) | 5.0% | [3.2%, 7.2%] |
| Any-Field Error Rate (% of parsed) | 94.7% | [90.4%, 98.3%] |

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 94.1% |
| amount | 99.2% |
| currency | 100.0% |
| channel | 96.6% |
| account_last4 | 92.4% |
| date | 89.0% |
| reference_id | 97.5% |
| balance_after | 95.8% |
| counterparty | 9.3% |

## By Language

| Language | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| en | 255 | 20.8% |  |
| hi | 76 | 11.8% |  |
| hinglish | 69 | 15.9% |  |

## Seen vs Unseen Template Families

| Slice | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| seen | 293 | 24.6% |  |
| unseen | 107 | 0.9% |  |

## By Result Class

| Class | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| not_transaction | 100 | 18.0% |  |
| parsed | 250 | 2.8% |  |
| uncertain | 50 | 96.0% |  |

## By Transaction Type (Gold)

| txn_type | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| balance_alert | 22 | 0.0% | unreliable (n<30) |
| credit | 42 | 4.8% |  |
| debit | 99 | 4.0% |  |
| failed | 36 | 0.0% |  |
| mandate | 24 | 4.2% | unreliable (n<30) |
| none | 150 | 44.0% |  |
| refund | 27 | 0.0% | unreliable (n<30) |

## Gold vs Template-Synthetic Subset

| Subset | n | Record Exact Match | Note |
|--------|---|--------------------|------|
| gold | 100 | 53.0% |  |
| template_synthetic | 300 | 6.7% |  |
