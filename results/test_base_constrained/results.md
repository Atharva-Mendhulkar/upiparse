# Evaluation Results: Untuned Qwen/Qwen3.5-2B (4-shot, enum-constrained)

Test set size: 400

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 86.2% |  |
| Constrained/Final JSON Schema Validity | 86.2% |  |
| Record Exact Match | 54.0% | [48.8%, 59.0%] |
| Result-Class Macro-F1 | 73.6% | [67.8%, 79.2%] |
| Abstention Precision | 95.2% |  |
| Abstention Coverage | 40.0% |  |
| Critical-Field Wrong-but-Confident (% of parsed) | 13.7% | [9.2%, 18.6%] |
| Critical-Field Wrong-but-Confident (% of all) | 8.0% | [5.2%, 11.0%] |
| Any-Field Error Rate (% of parsed) | 48.7% | [42.4%, 55.3%] |

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 91.0% |
| amount | 95.9% |
| currency | 98.2% |
| channel | 89.2% |
| account_last4 | 88.3% |
| date | 98.2% |
| reference_id | 100.0% |
| balance_after | 91.0% |
| counterparty | 93.2% |

## By Language

| Language | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| en | 255 | 51.0% |  |
| hi | 76 | 61.8% |  |
| hinglish | 69 | 56.5% |  |

## Seen vs Unseen Template Families

| Slice | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| seen | 293 | 52.2% |  |
| unseen | 107 | 58.9% |  |

## By Result Class

| Class | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| not_transaction | 100 | 76.0% |  |
| parsed | 250 | 48.0% |  |
| uncertain | 50 | 40.0% |  |

## By Transaction Type (Gold)

| txn_type | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| balance_alert | 22 | 36.4% | unreliable (n<30) |
| credit | 42 | 76.2% |  |
| debit | 99 | 60.6% |  |
| failed | 36 | 38.9% |  |
| mandate | 24 | 20.8% | unreliable (n<30) |
| none | 150 | 64.0% |  |
| refund | 27 | 3.7% | unreliable (n<30) |

## Gold vs Template-Synthetic Subset

| Subset | n | Record Exact Match | Note |
|--------|---|--------------------|------|
| gold | 100 | 43.0% |  |
| template_synthetic | 300 | 57.7% |  |
