# Label Discrepancies & Quality-Gate Failures (`data/test.jsonl`)

Read-only audit of `data/test.jsonl` (400 rows) and its `gold=True` subset (100 rows) against all extended quality gates (`schema`, `string/date`, `amount`, `balance_after`). No test labels were edited.

- **Quality-gate failures on `data/test.jsonl` (400 rows):** `0` (`schema=0`, `str/date=0`, `amount=0`, `balance_after=0`).
- **Quality-gate failures on `gold=True` subset (100 rows):** `0` (`schema=0`, `str/date=0`, `amount=0`, `balance_after=0`).
- **Convention note (`CARD` + `account_last4`):** Out of `33` `CARD` rows (`28` showing last-4 digits in text), `31` have `account_last4=null` and `2` have non-null `account_last4` (row `143` `AC:XX3690`, row `146` `खाते XX3141`), both because an explicit account prefix appears in the message.
