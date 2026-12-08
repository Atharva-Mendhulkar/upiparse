# Deterministic Schema Repair Rules (`fix_obj`)

Applied deterministically to raw Adaption `Invent` JSON outputs before schema validation and `normalize_labels.py`.

## Exact Repair Rules (Input Pattern → Output)

1. **`parsed(failed)` split (`parsed(<tt>)` → `result`, `txn_type`):**
   - *Input:* `str(obj.get('result', '')).startswith('parsed(')` (e.g. `'parsed(failed)'`).
   - *Output:* `obj['result'] = 'parsed'`, `obj['txn_type'] = <tt>` (e.g. `'failed'`). **Changes `result` & `txn_type`.**
2. **`reason` on `parsed` (`reason != null` → `null`):**
   - *Input:* `obj['result'] == 'parsed'` and `obj.get('reason') is not None`.
   - *Output:* `obj['reason'] = None`. *(Does not change `result` or `txn_type`.)*
3. **`channel` alias (`wallet`/`NACH`/`RTGS`/`ECS`/`cheque`/`card` → enum):**
   - *Input:* `isinstance(obj.get('channel'), str)` and `ch.strip().lower() in CH_MAP` where `ch != CH_MAP[...]`.
   - *Output:* `obj['channel'] = CH_MAP[ch.strip().lower()]` (`wallet`/`NACH`/`RTGS`/`ECS`/`cheque` → `'OTHER'`; lowercase `'card'`/`'upi'` → uppercase). *(Does not change `result` or `txn_type`.)*
4. **`other` — `txn_type` on `not_transaction`/`uncertain` (`'not_transaction'`/non-null → `null`):**
   - *Input:* `obj['result'] in ('not_transaction', 'uncertain')` and `obj.get('txn_type') is not None` (e.g., `txn_type: 'not_transaction'`).
   - *Output:* Sets all 9 transaction fields (`txn_type`, `amount`, `currency`, `channel`, `account_last4`, `counterparty`, `date`, `reference_id`, `balance_after`) to `None`. **Changes `txn_type` when `txn_type` was non-null.**
5. **`other` — missing `reason` on `not_transaction`/`uncertain` (`reason == null` → `result`):**
   - *Input:* `obj['result'] in ('not_transaction', 'uncertain')` and `not obj.get('reason')`.
   - *Output:* `obj['reason'] = obj['result']`. *(Does not change `result` or `txn_type`.)*

## Breakdown of `other` Repairs (`v2_test_heldout_420` & `v2_train_seen_banks_350`)

### `v2_test_heldout_420` (`test_v2`)

- **`non_null_txn_type_on_not_transaction (txn_type='not_transaction'->None)`**: `86` rows
  - row `2`: `Simpl: Payment reminder: ₹450.00 due on 15-Jan-2026. Your credit limit will be restored upon payment. Ref SIM112938.` | raw `txn_type='not_transaction', reason='Message is a payment reminder/bill-due notice, not a transaction event'`
  - row `3`: `NETC FASTag: Low balance alert! Current balance INR 45.00. Recharge now to ensure seamless toll payments. Ref FTAlert992` | raw `txn_type='not_transaction', reason='Message is a low balance alert/warning, not a transaction record'`
  - row `9`: `NETC FASTag: Your tag balance is low. Please recharge your account for vehicle KA01AB1234. Current Bal: INR 45.00.` | raw `txn_type='not_transaction', reason='Message is a low balance warning/alert, not a transaction record.'`
  - row `10`: `Jupiter: Card XX4455 blocked by user. Unblocking request received. Will be active in 2 hours.` | raw `txn_type='not_transaction', reason='The SMS is a security notification regarding a card block and unblocking request, not a financial transaction.'`
  - row `11`: `slice: Reminder: ₹675.25 due on 11-Nov-2025. Pay via UPI or Card. Late payment affects credit score. Ref SL557102.` | raw `txn_type='not_transaction', reason='Message is a bill due reminder and not a transaction notification'`
- **`non_null_txn_type_on_uncertain (txn_type='hold'->None)`**: `7` rows
  - row `49`: `slice: Transaction of ₹850.00 at Starbucks is uncertain. Merchant authorization pending. Limit reserved: ₹850.00. Ref SL` | raw `txn_type='hold', reason='Merchant authorization pending; limit reserved indicates a hold rather than a completed transaction.'`
  - row `111`: `Fi Money: ₹500.00 hold placed on your account for a pending transaction at Uber.` | raw `txn_type='hold', reason='Transaction is a pending hold, not a finalized debit or credit.'`
  - row `157`: `IndusInd Bank: A/c *5512 hold placed for INR 15,000.00 at Hotel Taj Mumbai. Pending clearance. Available balance: 22,100` | raw `txn_type='hold', reason='Transaction is a hold/pending amount, not a finalized debit or credit.'`
  - row `263`: `slice: Order #SL112233 is on hold pending payment verification. Available limit: ₹5,000.00.` | raw `txn_type='hold', reason='Transaction is on hold pending verification; amount is not confirmed.'`
  - row `308`: `NETC FASTag: Transaction under review for MH02CD7788 at Pune Plaza. Amount INR 65.00 held temporarily.` | raw `txn_type='hold', reason='Transaction is under review and amount is held temporarily, indicating a pending or competing state.'`
- **`non_null_txn_type_on_uncertain (txn_type='debit'->None)`**: `6` rows
  - row `6`: `Jupiter: Transaction of ₹1,200.00 at Netflix is under clearing. Ref JUP990011.` | raw `txn_type='debit', reason="Transaction is marked as 'under clearing', indicating a pending or competing amount that is not yet finalized."`
  - row `8`: `NETC FASTag: Deduction of INR 45.00 at Delhi Border Plaza pending verification. Vehicle MH01AA1111. Amount may be revers` | raw `txn_type='debit', reason='Transaction is pending verification and amount may be reversed'`
  - row `33`: `Jupiter: Your request for ₹3,000.00 to Swiggy is under clearing. Current available balance: ₹5,400.00. Ref PND8821.` | raw `txn_type='debit', reason='Transaction is under clearing (pending/hold)'`
  - row `144`: `IndusInd Bank: Transaction of INR 2,000.00 on A/c *1102 is pending clearing. Ref 8810293.` | raw `txn_type='debit', reason='Transaction is marked as pending clearing, indicating the final status is not yet confirmed.'`
  - row `297`: `Federal Bank: Your transaction of INR 500.00 at TEA STALL is pending under clearing. Ref FB991028.` | raw `txn_type='debit', reason='Transaction is pending under clearing'`
- **`non_null_txn_type_on_uncertain (txn_type='credit'->None)`**: `5` rows
  - row `25`: `FedBank: Acct XX5543 credit of INR 12,500.00 pending clearance from NEFT. Ref NEFT882910. Will update shortly.` | raw `txn_type='credit', reason='Transaction is marked as pending clearance, indicating the amount is not yet finalized or available.'`
  - row `119`: `Google Pay: Request money of ₹800.00 sent to Priya. Waiting for acceptance. Ref GP992816.` | raw `txn_type='credit', reason='Transaction is pending acceptance and not yet finalized'`
  - row `250`: `IndusInd Bank: Your A/c *2210 is now under clearing for a cheque of INR 15,000.00 deposited on 12-Apr-2024.` | raw `txn_type='credit', reason='Transaction is under clearing/pending and not yet finalized'`
  - row `333`: `FedBank: Transaction of INR 500.00 to MERCHANT XYZ is under processing. Will be credited shortly.` | raw `txn_type='credit', reason='Transaction is under processing and not yet finalized'`
  - row `403`: `FedBank: Cheque deposit of INR 10,000.00 (Chq No. 2210) is under clearing. Amount will be credited by 25-Nov-24. Ref CHQ` | raw `txn_type='credit', reason='Transaction is a cheque deposit currently under clearing with a future credit date, representing a pending or competing amount.'`
- **`non_null_txn_type_on_uncertain (txn_type='transfer'->None)`**: `5` rows
  - row `171`: `Fi Money: Your transfer of ₹2,000.00 to vpa.test@upi is pending. Ref ID 991023481. Please wait for confirmation.` | raw `txn_type='transfer', reason='Transaction status is pending; final confirmation awaited.'`
  - row `196`: `Jupiter: Transfer of INR 1,200.00 to @neha_fi is pending bank confirmation. Ref JUP8821.` | raw `txn_type='transfer', reason='Transaction is pending bank confirmation'`
  - row `262`: `Jupiter: Money transfer of ₹1,000.00 to vpa.user@okaxis is on hold. Ref ID 8810234. We will notify you shortly.` | raw `txn_type='transfer', reason="Transaction is explicitly stated as 'on hold', indicating a pending or competing amount status rather than a completed transaction."`
  - row `305`: `Jupiter: Transfer of ₹10,000.00 to Savings Pot is under clearing. Funds will reflect shortly. Ref: JUP1102.` | raw `txn_type='transfer', reason="The transaction is described as 'under clearing' and funds 'will reflect shortly', indicating a pending or competing amount status rather than a finalized posted transaction."`
  - row `350`: `Fi Money: Transfer of ₹1,200.00 to savings pot pending. Will be processed shortly. Ref FI99201.` | raw `txn_type='transfer', reason='Transaction is marked as pending and competing with future processing status'`
- **`non_null_txn_type_on_uncertain (txn_type='pending'->None)`**: `4` rows
  - row `231`: `HDFC Credila: Education loan EMI of Rs. 15,200.00 scheduled for 07-Sep-24 is currently processing via NACH. Status: Pend` | raw `txn_type='pending', reason="Transaction status is explicitly stated as 'Pending' and 'processing', indicating the amount is not yet finalized or posted."`
  - row `260`: `slice: ₹450.00 pending at Zepto. Amount under clearing. Available limit: ₹12,300.00. Ref SL110293.` | raw `txn_type='pending', reason='Transaction is marked as pending and amount under clearing'`
  - row `349`: `Fi Money: Transaction of ₹800.00 at Amazon is pending. It will be settled within 48 hours.` | raw `txn_type='pending', reason='Transaction is explicitly marked as pending and competing with future settlement'`
  - row `357`: `Jupiter: Your payment of ₹2,100.00 to Amazon is currently pending. We will notify you once the status is updated. Ref: J` | raw `txn_type='pending', reason="The transaction status is explicitly stated as 'pending', indicating the amount is held or competing and not yet finalized."`
- **`non_null_txn_type_on_uncertain (txn_type='deposit'->None)`**: `2` rows
  - row `26`: `IndusInd Bank: Your A/c *4410 is under clearing for a cheque deposit of INR 15,000.00 dated 11-Jan-2024. Ref CHQ99102.` | raw `txn_type='deposit', reason='The transaction is currently under clearing and represents a competing or pending amount, not a finalized credit.'`
  - row `311`: `IndusInd Bank: Cheque *4412 for INR 5,000.00 deposited on 20-May-24 is under clearing. Funds expected by 22-May-24. Ref ` | raw `txn_type='deposit', reason='The transaction is currently under clearing and funds are expected in the future, indicating a pending or hold status rather than a completed credit.'`
- **`non_null_txn_type_on_uncertain (txn_type='uncertain'->None)`**: `1` rows
  - row `156`: `IndusInd Bank: Your payment of INR 500.00 to Myntra is on hold pending merchant confirmation. Ref II992810. Bal INR 10,2` | raw `txn_type='uncertain', reason='Transaction is on hold pending merchant confirmation'`
- **`non_null_txn_type_on_not_transaction (txn_type='mandate_request'->None)`**: `1` rows
  - row `265`: `FedBank: UPI mandate request from ZOMATO for INR 200.00. Approve in app to continue service.` | raw `txn_type='mandate_request', reason='The message is a mandate request requiring approval, not a completed transaction.'`
- **`non_null_txn_type_on_uncertain (txn_type='pending_credit'->None)`**: `1` rows
  - row `273`: `IndusInd Bank: Cheque deposit of INR 10,000.00 (Chq No. 4421) is under clearing. Funds expected by 24-May.` | raw `txn_type='pending_credit', reason='The transaction is a cheque deposit currently under clearing with funds expected in the future, representing a pending or competing amount rather than a completed credit.'`

### `v2_train_seen_banks_350` (`train_v2_final`)

- **`non_null_txn_type_on_not_transaction (txn_type='not_transaction'->None)`**: `32` rows
  - row `14`: `Canara Bank: Your account XX3322 is dormant. Activate by 28-Feb-27 to continue services. Ref CAN6677.` | raw `txn_type='not_transaction', reason='Message is a dormant account activation notice and not a financial transaction.'`
  - row `28`: `IDFC FIRST: Pre-approved loan offer Rs.2L for Card XX2211. Interest 12%. Valid till 31-Jan-26. Call to avail.` | raw `txn_type='not_transaction', reason='Message is a pre-approved loan offer and promotional content, not a transaction record.'`
  - row `33`: `IDFC FIRST: Bill due Rs.12,500.00 for Card XX4455. Pay by 25-Nov-24 to avoid late fees. Min due Rs.625.00.` | raw `txn_type='not_transaction', reason='Message is a bill due notice and payment reminder, not a transaction record.'`
  - row `47`: `Canara Bank: Your OTP is 445566 for transaction of Rs.750.00 on 28-Feb-24. Do not share. Ref CAN9988.` | raw `txn_type='not_transaction', reason='The SMS is an OTP notification for a transaction, not a confirmation of the transaction itself.'`
  - row `56`: `Canara Bank: OTP for your transaction of Rs.4,500.00 at Amazon is 445102. Valid for 10 mins.` | raw `txn_type='not_transaction', reason='Message is an OTP notification, not a transaction record'`
- **`non_null_txn_type_on_uncertain (txn_type='hold'->None)`**: `2` rows
  - row `70`: `Canara Bank: Rs.5,000.00 blocked for car rental on Card XX8877 on 20-Sep-27. Available limit reduced. Ref CAN112.` | raw `txn_type='hold', reason='Transaction is a hold/block for car rental, not a finalized debit or credit; status is pending.'`
  - row `91`: `Canara Bank: Rs.10,000.00 blocked for hotel stay on Card XX1122 on 10-May-25. Available limit reduced. Ref CAN556.` | raw `txn_type='hold', reason='Transaction is a hold/block for a hotel stay, not a finalized debit or credit.'`
- **`non_null_txn_type_on_not_transaction (txn_type='balance_alert'->None)`**: `2` rows
  - row `150`: `Canara Bank: Min balance warning. A/c XX7788 has Rs.400.00. Maintain Rs.1,000.00 to avoid charges. Date 20-Jan.` | raw `txn_type='balance_alert', reason='Minimum balance warning is informational and does not represent a completed transaction.'`
  - row `153`: `Canara Bank: Alert! Min balance warning for A/c XX3344. Current bal Rs.450.00. Please maintain Rs.1,000.00 avg balance.` | raw `txn_type='balance_alert', reason='Minimum balance warning is an advisory alert, not a transaction event.'`
- **`non_null_txn_type_on_uncertain (txn_type='debit'->None)`**: `1` rows
  - row `303`: `PNB: Transaction pending Rs.2,500.00 to Shop A on 12-May-26. Final status awaited. Ref PNB7788. Bal shown Rs.30k.` | raw `txn_type='debit', reason='Transaction status is pending and final status is awaited'`
- **`non_null_txn_type_on_not_transaction (txn_type='authentication'->None)`**: `1` rows
  - row `306`: `Bank of Baroda: OTP 482910 for adding payee Rahul Kumar to A/c XX4521. Valid 5 mins. Do not share. Ref BOB8821.` | raw `txn_type='authentication', reason='OTP and payee addition notice'`

## Repairs That Changed `result` or `txn_type` (Counts per Rule per Batch)

| Split | Batch | `parsed(failed)` split | `non_null_txn_type` on `not_txn`/`uncertain` | Total Changed |
|---|---|---:|---:|---:|
| `train_v2_final` | `v2_train_hinglish_100` | 10 | 5 | 15 |
| `train_v2_final` | `v2_train_seen_banks_350` | 35 | 38 | 73 |
| `train_v2_final` | `v2_repilot_hi_30` | 4 | 0 | 4 |
| `train_v2_final` | `v2_repilot_hinglish_30` | 6 | 0 | 6 |
| `train_v2_final` | `v2_repilot_seen_banks_30` | 5 | 4 | 9 |
| `dev_new` | `v2_dev_new_invent_450` | 77 | 13 | 90 |
| `dev_new` | `v2_dev_new_abst_100` | 2 | 1 | 3 |
| `test_v2` | `v2_test_heldout_420` | 27 | 118 | 145 |
| `test_v2` | `v2_test_v2_abst_120` | 7 | 3 | 10 |
