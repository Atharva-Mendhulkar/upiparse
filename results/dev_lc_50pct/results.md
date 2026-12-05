# Evaluation Results: dev_lc_50pct vs Untuned

Test set size: 300

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 100.0% |  |
| Constrained/Final JSON Schema Validity | 100.0% |  |
| Record Exact Match | 68.0% | [63.3%, 73.3%] |
| Result-Class Macro-F1 | 85.2% | [79.8%, 89.9%] |
| Abstention Precision | 79.5% |  |
| Abstention Coverage | 71.4% |  |
| Wrong-but-Confident Rate (% of parsed) | 11.6% | [7.2%, 16.5%] |
| Wrong-but-Confident Rate (% of all) | 7.3% | [4.7%, 10.3%] |

## Paired Comparison vs Baseline

- **EM Delta:** +8.0% (95% paired bootstrap CI [+3.0%, +13.3%])
- **Discordant pairs (wins / losses):** 44 / 20
- **McNemar exact two-sided p-value:** 0.00369

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 97.1% |
| amount | 99.4% |
| currency | 100.0% |
| channel | 96.5% |
| account_last4 | 96.0% |
| date | 85.0% |
| reference_id | 98.8% |
| balance_after | 96.0% |
| counterparty | 81.5% |

## By Language

| Language | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| en | 221 | 66.1% |  |
| hi | 55 | 69.1% |  |
| hinglish | 24 | 83.3% | unreliable (n<30) |

## Seen vs Unseen Template Families

| Slice | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| seen | 266 | 66.9% |  |
| unseen | 34 | 76.5% |  |

## By Result Class

| Class | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| not_transaction | 73 | 82.2% |  |
| parsed | 178 | 61.2% |  |
| uncertain | 49 | 71.4% |  |

## By Transaction Type (Gold)

| txn_type | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| balance_alert | 1 | 0.0% | unreliable (n<30) |
| credit | 59 | 78.0% |  |
| debit | 90 | 58.9% |  |
| failed | 9 | 33.3% | unreliable (n<30) |
| mandate | 7 | 42.9% | unreliable (n<30) |
| none | 122 | 77.9% |  |
| refund | 12 | 33.3% | unreliable (n<30) |

## Gold vs Template-Synthetic Subset

| Subset | n | Record Exact Match | Note |
|--------|---|--------------------|------|
| template_synthetic | 300 | 68.0% |  |
