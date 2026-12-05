# Blueprint Rules for UPIParse Data Generation

## Schema Enforcement

Every generated row must be a JSON object with two fields:
- `message`: the SMS or notification text (string)
- `output`: a JSON object matching `schema/output.schema.json`

## Content Rules

1. **No real data.** All account numbers, phone numbers, UPI IDs, names, and reference numbers must be synthetic. Use patterns like XX1234, fake VPAs (user@fakebank), and Indian first/last names from a common-names list.

2. **Amounts must be extractable.** The amount in `output.amount` must appear as a number string in `message`. Formats allowed: `Rs.1,250.50`, `Rs 1250`, `INR 1,00,000`, `₹500`.

3. **String fields must be grounded.** `account_last4`, `counterparty`, and `reference_id` values must appear verbatim (case-insensitive) in the message text.

4. **No empty strings.** A missing value is `null`, never `""`.

## Class Balance

Target distribution per batch:
- `parsed`: ~60%
- `not_transaction`: ~30%
- `uncertain`: ~10%

## Language and Tone

- English: standard Indian bank SMS style (abbreviations, no articles)
- Hindi (Devanagari): natural Hindi bank notification style
- Hinglish: romanised Hindi mixed with English banking terms
- Each batch specifies which language(s) to generate

## Hard Negatives

`not_transaction` rows must be convincing near-misses:
- OTP messages with amounts mentioned in context
- Promotional messages from banks mentioning money
- Loan pre-approval offers with amounts
- Bill-due reminders with minimum-due amounts
- EMI reminders
- Scam-like messages mimicking transaction alerts

## Template Families

Each generation batch targets a specific template family (see `generation_prompts/`).
Families differ in:
- Field ordering (amount first vs last)
- Abbreviation style (A/c vs Account, Ref vs Reference No)
- Information density (minimal vs verbose)
- Sender format (bank name, short code, app notification)

## Quality Gate

Before any generated batch enters training, it must pass:
1. `scripts/validate_schema.py --strict`
2. `scripts/check_strings_in_text.py --strict`
3. `scripts/check_amount.py --strict`
4. `scripts/dedupe.py --dry-run`
5. Manual review of 50 random rows
