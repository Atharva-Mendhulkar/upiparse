# Evaluation Results: UPIParse v2b (dev_v2+dev2_v2)

Test set size: 362

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 100.0% |  |
| Constrained/Final JSON Schema Validity | 100.0% |  |
| Record Exact Match | 84.3% | [80.1%, 87.8%] |
| Result-Class Macro-F1 | 92.3% | [88.6%, 95.5%] |
| Abstention Precision | 84.2% |  |
| Abstention Coverage | 88.9% |  |
| Critical-Field Wrong-but-Confident (% of parsed) | 4.8% | [2.2%, 8.2%] |
| Critical-Field Wrong-but-Confident (% of all) | 3.0% | [1.4%, 5.0%] |
| Any-Field Error Rate (% of parsed) | 19.8% | [14.7%, 25.3%] |

## Paired Comparison vs Baseline

- **EM Delta:** +1.9% (95% paired bootstrap CI [-0.8%, +4.7%])
- **Discordant pairs (wins / losses):** 16 / 9
- **McNemar exact two-sided p-value:** 0.2295

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 98.6% |
| amount | 99.5% |
| currency | 100.0% |
| channel | 96.3% |
| account_last4 | 99.1% |
| date | 97.7% |
| reference_id | 98.2% |
| balance_after | 97.7% |
| counterparty | 91.8% |

## By Language

| Language | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| en | 221 | 86.0% |  |
| hi | 55 | 70.9% |  |
| hinglish | 24 | 91.7% | unreliable (n<30) |
| unknown | 62 | 87.1% |  |

## Seen vs Unseen Template Families

| Slice | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| seen | 328 | 83.5% |  |
| unseen | 34 | 91.2% |  |

## By Result Class

| Class | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| not_transaction | 82 | 91.5% |  |
| parsed | 226 | 80.5% |  |
| uncertain | 54 | 88.9% |  |

## By Transaction Type (Gold)

| txn_type | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| balance_alert | 1 | 0.0% | unreliable (n<30) |
| credit | 68 | 82.4% |  |
| debit | 117 | 83.8% |  |
| failed | 17 | 41.2% | unreliable (n<30) |
| mandate | 7 | 100.0% | unreliable (n<30) |
| none | 137 | 89.8% |  |
| refund | 15 | 93.3% | unreliable (n<30) |

## Gold vs Template-Synthetic Subset

| Subset | n | Record Exact Match | Note |
|--------|---|--------------------|------|
| template_synthetic | 362 | 84.3% |  |
