# Evaluation Results: dev_lc_25pct vs Untuned

Test set size: 300

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 99.7% |  |
| Constrained/Final JSON Schema Validity | 99.7% |  |
| Record Exact Match | 61.3% | [56.0%, 66.7%] |
| Result-Class Macro-F1 | 81.4% | [75.5%, 86.6%] |
| Abstention Precision | 80.6% |  |
| Abstention Coverage | 59.2% |  |
| Wrong-but-Confident Rate (% of parsed) | 13.5% | [9.0%, 18.5%] |
| Wrong-but-Confident Rate (% of all) | 8.7% | [5.7%, 11.7%] |

## Paired Comparison vs Baseline

- **EM Delta:** +1.3% (95% paired bootstrap CI [-4.0%, +6.7%])
- **Discordant pairs (wins / losses):** 31 / 27
- **McNemar exact two-sided p-value:** 0.694

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 95.4% |
| amount | 100.0% |
| currency | 100.0% |
| channel | 97.1% |
| account_last4 | 90.8% |
| date | 82.8% |
| reference_id | 94.8% |
| balance_after | 97.1% |
| counterparty | 77.6% |

## By Language

| Language | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| en | 221 | 58.8% |  |
| hi | 55 | 60.0% |  |
| hinglish | 24 | 87.5% | unreliable (n<30) |

## Seen vs Unseen Template Families

| Slice | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| seen | 266 | 59.0% |  |
| unseen | 34 | 79.4% |  |

## By Result Class

| Class | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| not_transaction | 73 | 80.8% |  |
| parsed | 178 | 53.9% |  |
| uncertain | 49 | 59.2% |  |

## By Transaction Type (Gold)

| txn_type | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| balance_alert | 1 | 0.0% | unreliable (n<30) |
| credit | 59 | 69.5% |  |
| debit | 90 | 54.4% |  |
| failed | 9 | 22.2% | unreliable (n<30) |
| mandate | 7 | 14.3% | unreliable (n<30) |
| none | 122 | 72.1% |  |
| refund | 12 | 25.0% | unreliable (n<30) |

## Gold vs Template-Synthetic Subset

| Subset | n | Record Exact Match | Note |
|--------|---|--------------------|------|
| template_synthetic | 300 | 61.3% |  |
