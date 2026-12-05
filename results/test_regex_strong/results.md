# Evaluation Results: Regex Baseline (Strong)

Test set size: 400

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 100.0% |  |
| Constrained/Final JSON Schema Validity | 100.0% |  |
| Record Exact Match | 68.0% | [63.0%, 72.8%] |
| Result-Class Macro-F1 | 76.4% | [71.2%, 81.1%] |
| Abstention Precision | 46.5% |  |
| Abstention Coverage | 92.0% |  |
| Critical-Field Wrong-but-Confident (% of parsed) | 5.4% | [2.8%, 8.2%] |
| Critical-Field Wrong-but-Confident (% of all) | 3.2% | [1.8%, 5.0%] |
| Any-Field Error Rate (% of parsed) | 30.4% | [24.8%, 36.5%] |

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 98.3% |
| amount | 100.0% |
| currency | 100.0% |
| channel | 98.3% |
| account_last4 | 100.0% |
| date | 100.0% |
| reference_id | 98.7% |
| balance_after | 99.1% |
| counterparty | 77.5% |

## By Language

| Language | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| en | 255 | 76.5% |  |
| hi | 76 | 56.6% |  |
| hinglish | 69 | 49.3% |  |

## Seen vs Unseen Template Families

| Slice | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| seen | 293 | 71.3% |  |
| unseen | 107 | 58.9% |  |

## By Result Class

| Class | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| not_transaction | 100 | 59.0% |  |
| parsed | 250 | 66.8% |  |
| uncertain | 50 | 92.0% |  |

## By Transaction Type (Gold)

| txn_type | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| balance_alert | 22 | 86.4% | unreliable (n<30) |
| credit | 42 | 61.9% |  |
| debit | 99 | 71.7% |  |
| failed | 36 | 63.9% |  |
| mandate | 24 | 70.8% | unreliable (n<30) |
| none | 150 | 70.0% |  |
| refund | 27 | 40.7% | unreliable (n<30) |

## Gold vs Template-Synthetic Subset

| Subset | n | Record Exact Match | Note |
|--------|---|--------------------|------|
| gold | 100 | 74.0% |  |
| template_synthetic | 300 | 66.0% |  |
