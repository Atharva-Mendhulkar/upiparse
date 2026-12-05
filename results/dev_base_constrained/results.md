# Evaluation Results: Untuned Qwen3.5-2B (4-shot, constrained) on Dev

Test set size: 300

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 91.7% |  |
| Constrained/Final JSON Schema Validity | 91.7% |  |
| Record Exact Match | 60.0% | [54.7%, 65.3%] |
| Result-Class Macro-F1 | 84.2% | [79.1%, 88.7%] |
| Abstention Precision | 83.3% |  |
| Abstention Coverage | 71.4% |  |
| Wrong-but-Confident Rate (% of parsed) | 10.8% | [6.6%, 15.4%] |
| Wrong-but-Confident Rate (% of all) | 6.7% | [4.0%, 9.7%] |

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 95.4% |
| amount | 100.0% |
| currency | 100.0% |
| channel | 91.3% |
| account_last4 | 91.9% |
| date | 78.6% |
| reference_id | 99.4% |
| balance_after | 93.1% |
| counterparty | 80.3% |

## By Language

| Language | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| en | 221 | 57.5% |  |
| hi | 55 | 61.8% |  |
| hinglish | 24 | 79.2% | unreliable (n<30) |

## Seen vs Unseen Template Families

| Slice | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| seen | 266 | 58.6% |  |
| unseen | 34 | 70.6% |  |

## By Result Class

| Class | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| not_transaction | 73 | 72.6% |  |
| parsed | 178 | 51.7% |  |
| uncertain | 49 | 71.4% |  |

## By Transaction Type (Gold)

| txn_type | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| balance_alert | 1 | 0.0% | unreliable (n<30) |
| credit | 59 | 66.1% |  |
| debit | 90 | 52.2% |  |
| failed | 9 | 22.2% | unreliable (n<30) |
| mandate | 7 | 0.0% | unreliable (n<30) |
| none | 122 | 72.1% |  |
| refund | 12 | 33.3% | unreliable (n<30) |

## Gold vs Template-Synthetic Subset

| Subset | n | Record Exact Match | Note |
|--------|---|--------------------|------|
| template_synthetic | 300 | 60.0% |  |
