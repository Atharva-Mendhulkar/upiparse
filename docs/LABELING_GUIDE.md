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

## 7. v2 Frozen Conventions (for `*_v2` Datasets Only)

These rules are frozen for all v2 datasets (`train_clean_v4_fixed_v2.csv`, `dev_v2.jsonl`, `dev2_v2.jsonl`, `test_v2`). **v1 (`data/test.jsonl`) remains untouched.**

- **`date`**: Yearless dates (e.g., `26-JAN`, `14 जनवरी`) become `null`. Never infer a year. Only dates with an explicit year in the message (`DD-MM-YY`, `DD-MMM-YYYY`, `YYYY-MM-DD`) are extracted.
- **`counterparty`**: The payee, payer, or merchant name as it appears in the text, including `MERCHANT:<name>` and VPA names. `null` if none. An ATM location (`ATM NAGPUR`, `ATM-HDFC`, `ATM withdrawal`) or standalone bank name (`SBI`, `HDFC`, `ICICI`) is **not** a counterparty (`null`).
- **`account_last4`**: Any 4 masked digits that identify the account **or card** (`XX1234`, `ending 1234`, `Card XX7712`). `null` if none.
  - **Conflict with v1 §4:** Existing §4 restricted `account_last4` to bank-account prefixes only and forced card-only messages to `null`. For v2, card-identifying masked digits are included in `account_last4`; v1 (`data/test.jsonl`) retains the original §4 convention.
- **`result`**: Money-movement alerts are `parsed`, including failed and declined attempts (`txn_type: "failed"`). Holds and pending authorisations (`on hold`, `temporary hold`, `pending`, `लंबित`) are `uncertain`. OTPs, promos, KYC, and non-money alerts are `not_transaction`.
- **`reference_id`**: `null` unless the exact token/substring appears as a standalone reference in the message (never partial-word matches like `"erence"` from `"Reference"`).

## 8. v2 Result-Class & `txn_type` Conventions (FROZEN)

Frozen rules for all `*_v2` datasets (`train_clean_v4_fixed_v2.csv`, `dev_v2.jsonl`, `dev2_v2.jsonl`, `dev_new.jsonl`, `test_v2.jsonl`), verified against `train_clean_v4_fixed_v2.csv`, `dev_v2.jsonl`, and `dev2_v2.jsonl`:

- **8a. Minimum-balance warnings vs. balance-info alerts:** Balance-info alerts without a debit/credit event (`"Avl Bal is"`, `"balance is ... as of"`) are `result="parsed", txn_type="balance_alert", amount=null, balance_after=<bal>`. Minimum-balance *warnings* (`"below minimum"`, `"penalty may apply"`, `"maintain avg balance"`) are `result="not_transaction"`. _(Clarifies §7, where warnings caused `not_transaction→parsed` errors.)_
- **8b. Mandate notices vs. mandate debits:** Mandate/AutoPay registration, activation, cancellation, or upcoming reminder notices (`"registered"`, `"active"`, `"upcoming"`, `"scheduled"`, `"next date"`) with no money moved are `result="not_transaction"`. Executed mandate debits are `result="parsed", txn_type="mandate"`.
- **8c. Service, SMS, and annual fee debits:** Confirmed fee debits (`"debited ... for Monthly SMS Charges"`, `"annual fee debited"`) are `result="parsed", txn_type="debit"`. Uncharged fee/penalty warnings remain `result="not_transaction"`.
- **8d. Failed/declined with `"will be refunded"` vs. `"pending"`:** Failed/declined messages with boilerplate `"will be refunded"` / `"will be reversed"` are `result="parsed", txn_type="failed"`. Only messages with explicit conflicting finality (`"Transaction pending"`, `"status pending"`) are `result="uncertain"`.
- **8e. Missing reference / `"incomplete"` text with clear amount & account:** If direction (`debited`/`credited`) and amount are clear, classify as `result="parsed"` with `reference_id=null` (consistent with §1).
- **8f. Cashback, refund, reversal, credit-back:** Completed refunds, reversals, credit-backs (`"वापस किए गए"`), and credited cashback (`"credited ... as cashback"`, `"कैशबैक जमा"`) are `result="parsed", txn_type="refund"`. Cashback *offers/promos* are `result="not_transaction"`.
- **8g. Debits with no channel in text:** Set `channel=null` when no payment rail is stated; use `channel="OTHER"` only for explicit non-listed rails (`RTGS`, `ECS`, `NACH`, `cheque`, `wallet`). _(Resolves conflict where `train_v2` had 50 `OTHER` vs. 4 `null` on no-rail AutoPay debits.)_
- **8h. Credit card spend with `"available limit"`:** Set `balance_after=null` (never put available credit limit in `balance_after`).
