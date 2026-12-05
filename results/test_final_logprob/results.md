# Evaluation Results: UPIParse + LogProb Abstention (dev-tuned)

Test set size: 400

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 100.0% |  |
| Constrained/Final JSON Schema Validity | 100.0% |  |
| Record Exact Match | 61.3% | [56.8%, 66.0%] |
| Result-Class Macro-F1 | 65.0% | [61.3%, 68.7%] |
| Abstention Precision | 24.9% |  |
| Abstention Coverage | 100.0% |  |
| Wrong-but-Confident Rate (% of parsed) | 0.0% | [0.0%, 0.0%] |
| Wrong-but-Confident Rate (% of all) | 0.0% | [0.0%, 0.0%] |

## Paired Comparison vs Baseline

- **EM Delta:** +7.2% (95% paired bootstrap CI [+1.2%, +13.8%])
- **Discordant pairs (wins / losses):** 93 / 64
- **McNemar exact two-sided p-value:** 0.02513

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 100.0% |
| amount | 100.0% |
| currency | 100.0% |
| channel | 99.0% |
| account_last4 | 100.0% |
| date | 100.0% |
| reference_id | 100.0% |
| balance_after | 99.0% |
| counterparty | 99.0% |

## By Language

| Language | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| en | 255 | 61.2% |  |
| hi | 76 | 71.1% |  |
| hinglish | 69 | 50.7% |  |

## Seen vs Unseen Template Families

| Slice | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| seen | 293 | 74.1% |  |
| unseen | 107 | 26.2% |  |

## By Result Class

| Class | n | Record Exact Match | Note |
|-------|---|--------------------|------|
| not_transaction | 100 | 94.0% |  |
| parsed | 250 | 40.4% |  |
| uncertain | 50 | 100.0% |  |

## By Transaction Type (Gold)

| txn_type | n | Record Exact Match | Note |
|----------|---|--------------------|------|
| balance_alert | 22 | 81.8% | unreliable (n<30) |
| credit | 42 | 42.9% |  |
| debit | 99 | 34.3% |  |
| failed | 36 | 50.0% |  |
| mandate | 24 | 12.5% | unreliable (n<30) |
| none | 150 | 96.0% |  |
| refund | 27 | 37.0% | unreliable (n<30) |

## Gold vs Template-Synthetic Subset

| Subset | n | Record Exact Match | Note |
|--------|---|--------------------|------|
| gold | 100 | 76.0% |  |
| template_synthetic | 300 | 56.3% |  |
