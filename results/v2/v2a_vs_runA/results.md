# Evaluation Results: UPIParse v2a (normalized train)

Test set size: 362

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 100.0% |  |
| Constrained/Final JSON Schema Validity | 100.0% |  |
| Record Exact Match | 81.5% | [77.6%, 85.6%] |
| Result-Class Macro-F1 | 90.5% | [86.4%, 93.8%] |
| Abstention Precision | 79.4% |  |
| Abstention Coverage | 90.9% |  |
| Critical-Field Wrong-but-Confident (% of parsed) | 8.0% | [4.5%, 11.7%] |
| Critical-Field Wrong-but-Confident (% of all) | 5.0% | [2.8%, 7.5%] |
| Any-Field Error Rate (% of parsed) | 23.1% | [17.7%, 28.4%] |

## Paired Comparison vs Baseline

- **EM Delta:** +8.0% (95% paired bootstrap CI [+4.7%, +11.3%])
- **Discordant pairs (wins / losses):** 36 / 7
- **McNemar exact two-sided p-value:** 8.963e-06

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 96.7% |
| amount | 99.5% |
| currency | 100.0% |
| channel | 97.7% |
| account_last4 | 100.0% |
| date | 96.7% |
| reference_id | 99.1% |
| balance_after | 97.2% |
| counterparty | 91.1% |

## By Language

| Language | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| en | 221 | 81.9% |  |
| hi | 55 | 63.6% |  |
| hinglish | 24 | 91.7% | unreliable (n<30) |
| unknown | 62 | 91.9% |  |

## Seen vs Unseen Template Families

| Slice | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| seen | 328 | 80.8% |  |
| unseen | 34 | 88.2% |  |

## By Result Class

| Class | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| not_transaction | 84 | 85.7% |  |
| parsed | 223 | 77.6% |  |
| uncertain | 55 | 90.9% |  |

## By Transaction Type (Gold)

| txn_type | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| balance_alert | 1 | 0.0% | unreliable (n<30) |
| credit | 71 | 78.9% |  |
| debit | 115 | 83.5% |  |
| failed | 16 | 43.8% | unreliable (n<30) |
| mandate | 7 | 71.4% | unreliable (n<30) |
| none | 140 | 87.1% |  |
| refund | 12 | 75.0% | unreliable (n<30) |

## Gold vs Template-Synthetic Subset

| Subset | n | Record Exact Match | Note |
|--------|---|--------------------|------|
| template_synthetic | 362 | 81.5% |  |
