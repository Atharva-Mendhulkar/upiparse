# Evaluation Results: UPIParse v4-fixed Run B (constrained) on Dev

Test set size: 300

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 100.0% |  |
| Constrained/Final JSON Schema Validity | 100.0% |  |
| Record Exact Match | 70.0% | [65.0%, 75.3%] |
| Result-Class Macro-F1 | 86.2% | [81.1%, 90.4%] |
| Abstention Precision | 73.2% |  |
| Abstention Coverage | 83.7% |  |
| Wrong-but-Confident Rate (% of parsed) | 10.9% | [6.5%, 15.8%] |
| Wrong-but-Confident Rate (% of all) | 6.7% | [4.0%, 9.7%] |

## Paired Comparison vs Baseline

- **EM Delta:** +10.0% (95% paired bootstrap CI [+4.7%, +15.0%])
- **Discordant pairs (wins / losses):** 47 / 17
- **McNemar exact two-sided p-value:** 0.0002269

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 97.0% |
| amount | 100.0% |
| currency | 100.0% |
| channel | 97.0% |
| account_last4 | 92.9% |
| date | 89.3% |
| reference_id | 98.8% |
| balance_after | 96.4% |
| counterparty | 87.0% |

## By Language

| Language | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| en | 221 | 69.2% |  |
| hi | 55 | 63.6% |  |
| hinglish | 24 | 91.7% | unreliable (n<30) |

## Seen vs Unseen Template Families

| Slice | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| seen | 266 | 68.8% |  |
| unseen | 34 | 79.4% |  |

## By Result Class

| Class | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| not_transaction | 73 | 79.5% |  |
| parsed | 178 | 62.4% |  |
| uncertain | 49 | 83.7% |  |

## By Transaction Type (Gold)

| txn_type | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| balance_alert | 1 | 0.0% | unreliable (n<30) |
| credit | 59 | 71.2% |  |
| debit | 90 | 66.7% |  |
| failed | 9 | 11.1% | unreliable (n<30) |
| mandate | 7 | 14.3% | unreliable (n<30) |
| none | 122 | 81.1% |  |
| refund | 12 | 58.3% | unreliable (n<30) |

## Gold vs Template-Synthetic Subset

| Subset | n | Record Exact Match | Note |
|--------|---|--------------------|------|
| template_synthetic | 300 | 70.0% |  |
