# Evaluation Results: UPIParse (v4-fixed Run A, enum-constrained)

Test set size: 400

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 100.0% |  |
| Constrained/Final JSON Schema Validity | 100.0% |  |
| Record Exact Match | 80.2% | [76.5%, 84.0%] |
| Result-Class Macro-F1 | 90.6% | [86.9%, 93.8%] |
| Abstention Precision | 66.7% |  |
| Abstention Coverage | 100.0% |  |
| Critical-Field Wrong-but-Confident (% of parsed) | 11.3% | [7.3%, 15.5%] |
| Critical-Field Wrong-but-Confident (% of all) | 6.5% | [4.2%, 9.0%] |
| Any-Field Error Rate (% of parsed) | 23.0% | [17.7%, 28.6%] |

## Paired Comparison vs Baseline

- **EM Delta:** +26.2% (95% paired bootstrap CI [+21.0%, +32.0%])
- **Discordant pairs (wins / losses):** 128 / 23
- **McNemar exact two-sided p-value:** 7.362e-19

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 89.1% |
| amount | 100.0% |
| currency | 100.0% |
| channel | 92.6% |
| account_last4 | 99.6% |
| date | 100.0% |
| reference_id | 99.6% |
| balance_after | 95.6% |
| counterparty | 98.7% |

## By Language

| Language | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| en | 255 | 82.4% |  |
| hi | 76 | 80.3% |  |
| hinglish | 69 | 72.5% |  |

## Seen vs Unseen Template Families

| Slice | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| seen | 293 | 85.0% |  |
| unseen | 107 | 67.3% |  |

## By Result Class

| Class | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| not_transaction | 100 | 94.0% |  |
| parsed | 250 | 70.8% |  |
| uncertain | 50 | 100.0% |  |

## By Transaction Type (Gold)

| txn_type | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| balance_alert | 22 | 90.9% | unreliable (n<30) |
| credit | 42 | 71.4% |  |
| debit | 99 | 66.7% |  |
| failed | 36 | 86.1% |  |
| mandate | 24 | 54.2% | unreliable (n<30) |
| none | 150 | 96.0% |  |
| refund | 27 | 63.0% | unreliable (n<30) |

## Gold vs Template-Synthetic Subset

| Subset | n | Record Exact Match | Note |
|--------|---|--------------------|------|
| gold | 100 | 90.0% |  |
| template_synthetic | 300 | 77.0% |  |
