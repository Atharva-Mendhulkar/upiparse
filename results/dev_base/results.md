# Evaluation Results: Untuned Qwen3.5-2B (4-shot) on Dev

Test set size: 300

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 93.0% |  |
| Constrained/Final JSON Schema Validity | 93.0% |  |
| Record Exact Match | 55.3% | [50.0%, 61.0%] |
| Result-Class Macro-F1 | 82.4% | [77.2%, 87.1%] |
| Abstention Precision | 83.7% |  |
| Abstention Coverage | 72.0% |  |
| Wrong-but-Confident Rate (% of parsed) | 21.3% | [15.6%, 27.5%] |
| Wrong-but-Confident Rate (% of all) | 13.0% | [9.7%, 17.0%] |

## Paired Comparison vs Baseline

- **EM Delta:** +14.7% (95% paired bootstrap CI [+8.3%, +21.3%])
- **Discordant pairs (wins / losses):** 72 / 28
- **McNemar exact two-sided p-value:** 1.258e-05

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 94.1% |
| amount | 100.0% |
| currency | 100.0% |
| channel | 90.8% |
| account_last4 | 93.5% |
| date | 74.5% |
| reference_id | 98.7% |
| balance_after | 93.5% |
| counterparty | 73.2% |

## By Language

| Language | Count | Record Exact Match |
|----------|-------|--------------------|
| en | 221 | 55.2% |
| hi | 55 | 63.6% |
| hinglish | 24 | 37.5% |

## Seen vs Unseen Template Families

| Slice | Count | Record Exact Match |
|-------|-------|--------------------|
| seen | 266 | 57.9% |
| unseen | 34 | 35.3% |

## By Result Class

| Class | Count | Record Exact Match |
|-------|-------|--------------------|
| not_transaction | 94 | 70.2% |
| parsed | 156 | 41.0% |
| uncertain | 50 | 72.0% |

## By Transaction Type (Gold)

| txn_type | Count | Record Exact Match |
|----------|-------|--------------------|
| credit | 58 | 51.7% |
| debit | 85 | 37.6% |
| mandate | 6 | 0.0% |
| none | 145 | 70.3% |
| refund | 6 | 33.3% |

## Gold vs Template-Synthetic Subset

| Subset | Count | Record Exact Match |
|--------|-------|--------------------|
| template_synthetic | 300 | 55.3% |
