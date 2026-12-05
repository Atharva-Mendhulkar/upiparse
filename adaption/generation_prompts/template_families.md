# UPIParse Template Families (14 Families)

11 **seen** families (used in train + dev + test) and 3 **held-out** families (reserved strictly for dev and test — never used in training).

All examples below use fake values only. Never copy real bank messages or real PII.

---

## Seen Families (1–11) — Train / Dev / Test

### 1. `classic_debit` (English, SMS)
- **Style:** Traditional bank SMS, amount first, abbreviated fields, trailing balance and ref.
- **Pattern:** `Rs.<amount> debited from A/c XX<last4> on <date> to <counterparty> via <channel>. Avl Bal Rs.<bal>. Ref <ref>.`
- **Channels:** UPI, IMPS, NEFT
- **Noise variants:** Missing `Avl Bal`, `INR` instead of `Rs.`, `DD/MM/YY` or `DD-MMM-YYYY`.

### 2. `verbose_credit` (English, SMS)
- **Style:** Formal bank credit alert with `INR` lakh-grouped amounts, sender name, and bank-prefixed reference.
- **Pattern:** `INR <amount> credited to your A/c XX<last4> on <date> by <channel> from <counterparty>. Ref <ref>. Avl Bal INR <bal>`
- **Channels:** NEFT, IMPS, UPI

### 3. `card_charge` (English, SMS)
- **Style:** Debit/credit card POS or online spend with merchant name and available limit / helpline.
- **Pattern:** `Your card ending <last4> has been charged Rs.<amount> at <counterparty> on <date>. Avl limit Rs.<bal>. If not done by you, call 1800XXXXXXX.`
- **Note:** `Avl limit` is **not** `balance_after` for credit cards (set `balance_after: null` unless it says account balance).

### 4. `atm_withdrawal` (English, SMS)
- **Style:** ATM cash withdrawal with ATM location string as counterparty.
- **Pattern:** `ATM withdrawal Rs.<amount> from A/c XX<last4> at <counterparty> on <date>. Avl Bal Rs.<bal>. If not you, call 1800XXXXXXX.`
- **Channel:** ATM

### 5. `refund` (English, SMS)
- **Style:** Merchant or UPI reversal/refund credit.
- **Pattern:** `Rs.<amount> credited to A/c XX<last4> as refund for <order_ref>. Avl Bal Rs.<bal>`
- **txn_type:** `refund`

### 6. `failed_txn` (English, SMS)
- **Style:** Failed UPI/IMPS/card attempt with refund-within-N-days disclaimer.
- **Pattern:** `UPI payment of Rs.<amount> to <counterparty> failed. Ref <ref>. If amount debited, it will be refunded within 5 working days.`
- **txn_type:** `failed`

### 7. `mandate_autopay` (English, SMS / App)
- **Style:** UPI AutoPay / e-Mandate execution or creation notice.
- **Pattern:** `AutoPay mandate of Rs.<amount> executed for <counterparty> from A/c XX<last4> on <date>. Ref <ref>.`
- **txn_type:** `mandate`

### 8. `balance_alert` (English, SMS)
- **Style:** Periodic or low-balance alert without a debit/credit movement.
- **Pattern:** `Available balance in your A/c XX<last4> as on <date> is INR <bal>.`
- **txn_type:** `balance_alert` (amount = `null` or alert amount if applicable; `balance_after` = `<bal>`).

### 9. `hindi_devanagari` (Hindi Devanagari, SMS / App)
- **Style:** Standard Hindi bank/UPI alerts using Devanagari script with `₹` or `Rs.` amounts.
- **Pattern:** `आपके खाते XX<last4> से <date> को ₹<amount> <counterparty> को UPI द्वारा डेबिट किए गए। उपलब्ध शेष ₹<bal>। संदर्भ <ref>`
- **Covers:** debit, credit, failed, balance_alert.

### 10. `hard_negatives` (`not_transaction`, English & Hinglish)
- **Sub-types:**
  - `otp`: OTP codes for transaction verification (never extract OTP as amount or ref).
  - `promo`: Pre-approved loan / credit card / cashback offers mentioning large rupee amounts.
  - `bill_reminder`: Credit card / EMI due reminders with `minimum amount due` and `total due`.
  - `scam_lookalike`: Phishing links ("KYC expired, click link to avoid Rs.5000 block").

### 11. `ambiguous_uncertain` (`uncertain`, English & Hinglish)
- **Sub-types:**
  - Two competing amounts with no clear transaction label (`Rs 750 or Rs 1500 may apply`).
  - Truncated SMS cut off mid-sentence before amount or debit/credit verb.
  - Conflicting debit/credit cues in the same text.

---

## Held-Out Families (12–14) — Dev & Test ONLY (Never Train!)

### 12. `app_style` (English, Push Notification) — HELD OUT
- **Style:** Short conversational UPI app notification (no `A/c XX`, no `Avl Bal`).
- **Pattern:** `You paid Rs <amount> to <counterparty> on UPI. UPI Ref <ref>.` / `Received ₹<amount> from <counterparty>.`

### 13. `hinglish_sms` (Hinglish, SMS) — HELD OUT
- **Style:** Romanised Hindi mixed with English banking terms.
- **Pattern:** `A/c XX<last4> se Rs.<amount> UPI dwara nikala gaya. Paane wala: <counterparty>. Ref <ref>. Baki rashi Rs.<bal>`

### 14. `netbanking_compact` (English, Compact/Noisy SMS) — HELD OUT
- **Style:** Terse semicolon/pipe-delimited netbanking alert with odd spacing, uppercase, and trailing promo text.
- **Pattern:** `TXN:IMPS|DR|INR <amount>|AC:XX<last4>|<counterparty>|REF:<ref>|BAL:<bal> - Get 5% cashback on FakeBank App!`
