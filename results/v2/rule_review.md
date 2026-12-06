# v2 Normalization Rule Audit (`results/v2/rule_review.md`)

## 1. Sampled Rows for Rules > 5%

### `V2_DATE_YEARLESS_NULL` in `train_clean_v4_fixed.csv` (`n=11`, showing `11`)

1. **row 2168** | `date`: `"2023-10-13"` -> `null`
   - `A/c XX8812 mein Rs.1,200 credit hua hai via UPI. Sender: Rahul Verma. Bal: Rs.3,400. 13-Oct.`
2. **row 2100** | `date`: `"2023-10-12"` -> `null`
   - `Aapke khate XX9912 mein Rs.3,000 credit hua hai. Sender: S.K. Enterprises. Bal: Rs.14,200. 12-Oct.`
3. **row 2096** | `date`: `"2023-09-15"` -> `null`
   - `Mandate stop ho gaya XX8989 par. Amount Rs.1000. Beneficiary: INSURANCE CO. Date: 15-Sep.`
4. **row 2125** | `date`: `"2024-10-22"` -> `null`
   - `A/c XX7741 se Rs.2,000.00 debit hua hai via Card at Big Bazaar. Bal: Rs.18,000. 22/10.`
5. **row 2167** | `date`: `"2023-10-01"` -> `null`
   - `Mandate activate hua XX7788 par. Amount: Rs.500 monthly. Beneficiary: ELECTRIC BOARD. Start date: 01-Oct.`
6. **row 2147** | `date`: `"2023-10-14"` -> `null`
   - `Aapke A/c 2219 se Rs.2,000.00 debit hua hai via UPI. Receiver: Zomato. Balance: Rs.15,600. Date 14/10.`
7. **row 2145** | `date`: `"2023-10-15"` -> `null`
   - `A/c XX2288 mein Rs.10,000 credit hua hai. Sender: HDFC Bank. Bal: Rs.25,000. 15-Oct.`
8. **row 2160** | `date`: `"2023-11-01"` -> `null`
   - `Mandate active XX4747 par. Rs.800 monthly. Beneficiary: GYM MEMBERSHIP. Start: 01-Nov.`
9. **row 2113** | `date`: `"2023-10-21"` -> `null`
   - `A/c XX3301 se Rs.1,000.00 debit hua hai via UPI. Receiver: Swiggy. Bal: Rs.8,900. 21-Oct.`
10. **row 2124** | `date`: `"2023-10-19"` -> `null`
   - `Aapke A/c 1123 se Rs.4,000 debit hua hai via UPI. Receiver: Amazon Pay. Bal: Rs.11,000. Date 19/10.`
11. **row 2159** | `date`: `"2023-10-20"` -> `null`
   - `Aapke A/c XX3310 se Rs.450.00 debit hua hai via UPI. Receiver: Jio. Bal: Rs.3,100. 20/10.`

### `V2_DATE_YEARLESS_NULL` in `dev.jsonl` (`n=17`, showing `17`)

1. **row 41** | `date`: `"2024-01-06"` -> `null`
   - `Cash deposit of Rs 3000.00 in XX1122 at ATM NAGPUR on 06-JAN. Balance Rs 16000.00.`
2. **row 23** | `date`: `"2023-10-15"` -> `null`
   - `Your A/c XX1123 is debited with Rs 890.50 on 15-OCT at ATM MUMBAI. Balance Rs 2100.00. Ref 7732.`
3. **row 296** | `date`: `"2024-02-04"` -> `null`
   - `04-FEB को NETBANKING रिवर्सल के माध्यम से XX8899 में 240.00 रुपये का रिफंड जमा किया गया। शेष राशि 7200.00 रुपये है।`
4. **row 63** | `date`: `"2023-10-12"` -> `null`
   - `INR 750 debited from A/c XX1133 via ATM at SBI on 12-OCT. Avl Bal INR 2250. Ref ATM2310124433.`
5. **row 219** | `date`: `"2023-10-11"` -> `null`
   - `INR 450 debited from A/c XX9911 via UPI to ZOMATO on 11-OCT. Avl Bal INR 1550. Ref UPI2310127788.`
6. **row 177** | `date`: `"2024-01-27"` -> `null`
   - `Cash deposit of Rs 4500.00 in XX4455 at BRANCH AHMEDABAD on 27-JAN. Balance Rs 23000.00.`
7. **row 180** | `date`: `"2024-01-05"` -> `null`
   - `Debit of Rs 24000.00 from XX9900 via NETBANKING to HOSPITAL on 05-JAN. Bal Rs 11000.00.`
8. **row 246** | `date`: `"2024-02-03"` -> `null`
   - `Mandate execution of Rs 4800.00 from XX7788 for INTERNET BILL on 03-FEB. Balance Rs 17000.00.`
9. **row 191** | `date`: `"2024-01-30"` -> `null`
   - `Acct XX2233 debited Rs 2600.00 via NEFT to VENDOR XYZ ref 667788 on 30-JAN. Bal Rs 10500.00.`
10. **row 206** | `date`: `"2023-10-16"` -> `null`
   - `Rs 250.00 credited to XX3344 via IMPS from FRIEND PAY on 16-OCT. Available balance Rs 980.00.`
11. **row 103** | `date`: `"2023-10-25"` -> `null`
   - `INDBK Credited Rs.2450.00 to A/c 8821 on 25-OCT via UPI-REF882910. Avail Bal Rs.18,330.50.`
12. **row 113** | `date`: `"2024-01-03"` -> `null`
   - `Mandate execution of Rs 4500.00 from XX7788 for WATER BILL on 03-JAN. Balance Rs 12000.00.`
13. **row 65** | `date`: `"2024-01-17"` -> `null`
   - `Cash withdrawal of Rs 2500.00 from XX7788 at AMT RANCHI on 17-JAN. Balance Rs 11500.00.`
14. **row 145** | `date`: `"2024-01-12"` -> `null`
   - `Your A/c XX1122 is debited with Rs 420.00 on 12-JAN at ATM PATNA. Balance Rs 2100.00. Ref 3344.`
15. **row 189** | `date`: `"2023-10-25"` -> `null`
   - `Rs 4500 debited from A/c xx7812 via UPI to MERCHANT XYZ on 25-Oct. Avail bal Rs 12340. Ref UPI/231025/889900`
16. **row 233** | `date`: `"2024-02-04"` -> `null`
   - `Refund of Rs 240.00 credited to XX8899 via NETBANKING reversal on 04-FEB. Balance Rs 7200.00.`
17. **row 45** | `date`: `"2024-02-01"` -> `null`
   - `आपका खाता XX4455 01-FEB को ATM GUWAHATI पर Rs 380.00 से नामांकित किया गया है। शेष राशि Rs 2400.00 है। संदर्भ 9900।`

### `V2_DATE_YEARLESS_NULL` in `dev2.jsonl` (`n=3`, showing `3`)

1. **row 15** | `date`: `"2023-10-24"` -> `null`
   - `A/c XX1102 debited for Rs 250.00 on 24-Oct. UPI Ref: 311029384. Paid to 'Tea Stall'. Bal: Rs 1,100`
2. **row 30** | `date`: `"2023-10-18"` -> `null`
   - `A/c XX9012 debited for Rs 1,500.00. Txn: 321098765. Amt: 1,500.00. Card: 4412. Date: 18-Oct.`
3. **row 16** | `date`: `"2023-10-15"` -> `null`
   - `A/c XX8812 debited for ₹1,200.00 on 15-Oct. VPA: shop@upi. Ref: 3110293847. Bal: ₹10,450.00`

### `V2_CP_ATM_OR_BANK_NULL` in `dev.jsonl` (`n=17`, showing `17`)

1. **row 101** | `counterparty`: `"ATM BHOPAL"` -> `null`
   - `Your A/c XX7788 is debited with Rs 550.00 on 22-JAN at ATM BHOPAL. Balance Rs 3700.00. Ref 7788.`
2. **row 73** | `counterparty`: `"ATM withdrawal"` -> `null`
   - `A/c XX4455 debited for INR 1,100.00 on 15-May-24 09:00 via ATM withdrawal. Ref: ATM10293. Bal: INR 9,800.00`
3. **row 17** | `counterparty`: `"ICICI"` -> `null`
   - `INR 250 debited from A/c XX3388 via ATM at ICICI on 12-OCT. Avl Bal INR 1750. Ref ATM2310125566.`
4. **row 23** | `counterparty`: `"ATM MUMBAI"` -> `null`
   - `Your A/c XX1123 is debited with Rs 890.50 on 15-OCT at ATM MUMBAI. Balance Rs 2100.00. Ref 7732.`
5. **row 145** | `counterparty`: `"ATM PATNA"` -> `null`
   - `Your A/c XX1122 is debited with Rs 420.00 on 12-JAN at ATM PATNA. Balance Rs 2100.00. Ref 3344.`
6. **row 45** | `counterparty`: `"ATM GUWAHATI"` -> `null`
   - `आपका खाता XX4455 01-FEB को ATM GUWAHATI पर Rs 380.00 से नामांकित किया गया है। शेष राशि Rs 2400.00 है। संदर्भ 9900।`
7. **row 14** | `counterparty`: `"HDFC Bank"` -> `null`
   - `Dear Customer, your A/c XX3301 has been credited with INR 45,000.00 via NEFT from HDFC Bank. Date: 14-Oct-23. Ref: N230012841`
8. **row 209** | `counterparty`: `"ATM withdrawal"` -> `null`
   - `A/c XX4451 debited for Rs.1,500.00 on 10-Mar-24 11:00 via ATM withdrawal. Ref: ATM22019. Balance: Rs.14,200.00`
9. **row 59** | `counterparty`: `"ATM BHOPAL"` -> `null`
   - `आपका खाता XX7788 22-JAN को ATM BHOPAL पर Rs 550.00 से नामांकित हुआ है। शेष राशि Rs 3700.00 है। संदर्भ 7788।`
10. **row 78** | `counterparty`: `"ATM withdrawal at Mumbai Central"` -> `null`
   - `Your A/c x7712 is debited by Rs 5,000.00 for ATM withdrawal at Mumbai Central on 22-Oct-23. Avail Bal: Rs 8,900.00`
11. **row 168** | `counterparty`: `"ATM ID 99210"` -> `null`
   - `खाता XX8821 से 10-अक्टूबर-23 22:15 बजे ATM ID 99210 पर 500.00 रुपये नामांकित किए गए। संदर्भ: 10293847। उपलब्ध शेष: INR 15,300.00`
12. **row 172** | `counterparty`: `"ATM withdrawal"` -> `null`
   - `Your A/c XX8812 has been debited for INR 1,200.00 on 15-Oct-23 via ATM withdrawal. Ref: ATM99210. Bal: INR 11,000.00`
13. **row 34** | `counterparty`: `"HDFC Bank"` -> `null`
   - `Your A/c xx5512 is credited with Rs 45,000.00 on 07-Nov-23 via NEFT from HDFC Bank. Ref: N99102384. Bal: Rs 50,000.00`
14. **row 132** | `counterparty`: `"ATM ID 99210"` -> `null`
   - `Rs 500.00 debited from A/c XX8821 at ATM ID 99210 on 10-Oct-23 22:15. Ref: 10293847. Avail Bal: INR 15,300.00`
15. **row 6** | `counterparty`: `"HDFC BANK"` -> `null`
   - `INR 150 debited from A/c XX7788 via ATM at HDFC BANK on 10-OCT. Avl Bal INR 4500. Ref ATM2310129988.`
16. **row 63** | `counterparty`: `"SBI"` -> `null`
   - `INR 750 debited from A/c XX1133 via ATM at SBI on 12-OCT. Avl Bal INR 2250. Ref ATM2310124433.`
17. **row 164** | `counterparty`: `"ICICI"` -> `null`
   - `12-अक्टूबर को ICICI के ATM से खाता XX3388 से INR 250 नामांकित किए गए। शेष राशि INR 1750। संदर्भ ATM2310125566।`

## 2. Precision Check: `V2_DATE_YEARLESS_NULL`

- Total `V2_DATE_YEARLESS_NULL` changes: `31`
- **False matches (message actually contains a date WITH a year):** `0`

## 3. Precision Check: `V2_CP_ATM_OR_BANK_NULL`

| Nulled `counterparty` (`old_value`) | Count |
|---|---:|
| `"HDFC Bank"` | 10 |
| `"ATM withdrawal"` | 4 |
| `"ATM ID 4421"` | 2 |
| `"ATM AXIS BANGALORE"` | 2 |
| `"ATM SBI DELHI"` | 2 |
| `"ATM Withdrawal"` | 2 |
| `"ICICI"` | 2 |
| `"ATM BHOPAL"` | 2 |
| `"ATM ID 99210"` | 2 |
| `"ICICI Bank"` | 1 |
| `"ATM-Sbi-Mumbai"` | 1 |
| `"ATM BANDRA"` | 1 |
| `"ATM ICICI HYD"` | 1 |
| `"ATM AXIS PUNE"` | 1 |
| `"ATM POWAI"` | 1 |
| `"ATM AXIS BLR"` | 1 |
| `"ATM COLABA"` | 1 |
| `"ATM IND JAIPUR"` | 1 |
| `"ATM ALLAHABAD PATNA"` | 1 |
| `"ATM CANARA HYD"` | 1 |
| `"ATM GOREGAON"` | 1 |
| `"ATM ICICI MUMBAI"` | 1 |
| `"ATM VIJAYA LUCKNOW"` | 1 |
| `"ATM BOB KOLKATA"` | 1 |
| `"ATM BORIVALI"` | 1 |
| `"ATM UNION PUNE"` | 1 |
| `"ATM HDFC KORAMANGALA"` | 1 |
| `"ATM VASHI"` | 1 |
| `"ATM CANARA JAIPUR"` | 1 |
| `"ATM at Sector 15 Gurgaon"` | 1 |
| `"ATM KORAT SURAT"` | 1 |
| `"XX6565"` | 1 |
| `"ATM Charge"` | 1 |
| `"XX2525"` | 1 |
| `"HDFC BANK"` | 1 |
| `"ATM MUMBAI"` | 1 |
| `"ATM GUWAHATI"` | 1 |
| `"SBI"` | 1 |
| `"ATM withdrawal at Mumbai Central"` | 1 |
| `"ATM PATNA"` | 1 |

## 4. Sampled Rows & Precision Checks: Other Rules (up to 10 each)

### `V2_ACCT_CARD_OR_MASKED` (`n=37`, showing `10`)

1. **`train_clean_v4_fixed.csv` row 2104** | `account_last4`: `null` -> `"3344"`
   - `Rs.750 CARD se debit hua XX3344 se. Merchant: AMAZON IN. Shesh: Rs.8900. Ref: TXN445566.`
2. **`train_clean_v4_fixed.csv` row 190** | `account_last4`: `null` -> `"6677"`
   - `Refund of INR 450.00 to card 6677 on 13-Apr-24. Ref REF1122. Balance Rs.5,600.50.`
3. **`train_clean_v4_fixed.csv` row 491** | `account_last4`: `null` -> `"3344"`
   - `Refund Rs.3,200.00 to card 3344 on 07-Apr-24. Ref REF7721. Balance Rs.67,800.00.`
4. **`train_clean_v4_fixed.csv` row 2086** | `account_last4`: `null` -> `"1010"`
   - `Aapke XX1010 se Rs.450 CARD se kata. Merchant: STARBUCKS. Shesh: Rs.7800. Ref: TXN55443322.`
5. **`train_clean_v4_fixed.csv` row 434** | `account_last4`: `null` -> `"4142"`
   - `Refund INR 600.00 to card 4142 on 01-May-24. Ref REF8899. Balance Rs.8,900.00.`
6. **`train_clean_v4_fixed.csv` row 184** | `account_last4`: `null` -> `"8822"`
   - `Refund of Rs. 300 credited to card ending 8822 on 09/09/24. Ref: RFD3321. Merchant: ZOMATO. Bal: Rs. 12,450.00`
7. **`train_clean_v4_fixed.csv` row 104** | `account_last4`: `null` -> `"6566"`
   - `Refund Rs.920.00 to card 6566 on 13-May-24. Ref REF4455. Balance Rs.14,200.00.`
8. **`train_clean_v4_fixed.csv` row 688** | `account_last4`: `null` -> `"5512"`
   - `Txn Failed: Your attempt to pay ₹2,499.00 to Netflix via CARD ending 5512 on 2023-12-01 was unsuccessful.`
9. **`train_clean_v4_fixed.csv` row 232** | `account_last4`: `null` -> `"2930"`
   - `Refund Rs.2,100.00 to card 2930 on 25-Apr-24. Ref REF6677. Balance Rs.12,300.00.`
10. **`dev.jsonl` row 253** | `account_last4`: `null` -> `"8899"`
   - `UPI payment of Rs 60.00 failed from XX8899. Network issue. Retry later.`

### `V2_RES_HOLD_UNCERTAIN` (`n=10`, showing `10`)

1. **`dev.jsonl` row 53** | `result`: `"not_transaction"` -> `"uncertain"`
   - `Amount of Rs.2,000.00 is on hold in A/c XX3310 for verification. Ref: HOLD99102.`
2. **`train_clean_v4_fixed.csv` row 543** | `result`: `"parsed"` -> `"uncertain"`
   - `IDFC First: Balance in A/c 4455 is Rs. 3,100.25 as on 12-Aug-24. Debit of INR 500 pending. Please fund account.`
3. **`train_clean_v4_fixed.csv` row 1677** | `result`: `"parsed"` -> `"uncertain"`
   - `27-मई-24 को खाता 2234 में ₹ 675.00 का रिफंड जमा किया गया। संदर्भ 773829। वापसी प्रसंस्करण पूर्ण। शेष राशि रु. 11,200.50।`
4. **`dev.jsonl` row 169** | `result`: `"not_transaction"` -> `"uncertain"`
   - `Dear User, the scheduled payment of Rs 2,000.00 to LIC is pending due to insufficient funds in A/c 1102.`
5. **`train_clean_v4_fixed.csv` row 200** | `result`: `"parsed"` -> `"uncertain"`
   - `Refund of ₹ 675.00 credited to A/c 2234 on 27-May-24. Ref 773829. Return processing complete. Bal Rs.11,200.50.`
6. **`dev.jsonl` row 276** | `result`: `"not_transaction"` -> `"uncertain"`
   - `प्रिय उपयोगकर्ता, खाता 1102 में अपर्याप्त राशि होने के कारण LIC को Rs 2,000.00 का निर्धारित भुगतान लंबित है।`
7. **`train_clean_v4_fixed.csv` row 668** | `result`: `"parsed"` -> `"uncertain"`
   - `Your A/C 1212 balance is Rs.78,450.50 as on 16/04/24. No pending transactions.`
8. **`dev2.jsonl` row 11** | `result`: `"parsed"` -> `"uncertain"`
   - `UPI Txn of ₹500.00 to 'chai-wallah@upi' is processing. We will notify you once completed. Ref: 31229011`
9. **`dev2.jsonl` row 31** | `result`: `"parsed"` -> `"uncertain"`
   - `UPI Transaction of ₹850.00 to Swiggy is PENDING. It will be updated once the merchant confirms. Ref: 400211987654`
10. **`dev.jsonl` row 139** | `result`: `"not_transaction"` -> `"uncertain"`
   - `लंबित: XX5566 में ₹13000.00 का इनवर्ड रिमिटेंस। प्रसंस्करण समय 24 घंटे।`

### `V2_CP_MERCHANT_TAG` (`n=4`, showing `4`)

1. **`dev.jsonl` row 142** | `counterparty`: `null` -> `"Tea Stall"`
   - `TXN:UPI|DR|INR 45.00|AC:XX1122|MERCHANT:Tea Stall|DT:15-05-24|REF:UPI887766|BAL:450`
2. **`dev.jsonl` row 116** | `counterparty`: `null` -> `"TATA_PLAY"`
   - `TXN:UPI|DR|INR 15.00|AC:XX0012|MERCHANT:TATA_PLAY|DT:22-03-24|REF:88990011|BAL:10500.00`
3. **`dev.jsonl` row 86** | `counterparty`: `null` -> `"Myntra"`
   - `TXN:IMPS|DR|INR 2200|AC:XX6677|MERCHANT:Myntra|DT:17-05-24|REF:6677889900|BAL:21300`
4. **`dev.jsonl` row 222** | `counterparty`: `null` -> `"Amazon Pay"`
   - `TXN:IMPS|DR|INR 15000|AC:XX4455|MERCHANT:Amazon Pay|DT:14-05-24|REF:9988776655|BAL:45200`

