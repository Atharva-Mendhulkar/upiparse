# Evaluation Results: UPIParse Clean-v3

Test set size: 400

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 94.5% |  |
| Constrained/Final JSON Schema Validity | 94.5% |  |
| Record Exact Match | 75.8% | [71.5%, 80.0%] |
| Result-Class Macro-F1 | 88.6% | [84.6%, 92.2%] |
| Abstention Precision | 68.3% |  |
| Abstention Coverage | 86.0% |  |
| Wrong-but-Confident Rate | 18.6% | [13.6%, 23.6%] |

## Paired Comparison vs Baseline

- **EM Delta:** +7.8% (95% paired bootstrap CI [+1.8%, +13.8%])
- **Discordant pairs (wins / losses):** 90 / 59
- **McNemar exact two-sided p-value:** 0.01371

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 81.4% |
| amount | 97.3% |
| currency | 99.6% |
| channel | 89.4% |
| account_last4 | 99.6% |
| date | 98.7% |
| reference_id | 99.6% |
| balance_after | 98.2% |
| counterparty | 97.3% |

## By Language

| Language | Count | Record Exact Match |
|----------|-------|--------------------|
| en | 255 | 73.7% |
| hi | 76 | 82.9% |
| hinglish | 69 | 75.4% |

## Seen vs Unseen Template Families

| Slice | Count | Record Exact Match |
|-------|-------|--------------------|
| seen | 293 | 81.9% |
| unseen | 107 | 58.9% |

## By Result Class

| Class | Count | Record Exact Match |
|-------|-------|--------------------|
| not_transaction | 100 | 100.0% |
| parsed | 250 | 64.0% |
| uncertain | 50 | 86.0% |

## By Transaction Type (Gold)

| txn_type | Count | Record Exact Match |
|----------|-------|--------------------|
| balance_alert | 22 | 90.9% |
| credit | 42 | 71.4% |
| debit | 99 | 57.6% |
| failed | 36 | 72.2% |
| mandate | 24 | 41.7% |
| none | 150 | 95.3% |
| refund | 27 | 63.0% |

## Gold vs Template-Synthetic Subset

| Subset | Count | Record Exact Match |
|--------|-------|--------------------|
| gold | 100 | 80.0% |
| template_synthetic | 300 | 74.3% |
