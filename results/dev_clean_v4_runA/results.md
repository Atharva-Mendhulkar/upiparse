# Evaluation Results: dev_clean_v4_runA vs Untuned

Test set size: 300

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 100.0% |  |
| Constrained/Final JSON Schema Validity | 100.0% |  |
| Record Exact Match | 63.7% | [58.3%, 69.0%] |
| Result-Class Macro-F1 | 87.1% | [82.1%, 91.6%] |
| Abstention Precision | 77.4% |  |
| Abstention Coverage | 83.7% |  |
| Wrong-but-Confident Rate (% of parsed) | 10.1% | [5.9%, 14.6%] |
| Wrong-but-Confident Rate (% of all) | 6.3% | [3.7%, 9.3%] |

## Paired Comparison vs Baseline

- **EM Delta:** +3.7% (95% paired bootstrap CI [-2.3%, +9.3%])
- **Discordant pairs (wins / losses):** 46 / 35
- **McNemar exact two-sided p-value:** 0.2664

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 97.7% |
| amount | 100.0% |
| currency | 100.0% |
| channel | 96.0% |
| account_last4 | 96.0% |
| date | 71.7% |
| reference_id | 98.8% |
| balance_after | 95.4% |
| counterparty | 86.1% |

## By Language

| Language | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| en | 221 | 70.1% |  |
| hi | 55 | 56.4% |  |
| hinglish | 24 | 20.8% | unreliable (n<30) |

## Seen vs Unseen Template Families

| Slice | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| seen | 266 | 68.0% |  |
| unseen | 34 | 29.4% |  |

## By Result Class

| Class | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| not_transaction | 73 | 78.1% |  |
| parsed | 178 | 52.2% |  |
| uncertain | 49 | 83.7% |  |

## By Transaction Type (Gold)

| txn_type | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| balance_alert | 1 | 0.0% | unreliable (n<30) |
| credit | 59 | 64.4% |  |
| debit | 90 | 47.8% |  |
| failed | 9 | 33.3% | unreliable (n<30) |
| mandate | 7 | 28.6% | unreliable (n<30) |
| none | 122 | 80.3% |  |
| refund | 12 | 58.3% | unreliable (n<30) |

## Gold vs Template-Synthetic Subset

| Subset | n | Record Exact Match | Note |
|--------|---|--------------------|------|
| template_synthetic | 300 | 63.7% |  |
