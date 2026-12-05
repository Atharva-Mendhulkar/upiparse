# Evaluation Results: dev_clean_v3 vs Untuned

Test set size: 300

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 100.0% |  |
| Constrained/Final JSON Schema Validity | 100.0% |  |
| Record Exact Match | 66.7% | [61.7%, 71.7%] |
| Result-Class Macro-F1 | 82.9% | [77.3%, 87.9%] |
| Abstention Precision | 77.3% |  |
| Abstention Coverage | 69.4% |  |
| Wrong-but-Confident Rate (% of parsed) | 11.6% | [7.1%, 16.3%] |
| Wrong-but-Confident Rate (% of all) | 7.3% | [4.3%, 10.3%] |

## Paired Comparison vs Baseline

- **EM Delta:** +6.7% (95% paired bootstrap CI [+1.3%, +12.0%])
- **Discordant pairs (wins / losses):** 41 / 21
- **McNemar exact two-sided p-value:** 0.01513

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 97.7% |
| amount | 100.0% |
| currency | 100.0% |
| channel | 97.1% |
| account_last4 | 94.2% |
| date | 83.1% |
| reference_id | 98.8% |
| balance_after | 96.5% |
| counterparty | 84.9% |

## By Language

| Language | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| en | 221 | 66.1% |  |
| hi | 55 | 60.0% |  |
| hinglish | 24 | 87.5% | unreliable (n<30) |

## Seen vs Unseen Template Families

| Slice | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| seen | 266 | 65.4% |  |
| unseen | 34 | 76.5% |  |

## By Result Class

| Class | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| not_transaction | 73 | 78.1% |  |
| parsed | 178 | 61.2% |  |
| uncertain | 49 | 69.4% |  |

## By Transaction Type (Gold)

| txn_type | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| balance_alert | 1 | 0.0% | unreliable (n<30) |
| credit | 59 | 72.9% |  |
| debit | 90 | 63.3% |  |
| failed | 9 | 22.2% | unreliable (n<30) |
| mandate | 7 | 42.9% | unreliable (n<30) |
| none | 122 | 74.6% |  |
| refund | 12 | 33.3% | unreliable (n<30) |

## Gold vs Template-Synthetic Subset

| Subset | n | Record Exact Match | Note |
|--------|---|--------------------|------|
| template_synthetic | 300 | 66.7% |  |
