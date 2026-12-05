# Evaluation Results: UPIParse v4-fixed Run A (constrained) on Dev

Test set size: 300

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 99.7% |  |
| Constrained/Final JSON Schema Validity | 99.7% |  |
| Record Exact Match | 72.7% | [67.7%, 77.7%] |
| Result-Class Macro-F1 | 87.8% | [82.8%, 92.0%] |
| Abstention Precision | 78.2% |  |
| Abstention Coverage | 87.8% |  |
| Wrong-but-Confident Rate (% of parsed) | 11.2% | [7.0%, 15.9%] |
| Wrong-but-Confident Rate (% of all) | 7.0% | [4.3%, 10.0%] |

## Paired Comparison vs Baseline

- **EM Delta:** +12.7% (95% paired bootstrap CI [+7.3%, +17.7%])
- **Discordant pairs (wins / losses):** 53 / 15
- **McNemar exact two-sided p-value:** 4.116e-06

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 96.5% |
| amount | 100.0% |
| currency | 100.0% |
| channel | 98.3% |
| account_last4 | 94.2% |
| date | 89.0% |
| reference_id | 98.8% |
| balance_after | 97.1% |
| counterparty | 87.3% |

## By Language

| Language | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| en | 221 | 72.9% |  |
| hi | 55 | 63.6% |  |
| hinglish | 24 | 91.7% | unreliable (n<30) |

## Seen vs Unseen Template Families

| Slice | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| seen | 266 | 71.4% |  |
| unseen | 34 | 82.4% |  |

## By Result Class

| Class | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| not_transaction | 73 | 76.7% |  |
| parsed | 178 | 66.9% |  |
| uncertain | 49 | 87.8% |  |

## By Transaction Type (Gold)

| txn_type | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| balance_alert | 1 | 0.0% | unreliable (n<30) |
| credit | 59 | 78.0% |  |
| debit | 90 | 68.9% |  |
| failed | 9 | 11.1% | unreliable (n<30) |
| mandate | 7 | 42.9% | unreliable (n<30) |
| none | 122 | 81.1% |  |
| refund | 12 | 58.3% | unreliable (n<30) |

## Gold vs Template-Synthetic Subset

| Subset | n | Record Exact Match | Note |
|--------|---|--------------------|------|
| template_synthetic | 300 | 72.7% |  |
