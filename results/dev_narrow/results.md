# Evaluation Results: Regex (Narrow) on Dev

Test set size: 300

## Key Metrics

| Metric | Value | 95% CI |
|--------|-------|--------|
| Raw JSON Schema Validity | 100.0% |  |
| Constrained/Final JSON Schema Validity | 100.0% |  |
| Record Exact Match | 15.0% | [11.0%, 19.3%] |
| Result-Class Macro-F1 | 40.6% | [35.0%, 46.0%] |
| Abstention Precision | 20.0% |  |
| Abstention Coverage | 52.0% |  |
| Wrong-but-Confident Rate (% of parsed) | 37.7% | [30.1%, 45.6%] |
| Wrong-but-Confident Rate (% of all) | 19.3% | [15.0%, 24.0%] |

## Paired Comparison vs Baseline

- **EM Delta:** -25.7% (95% paired bootstrap CI [-30.7%, -20.3%])
- **Discordant pairs (wins / losses):** 2 / 79
- **McNemar exact two-sided p-value:** 2.748e-21

## Per-Field Accuracy (parsed rows)

| Field | Accuracy |
|-------|----------|
| txn_type | 97.0% |
| amount | 100.0% |
| currency | 100.0% |
| channel | 92.9% |
| account_last4 | 85.9% |
| date | 35.4% |
| reference_id | 93.9% |
| balance_after | 53.5% |
| counterparty | 45.5% |

## By Language

| Language | Count | Record Exact Match |
|----------|-------|--------------------|
| en | 221 | 16.3% |
| hi | 55 | 12.7% |
| hinglish | 24 | 8.3% |

## Seen vs Unseen Template Families

| Slice | Count | Record Exact Match |
|-------|-------|--------------------|
| seen | 266 | 16.2% |
| unseen | 34 | 5.9% |

## By Result Class

| Class | Count | Record Exact Match |
|-------|-------|--------------------|
| not_transaction | 94 | 17.0% |
| parsed | 156 | 1.9% |
| uncertain | 50 | 52.0% |

## By Transaction Type (Gold)

| txn_type | Count | Record Exact Match |
|----------|-------|--------------------|
| credit | 58 | 5.2% |
| debit | 85 | 0.0% |
| mandate | 6 | 0.0% |
| none | 145 | 29.0% |
| refund | 6 | 0.0% |

## Gold vs Template-Synthetic Subset

| Subset | Count | Record Exact Match |
|--------|-------|--------------------|
| template_synthetic | 300 | 15.0% |
