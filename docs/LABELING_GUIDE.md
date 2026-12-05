# UPIParse Labeling Guide

Canonical annotation rules for `schema/output.schema.json`. All training, dev, and test data must follow these rules.

## 1. Result Class (`result`)

- **`parsed`**: Confirmed or attempted financial transaction (`debit`, `credit`, `refund`, `failed`, `mandate`) or `balance_alert` with clear direction/type and amount (or `balance_after` for `balance_alert`). `reason` must be `null`.
- **`not_transaction`**: OTPs (even when mentioning a rupee amount), promotional/loan/cashback offers, bill or upcoming EMI/SIP reminders, phishing/scam look-alikes, and non-monetary service/security alerts (PIN change, e-statement, card dispatch). All transaction fields must be `null`; `reason` is required.
- **`uncertain`**: Transaction-like messages where amount or `txn_type`/direction cannot be determined with confidence:
  1. Truncated/clipped text before the verb, amount, or status.
  2. Two or more competing amounts with no single clear transaction amount.
  3. Ambiguous or conflicting direction/type (e.g., `"adjusted by"`, `"correction entry"`, missing debit/credit verb).
  4. Pending / temporary authorisation hold / cheque under clearing.
  - Missing optional fields (`date`, `reference_id`, `channel`, `balance_after`, `counterparty`) do **not** make a clear debit/credit `uncertain` — set those fields to `null` instead. All transaction fields are `null` for `uncertain`; `reason` is required.

## 2. Transaction Type Normalization (`txn_type`)

Only the six schema enum values are allowed (`null` when `result != "parsed"`):

| Surface wording / pattern | Normalized `txn_type` | Notes |
|---|---|---|
| AutoPay / e-Mandate / SI execution (`"AutoPay mandate"`, `"UPI-Mandate Executed"`, `"AutoPay of ₹X paid"`) | **`mandate`** | Takes precedence over `debit` **only** when recurring/standing-instruction keywords (`mandate`, `AutoPay`, `e-Mandate`, `standing instruction`, `SI`, `recurring`) explicitly appear. One-time bill/merchant/EMI payments without those keywords are **`debit`**. |
| Declined / unsuccessful / could not be completed (`"declined"`, `"failed"`, `"couldn't be completed"`, `"असफल"`, `"विफल"`) | **`failed`** | Attempted transactions that failed are `result="parsed"`, `txn_type="failed"` (not `not_transaction`). |
| Reversal / refund / credited back (`"reversal"`, `"reversed"`, `"refund"`, `"credited back"`, `"रिफंड"`) | **`refund`** | Takes precedence over `credit` when refunding/reversing a prior charge. |
| ATM cash withdrawal (`"withdrawn at ATM"`, `"ATM withdrawal"`, `"ATM से निकाले"`) | **`debit`** | Normalize `"withdrawal"` to `txn_type="debit"` with `channel="ATM"`. |
| Standard outgoing spend / transfer (`"debited"`, `"paid"`, `"spent"`, `"sent"`, `"transferred from A/c"`) | **`debit`** | — |
| Standard incoming transfer / deposit (`"credited"`, `"received"`, `"deposited"`, `"mile hain"`) | **`credit`** | — |
| Account balance / low-balance update (`"Avl Bal is"`, `"balance as on"`, `"शेष राशि ... है"`) | **`balance_alert`** | Set `amount=null` and put the balance in `balance_after`. |

## 3. Channel Normalization (`channel`)

Allowed enum values: `UPI`, `CARD`, `IMPS`, `NEFT`, `ATM`, `NETBANKING`, `OTHER`, `null`.
- Map app/VPA brands (`QuickUPI`, `BharatPay`, `@ok...`, `@ybl`, `@paytm`) to `UPI`.
- Map Debit Card / Credit Card / `"कार्ड"` to `CARD` (never `"CREDIT_CARD"`).
- Map `"NetBanking"` / `"नेटबैंकिंग"` to `NETBANKING`.
- **`null` vs `OTHER`:** Set `channel=null` whenever no payment rail/channel is stated in the message (common for generic refunds, mandates, or balance alerts). Use `channel="OTHER"` **only** when a specific non-listed rail is explicitly named (e.g., `RTGS`, `ECS`, `NACH`, `cheque`, `wallet`), never as a fallback for an unmentioned channel.

## 4. Field Grounding & Formatting

- **`account_last4`**: 4 digits only (`"1234"`, never `"XX1234"`). Populate only when a bank account (`A/c`, `Acct`, `account`, `AC:`, `खाते`) is referenced; set to `null` for card-only messages (`"Card XX7712"`) that do not mention a bank account.
- **`counterparty`** and **`reference_id`**: Exact substring from the message (case-insensitive) or `null`; never invent values.
- **`amount`** and **`balance_after`**: Plain INR numbers (`1,00,000` → `100000.0`). Credit card `"Avl Credit Limit"` is **not** `balance_after` (`null`).
- **`date`**: `YYYY-MM-DD` if determinable from the message, else `null`.

## 5. `data/test.jsonl` Consistency Audit (Read-Only)

Audited all `400` rows of `data/test.jsonl` against the rules above (no edits made):
- `mandate` vs `debit`, `failed` vs `declined`, `refund` vs `reversal`, ATM `debit` + `channel="ATM"`, `uncertain`, and `not_transaction`: **0 discrepancies found**.
- `CARD` + `account_last4`: only 2 of 33 `CARD` rows have non-null `account_last4` (rows `143` `AC:XX3690` and `146` `खाते XX3141`), both of which explicitly carry an account prefix; all 31 card-only rows have `account_last4=null`.

## 6. Real-Message Workflow (`data/real_anon.txt`)

1. Run `scripts/anonymize_sms.py` locally on exported messages and inspect every line by eye.
2. Save the reviewed anonymised lines to `data/real_anon.txt` (one SMS per line).
3. Run `python3 scripts/prelabel_anon.py --input data/real_anon.txt --out data/real_anon_prelabeled.jsonl` (never prints or logs message text; flags `uncertain`, `channel="OTHER"`, and `txn_type="mandate"` for human review).
4. Review and verify labels, score once, keep the file private, and publish only the aggregate score.
