# Evaluation Results: UPIParse v2b (dev_new n=521)

Test set size: 521

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 99.4% |  |
| Constrained/Final JSON Schema Validity | 99.4% |  |
| Record Exact Match | 70.4% | [66.4%, 74.3%] |
| Result-Class Macro-F1 | 95.3% | [92.9%, 97.3%] |
| Abstention Precision | 94.2% |  |
| Abstention Coverage | 94.2% |  |
| Critical-Field Wrong-but-Confident (% of parsed) | 6.5% | [4.2%, 9.0%] |
| Critical-Field Wrong-but-Confident (% of all) | 4.8% | [3.1%, 6.7%] |
| Any-Field Error Rate (% of parsed) | 38.4% | [33.5%, 43.2%] |

## Paired Comparison vs Baseline

- **EM Delta:** +14.0% (95% paired bootstrap CI [+10.6%, +17.1%])
- **Discordant pairs (wins / losses):** 81 / 8
- **McNemar exact two-sided p-value:** 2.525e-16

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 96.0% |
| amount | 99.5% |
| currency | 99.2% |
| channel | 87.5% |
| account_last4 | 97.9% |
| date | 96.0% |
| reference_id | 97.9% |
| balance_after | 98.4% |
| counterparty | 83.7% |

## By Language

| Language | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| en | 435 | 71.0% |  |
| hi | 86 | 67.4% |  |

## Seen vs Unseen Template Families

| Slice | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| seen | 521 | 70.4% |  |

## By Result Class

| Class | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| not_transaction | 89 | 91.0% |  |
| parsed | 380 | 62.4% |  |
| uncertain | 52 | 94.2% |  |

## By Transaction Type (Gold)

| txn_type | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| balance_alert | 24 | 75.0% | unreliable (n<30) |
| credit | 49 | 87.8% |  |
| debit | 125 | 69.6% |  |
| failed | 82 | 59.8% |  |
| mandate | 40 | 7.5% |  |
| none | 141 | 92.2% |  |
| refund | 60 | 61.7% |  |

## Gold vs Template-Synthetic Subset

| Subset | n | Record Exact Match | Note |
|--------|---|--------------------|------|
| template_synthetic | 521 | 70.4% |  |
