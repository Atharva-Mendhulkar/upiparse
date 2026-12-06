# v2 Convention Census (`train_clean_v4_fixed.csv`, `dev.jsonl`, `dev2.jsonl`)

| Convention / Pattern | `train_clean_v4_fixed.csv` | `dev.jsonl` | `dev2.jsonl` |
|---|---:|---:|---:|
| Total rows | 2331 | 300 | 62 |
| `date`: yearless → `null` | 48 | 19 | 0 |
| `date`: yearless → inferred `YYYY-MM-DD` | 7 | 17 | 3 |
| `date`: explicit year → extracted | 1083 | 83 | 19 |
| `date`: explicit year → `null` | 3 | 0 | 0 |
| `counterparty`: `MERCHANT:<name>` → extracted | 21 | 3 | 0 |
| `counterparty`: `MERCHANT:<name>` → `null` | 0 | 4 | 0 |
| `counterparty`: ATM location in text → extracted | 60 | 15 | 1 |
| `counterparty`: ATM location in text → `null` | 41 | 1 | 0 |
| `counterparty`: standalone bank name extracted | 0 | 3 | 0 |
| `account_last4`: card-only digits → extracted | 2 | 0 | 0 |
| `account_last4`: card-only digits → `null` | 27 | 3 | 0 |
| `account_last4`: A/c-prefixed digits → extracted | 1101 | 122 | 36 |
| `account_last4`: A/c-prefixed digits → `null` | 0 | 1 | 0 |
| `result`/`txn_type`: failed/declined → `parsed (failed)` | 184 | 9 | 3 |
| `result`/`txn_type`: failed/declined → `not_transaction` | 2 | 4 | 0 |
| `result`/`txn_type`: failed/declined → `uncertain` | 5 | 6 | 0 |
| `result`: hold/pending → `uncertain` | 50 | 19 | 0 |
| `result`: hold/pending → `not_transaction` | 14 | 4 | 0 |
| `result`: hold/pending → `parsed` | 3 | 0 | 1 |
| `reference_id`: value not in message | 0 | 0 | 0 |
