# v2 Strict Re-Pilot Review

## v2_repilot_hi_30 (`ds=e3eddd0a-5347-45bd-b646-82fb1b2d9b75`, `clean=11/30`, `fails={'schema_fail': 19}`, `norms={'V2_DATE_UNGROUNDED_NULL': 2}`)

1. `Kotak Mahindra: खाता XX3341 से 28-Jan को ATM निकासी Rs.2,000.00 हुई। शेष Rs.15,600.50। संदर्भ ATM882910।`
   - `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 2000.0, "currency": "INR", "channel": "ATM", "account_last4": "3341", "counterparty": null, "date": null, "reference_id": "ATM882910", "balance_after": 15600.5}`
2. `SBI: खाता XX4410 में 02-सित-24 को NEFT से Rs.12,000.00 जमा हुए। संदर्भ SBI77219। शेष Rs.45,200.00।`
   - `{"result": "parsed", "reason": null, "txn_type": "credit", "amount": 12000.0, "currency": "INR", "channel": "NEFT", "account_last4": "4410", "counterparty": null, "date": "2024-09-02", "reference_id": "SBI77219", "balance_after": 45200.0}`
3. `HDFC Bank: खाता XX8291 से 15-Mar-24 को UPI द्वारा SWIGGY को Rs.345.00 डेबिट हुए। शेष Rs.8,450.25। संदर्भ 9928374651।`
   - `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 345.0, "currency": "INR", "channel": "UPI", "account_last4": "8291", "counterparty": "SWIGGY", "date": "2024-03-15", "reference_id": "9928374651", "balance_after": 8450.25}`
4. `Axis Bank OTP: 774821 आपका Rs.8,000.00 के लेन-देन का OTP है। किसी से साझा न करें। वैधता 5 मिनट।`
   - `{"result": "not_transaction", "reason": "संदेश में केवल OTP और लेन-देन की जानकारी दी गई है, लेकिन लेन-देन पूरा हुआ है या नहीं, इसकी पुष्टि नहीं है। यह केवल एक सुरक्षा कोड है।", "txn_type": null, "amount": null, "currency": null, "channel": null, "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`
5. `HDFC Bank: खाता XX8821 से 15-जनवरी-24 को UPI द्वारा Swiggy को Rs.340.50 डेबिट हुए। शेष Rs.8,120.00। संदर्भ 9928374651।`
   - `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 340.5, "currency": "INR", "channel": "UPI", "account_last4": "8821", "counterparty": "Swiggy", "date": "2024-01-15", "reference_id": "9928374651", "balance_after": 8120.0}`
6. `SBI: खाता XX5512 में 02-Feb-24 को NEFT से Rs.12,000.00 जमा हुए। संदर्भ SBINEFT7721। शेष Rs.45,200.00।`
   - `{"result": "parsed", "reason": null, "txn_type": "credit", "amount": 12000.0, "currency": "INR", "channel": "NEFT", "account_last4": "5512", "counterparty": null, "date": "2024-02-02", "reference_id": "SBINEFT7721", "balance_after": 45200.0}`
7. `ICICI Bank: खाता XX1182 में 2024-03-15 को NEFT द्वारा Rs.45,000.00 जमा हुए। संदर्भ: NEFT992011। आपका नया बैलेंस Rs.1,12,000.00 है।`
   - `{"result": "parsed", "reason": null, "txn_type": "credit", "amount": 45000.0, "currency": "INR", "channel": "NEFT", "account_last4": "1182", "counterparty": null, "date": "2024-03-15", "reference_id": "NEFT992011", "balance_after": 112000.0}`
8. `Kotak Bank: खाता XX9012 से 12-Oct-23 को UPI के जरिए Swiggy को Rs.342.50 भेजे गए। ट्रांजेक्शन आईडी 3291011245। शेष राशि Rs.15,400.00।`
   - `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 342.5, "currency": "INR", "channel": "UPI", "account_last4": "9012", "counterparty": "Swiggy", "date": "2023-10-12", "reference_id": "3291011245", "balance_after": 15400.0}`
9. `HDFC Bank: खाता XX8291 से 15-अग-24 को UPI द्वारा Swiggy को Rs.340.00 डेबिट हुए। शेष Rs.8,450.20। संदर्भ 99281023।`
   - `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 340.0, "currency": "INR", "channel": "UPI", "account_last4": "8291", "counterparty": "Swiggy", "date": "2024-08-15", "reference_id": "99281023", "balance_after": 8450.2}`
10. `Kotak Bank: आपके खाता XX9012 से 14-Oct-23 को UPI के माध्यम से Rs.2,499.00 का भुगतान Amazon Pay को किया गया। उपलब्ध शेष Rs.15,200.00। Ref: 3291048821।`
   - `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 2499.0, "currency": "INR", "channel": "UPI", "account_last4": "9012", "counterparty": "Amazon Pay", "date": "2023-10-14", "reference_id": "3291048821", "balance_after": 15200.0}`

## v2_repilot_hinglish_30 (`ds=a5435c4f-8eea-467d-a0b6-1c2b886f1899`, `clean=19/30`, `fails={'schema_fail': 11}`, `norms={}`)

1. `HDFC Bank: Aapke A/c XX9012 se 12-Aug-24 ko UPI ke zariye Amazon India ko Rs.2,499.00 pay kiya gaya. Bal: Rs.15,200.50. Ref: 4012938410.`
   - `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 2499.0, "currency": "INR", "channel": "UPI", "account_last4": "9012", "counterparty": "Amazon India", "date": "2024-08-12", "reference_id": "4012938410", "balance_after": 15200.5}`
2. `SBI A/c XX9902 me IMPS se Rs.15,000.00 credit hua on 05-Feb-24. Ref SBI77201. Bal Rs.1,20,000.00.`
   - `{"result": "parsed", "reason": null, "txn_type": "credit", "amount": 15000.0, "currency": "INR", "channel": "IMPS", "account_last4": "9902", "counterparty": null, "date": "2024-02-05", "reference_id": "SBI77201", "balance_after": 120000.0}`
3. `HDFC Bank: A/c XX7821 se 12-Mar-24 ko UPI se BigBasket ko Rs.2,450.00 debit hua. Bal Rs.45,200.50. Ref 88291044.`
   - `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 2450.0, "currency": "INR", "channel": "UPI", "account_last4": "7821", "counterparty": "BigBasket", "date": "2024-03-12", "reference_id": "88291044", "balance_after": 45200.5}`
4. `PhonePe: A/c XX4455 se Rs.1,200 debit hua UPI se 'Electric Board' ko on 01-May-24. Bal Rs.8,900. Ref PH11223344.`
   - `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 1200, "currency": "INR", "channel": "UPI", "account_last4": "4455", "counterparty": "Electric Board", "date": "2024-05-01", "reference_id": "PH11223344", "balance_after": 8900}`
5. `Axis Bank: A/c XX5567 se 28-Jan ko IMPS se Rs.5,000 debit hua merchant 'Reliance Trends' ko. Bal Rs.12,340. Ref AX990011.`
   - `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 5000, "currency": "INR", "channel": "IMPS", "account_last4": "5567", "counterparty": "Reliance Trends", "date": null, "reference_id": "AX990011", "balance_after": 12340}`
6. `Kotak Mahindra: Aapke Card XX9988 par Rs.450 ka fuel surcharge debit hua on 14-Apr-24. Bal limit kam hua. Ref KT554433.`
   - `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 450, "currency": "INR", "channel": null, "account_last4": "9988", "counterparty": null, "date": "2024-04-14", "reference_id": "KT554433", "balance_after": null}`
7. `HDFC Bank: A/c XX8821 se 14-Oct-24 ko UPI se Blinkit ko Rs.845.00 debit hua. Bal Rs.32,100.50. Ref 77291044.`
   - `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 845.0, "currency": "INR", "channel": "UPI", "account_last4": "8821", "counterparty": "Blinkit", "date": "2024-10-14", "reference_id": "77291044", "balance_after": 32100.5}`
8. `ICICI Bank: A/c XX4410 me Rs.12,000.00 credit hua via NEFT on 05-Sep-24. Sender: Rahul Sharma. Ref: ICIC99210. Bal: Rs.45,000.00`
   - `{"result": "parsed", "reason": null, "txn_type": "credit", "amount": 12000.0, "currency": "INR", "channel": "NEFT", "account_last4": "4410", "counterparty": "Rahul Sharma", "date": "2024-09-05", "reference_id": "ICIC99210", "balance_after": 45000.0}`
9. `HDFC Bank: A/c XX8821 se 12-Mar-24 ko UPI se BigBasket ko Rs.2,450 debit hua. Bal Rs.45,200. Ref 99887766.`
   - `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 2450, "currency": "INR", "channel": "UPI", "account_last4": "8821", "counterparty": "BigBasket", "date": "2024-03-12", "reference_id": "99887766", "balance_after": 45200}`
10. `Axis Bank Alert: A/c XX3321 se 28-Jan ko ATM se Rs.5,000 nikale gaye. Bal Rs.22,100. Ref AX8821.`
   - `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 5000, "currency": "INR", "channel": "ATM", "account_last4": "3321", "counterparty": null, "date": null, "reference_id": "AX8821", "balance_after": 22100}`

## v2_repilot_failed_hardneg_30 (`ds=508271c7-5e07-4364-9603-2583274864aa`, `clean=2/30`, `fails={'schema_fail': 28}`, `norms={}`)

1. `Axis Bank: UPI payment of Rs.1,200.00 to Rahul Sharma from A/c XX1109 on 14-Nov failed. Ref ID: AXIS99201. Please retry later.`
   - `{"result": "parsed", "txn_type": "failed", "amount": 1200.0, "currency": "INR", "date": null, "counterparty": "Rahul Sharma", "account_last4": "1109", "reference_id": "AXIS99201", "channel": "UPI", "balance_after": null}`
2. `HDFC Bnk: UPI txn of Rs.4,500.00 to Zomato from A/c XX8821 on 12-Mar-24 failed. Amount will be reversed. Ref HD77291.`
   - `{"result": "parsed", "reason": null, "txn_type": "failed", "amount": 4500.0, "currency": "INR", "channel": "UPI", "account_last4": "8821", "counterparty": "Zomato", "date": "2024-03-12", "reference_id": "HD77291", "balance_after": null}`

## v2_repilot_seen_banks_30 (`ds=8a9286be-ad63-42e1-b7e8-e75713c0360d`, `clean=17/30`, `fails={'schema_fail': 13}`, `norms={}`)

1. `PhonePe: Rs.1,500.00 sent to 9876543210@ybl on 20-Dec-24. UPI Ref: 88776655. Bal Rs.9,800.00.`
   - `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 1500.0, "currency": "INR", "channel": "UPI", "account_last4": null, "counterparty": "9876543210@ybl", "date": "2024-12-20", "reference_id": "88776655", "balance_after": 9800.0}`
2. `PNB: A/c XX4492 debited Rs.1,250.00 on 26-JAN via UPI to Swiggy. Ref PNB9921. Bal Rs.45,300.00.`
   - `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 1250.0, "currency": "INR", "channel": "UPI", "account_last4": "4492", "counterparty": "Swiggy", "date": null, "reference_id": "PNB9921", "balance_after": 45300.0}`
3. `Yes Bank: A/c XX3329 debited Rs.500.00 on 21-Oct-26 as SMS alert charge. Ref YES441. Avl Bal Rs.9,800.00. Not you? SMS HELP to 9XXXXXXXXX.`
   - `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 500.0, "currency": "INR", "channel": null, "account_last4": "3329", "counterparty": null, "date": "2026-10-21", "reference_id": "YES441", "balance_after": 9800.0}`
4. `PNB: A/c XX4429 debited Rs.1,250.00 on 12-Mar-24 via UPI to Kirana Store. Ref PNB9921. Bal Rs.45,200.00.`
   - `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 1250.0, "currency": "INR", "channel": "UPI", "account_last4": "4429", "counterparty": "Kirana Store", "date": "2024-03-12", "reference_id": "PNB9921", "balance_after": 45200.0}`
5. `Bank of Baroda: Rs.850.00 credited to A/c XX7788 on 05-Feb-24 from Suresh via UPI. Ref BOB3341. Bal Rs.22,100.00.`
   - `{"result": "parsed", "reason": null, "txn_type": "credit", "amount": 850.0, "currency": "INR", "channel": "UPI", "account_last4": "7788", "counterparty": "Suresh", "date": "2024-02-05", "reference_id": "BOB3341", "balance_after": 22100.0}`
6. `Yes Bank: Your A/c XX4412 is debited by Rs.500.00 on 12-Oct-23 towards Annual Maintenance Charges. Ref YS99210. Bal Rs.12,400.00.`
   - `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 500.0, "currency": "INR", "channel": null, "account_last4": "4412", "counterparty": null, "date": "2023-10-12", "reference_id": "YS99210", "balance_after": 12400.0}`
7. `Paytm: Rs.2,500.00 sent to Rahul Sharma via UPI. Ref No. 329910023110. Date 15-Nov. Transaction successful. Check balance in app.`
   - `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 2500.0, "currency": "INR", "channel": "UPI", "account_last4": null, "counterparty": "Rahul Sharma", "date": null, "reference_id": "329910023110", "balance_after": null}`
8. `PNB: A/c XX4421 debited Rs.2,500.00 on 12-Mar-24 via UPI to Rajesh Stores. Ref PNB9921. Bal Rs.14,200.00.`
   - `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 2500.0, "currency": "INR", "channel": "UPI", "account_last4": "4421", "counterparty": "Rajesh Stores", "date": "2024-03-12", "reference_id": "PNB9921", "balance_after": 14200.0}`
9. `Yes Bank: Your A/c XX4412 is debited by Rs.450.00 on 12-Oct-23 for Annual Maintenance Charges. Ref YES99210. Bal Rs.12,400.00.`
   - `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 450.0, "currency": "INR", "channel": null, "account_last4": "4412", "counterparty": null, "date": "2023-10-12", "reference_id": "YES99210", "balance_after": 12400.0}`
10. `Bank of Baroda: Rs.3,400.00 credited to A/c XX8812 on 15-Feb-24 from Rajesh Gupta via IMPS. Ref BOB5543. Bal Rs.12,800.00.`
   - `{"result": "parsed", "reason": null, "txn_type": "credit", "amount": 3400.0, "currency": "INR", "channel": "IMPS", "account_last4": "8812", "counterparty": "Rajesh Gupta", "date": "2024-02-15", "reference_id": "BOB5543", "balance_after": 12800.0}`

## v2_repilot_expand_hi_50 (`ds=ac0e5c04-4710-4dcd-9a4b-32573857bfb5`, `clean=0/100`, `fails={'bad_prompt_format': 100}`, `norms={}`)

