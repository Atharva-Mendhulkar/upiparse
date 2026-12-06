# v2 Strict Error Re-Bucketing (`dev.jsonl` + `dev2.jsonl`)

Total wrong records: `96` / `362`

| Bucket | Count | % of Wrong | % of All |
|---|---:|---:|---:|
| (a) true copy error | 1 | 1.0% | 0.3% |
| (b) convention disagreement | 28 | 29.2% | 7.7% |
| (c) gold is wrong under LABELING_GUIDE.md | 15 | 15.6% | 4.1% |
| (d) genuinely ambiguous message | 19 | 19.8% | 5.2% |
| (e) model wrong | 33 | 34.4% | 9.1% |

## (a) true copy error (`n=1`)

**1. [dev | en | verbose_credit]** Diff: `reference_id: 'REF882910' -> 'UPI-REF882910'`
- **Message:** `INDBK Credited Rs.2450.00 to A/c 8821 on 25-OCT via UPI-REF882910. Avail Bal Rs.18,330.50.`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "credit", "amount": 2450.0, "currency": "INR", "channel": "UPI", "account_last4": "8821", "counterparty": null, "date": "2023-10-25", "reference_id": "REF882910", "balance_after": 18330.5}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "credit", "amount": 2450.0, "currency": "INR", "channel": "UPI", "account_last4": "8821", "counterparty": null, "date": "2023-10-25", "reference_id": "UPI-REF882910", "balance_after": 18330.5}`


## (b) convention disagreement (`n=28`)

**1. [dev | en | classic_debit]** Diff: `date: None -> '2024-01-26'`
- **Message:** `Debit of Rs 21000.00 from XX3344 via NETBANKING to FURNITURE MART on 26-JAN. Bal Rs 5000.00.`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 21000.0, "currency": "INR", "channel": "NETBANKING", "account_last4": "3344", "counterparty": "FURNITURE MART", "date": null, "reference_id": null, "balance_after": 5000.0}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 21000.0, "currency": "INR", "channel": "NETBANKING", "account_last4": "3344", "counterparty": "FURNITURE MART", "date": "2024-01-26", "reference_id": null, "balance_after": 5000.0}`

**2. [dev | en | classic_debit]** Diff: `date: None -> '2023-10-20'`
- **Message:** `Debit of Rs 6200.00 from XX2211 via NETBANKING to VENDOR LTD on 20-OCT. Bal Rs 8900.00.`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 6200.0, "currency": "INR", "channel": "NETBANKING", "account_last4": "2211", "counterparty": "VENDOR LTD", "date": null, "reference_id": null, "balance_after": 8900.0}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 6200.0, "currency": "INR", "channel": "NETBANKING", "account_last4": "2211", "counterparty": "VENDOR LTD", "date": "2023-10-20", "reference_id": null, "balance_after": 8900.0}`

**3. [dev | en | classic_debit]** Diff: `channel: None -> 'OTHER'`
- **Message:** `A/c XX4102 debited for Rs.1,200... Ref: N23101400912... Bal: Rs.45,210`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 1200, "currency": "INR", "channel": null, "account_last4": "4102", "counterparty": null, "date": null, "reference_id": "N23101400912", "balance_after": 45210}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 1200.0, "currency": "INR", "channel": "OTHER", "account_last4": "4102", "counterparty": null, "date": null, "reference_id": "N23101400912", "balance_after": 45210.0}`

**4. [dev | en | hard_negatives]** Diff: `counterparty: None -> 'IKEA', balance_after: None -> 20000.0`
- **Message:** `Credit Card XX1100: Rs.12,000.00 spent at IKEA on 30-May-24. Ref: 9910234. Available limit: Rs.20,000.00`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 12000.0, "currency": "INR", "channel": "CARD", "account_last4": null, "counterparty": null, "date": "2024-05-30", "reference_id": "9910234", "balance_after": null}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 12000.0, "currency": "INR", "channel": "CARD", "account_last4": null, "counterparty": "IKEA", "date": "2024-05-30", "reference_id": "9910234", "balance_after": 20000.0}`

**5. [dev | en | hard_negatives]** Diff: `account_last4: None -> '9900'`
- **Message:** `Transaction failed for Rs 4100.00 on XX9900 due to wrong PIN. Balance unchanged.`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "failed", "amount": 4100.0, "currency": "INR", "channel": null, "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "failed", "amount": 4100.0, "currency": "INR", "channel": null, "account_last4": "9900", "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`

**6. [dev | en | atm_withdrawal]** Diff: `counterparty: None -> 'ATM NAGPUR'`
- **Message:** `Cash deposit of Rs 3000.00 in XX1122 at ATM NAGPUR on 06-JAN. Balance Rs 16000.00.`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "credit", "amount": 3000.0, "currency": "INR", "channel": "ATM", "account_last4": "1122", "counterparty": null, "date": "2024-01-06", "reference_id": null, "balance_after": 16000.0}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "credit", "amount": 3000.0, "currency": "INR", "channel": "ATM", "account_last4": "1122", "counterparty": "ATM NAGPUR", "date": "2024-01-06", "reference_id": null, "balance_after": 16000.0}`

**7. [dev | hi | hindi_devanagari]** Diff: `date: '2024-02-01' -> None`
- **Message:** `आपका खाता XX4455 01-FEB को ATM GUWAHATI पर Rs 380.00 से नामांकित किया गया है। शेष राशि Rs 2400.00 है। संदर्भ 9900।`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 380.0, "currency": "INR", "channel": "ATM", "account_last4": "4455", "counterparty": "ATM GUWAHATI", "date": "2024-02-01", "reference_id": "9900", "balance_after": 2400.0}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 380.0, "currency": "INR", "channel": "ATM", "account_last4": "4455", "counterparty": "ATM GUWAHATI", "date": null, "reference_id": "9900", "balance_after": 2400.0}`

**8. [dev | en | atm_withdrawal]** Diff: `date: '2023-10-12' -> None`
- **Message:** `INR 750 debited from A/c XX1133 via ATM at SBI on 12-OCT. Avl Bal INR 2250. Ref ATM2310124433.`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 750.0, "currency": "INR", "channel": "ATM", "account_last4": "1133", "counterparty": "SBI", "date": "2023-10-12", "reference_id": "ATM2310124433", "balance_after": 2250.0}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 750.0, "currency": "INR", "channel": "ATM", "account_last4": "1133", "counterparty": "SBI", "date": null, "reference_id": "ATM2310124433", "balance_after": 2250.0}`

**9. [dev | en | atm_withdrawal]** Diff: `counterparty: 'ATM withdrawal' -> None`
- **Message:** `A/c XX4455 debited for INR 1,100.00 on 15-May-24 09:00 via ATM withdrawal. Ref: ATM10293. Bal: INR 9,800.00`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 1100.0, "currency": "INR", "channel": "ATM", "account_last4": "4455", "counterparty": "ATM withdrawal", "date": "2024-05-15", "reference_id": "ATM10293", "balance_after": 9800.0}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 1100.0, "currency": "INR", "channel": "ATM", "account_last4": "4455", "counterparty": null, "date": "2024-05-15", "reference_id": "ATM10293", "balance_after": 9800.0}`

**10. [dev | en | hard_negatives]** Diff: `account_last4: None -> '3344'`
- **Message:** `Transaction failed for Rs 5200.00 on XX3344 due to daily limit. Balance unchanged.`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "failed", "amount": 5200.0, "currency": "INR", "channel": null, "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "failed", "amount": 5200.0, "currency": "INR", "channel": null, "account_last4": "3344", "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`


## (c) gold is wrong under LABELING_GUIDE.md (`n=15`)

**1. [dev | en | hard_negatives]** Diff: `result: not_transaction -> parsed` | Gold issue: `not_transaction with reason='uncertain_sms'`
- **Message:** `Debit of Rs 16000.00 from XX6677 via UPI to ELECTRONICS STORE on 16-JAN. Bal Rs 8000.00.`
- **Gold:** `{"result": "not_transaction", "reason": "uncertain_sms", "txn_type": null, "amount": null, "currency": null, "channel": null, "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 16000.0, "currency": "INR", "channel": "UPI", "account_last4": "6677", "counterparty": "ELECTRONICS STORE", "date": "2024-01-16", "reference_id": null, "balance_after": 8000.0}`

**2. [dev | en | hard_negatives]** Diff: `result: not_transaction -> parsed` | Gold issue: `balance alert labelled not_transaction`
- **Message:** `Alert: Your A/c XX3341 balance is INR 1,200.50 as of 14-Nov-23. Please maintain minimum balance to avoid charges.`
- **Gold:** `{"result": "not_transaction", "reason": "Not a transaction message; this is a balance alert/service notification without a specific debit or credit event.", "txn_type": null, "amount": null, "currency": null, "channel": null, "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "balance_alert", "amount": null, "currency": "INR", "channel": null, "account_last4": "3341", "counterparty": null, "date": "2023-11-14", "reference_id": null, "balance_after": 1200.5}`

**3. [dev | hi | hard_negatives]** Diff: `result: not_transaction -> parsed` | Gold issue: `failed/declined transaction labelled not_transaction`
- **Message:** `UPI के माध्यम से 7800 INR का लेनदेन विफल रहा। राशि खाते से नामांकित नहीं हुई। कृपया पुनः प्रयास करें या लाभार्थी से जांच करें।`
- **Gold:** `{"result": "not_transaction", "reason": "लेनदेन विफल; राशि नामांकित नहीं हुई", "txn_type": null, "amount": null, "currency": null, "channel": null, "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "failed", "amount": 7800.0, "currency": "INR", "channel": "UPI", "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`

**4. [dev | en | hard_negatives]** Diff: `result: not_transaction -> parsed` | Gold issue: `hold/pending labelled not_transaction`
- **Message:** `Amount of Rs.2,000.00 is on hold in A/c XX3310 for verification. Ref: HOLD99102.`
- **Gold:** `{"result": "not_transaction", "reason": "uncertain_transaction", "txn_type": null, "amount": null, "currency": null, "channel": null, "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "balance_alert", "amount": 2000.0, "currency": "INR", "channel": null, "account_last4": "3310", "counterparty": null, "date": null, "reference_id": "HOLD99102", "balance_after": null}`

**5. [dev | hi | hard_negatives]** Diff: `result: not_transaction -> parsed` | Gold issue: `balance alert labelled not_transaction`
- **Message:** `14 जनवरी को गैस बिल के लिए XX4455 से 3800.00 रुपये का जनादेश निष्पादित करें। शेष राशि 14000.00 रुपये है।`
- **Gold:** `{"result": "not_transaction", "reason": "अनिश्चित SMS: संदेश में 'जनादेश निष्पादन' (Mandate execution) का उल्लेख है, जो एक पुष्टि किए गए, पोस्ट किए गए लेनदेन के बजाय एक अनुसूचित भविष्य की कार्रवाई या स्थायी निर्देश सूचना को इंगित कर सकता है। इसके अतिरिक्त, तारीख '14-JAN' में वर्ष का उल्लेख नहीं है, जिससे यह स्पष्ट नहीं होता कि यह एक पिछला पूरा हुआ लेनदेन है या एक भविष्य की अनुसूचित घटना।", "txn_type": null, "amount": null, "currency": null, "channel": null, "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "mandate", "amount": 3800.0, "currency": "INR", "channel": "OTHER", "account_last4": "4455", "counterparty": "गैस बिल", "date": "2024-01-14", "reference_id": null, "balance_after": 14000.0}`

**6. [dev | hi | hard_negatives]** Diff: `result: not_transaction -> parsed` | Gold issue: `failed/declined transaction labelled not_transaction`
- **Message:** `दुकान को Rs 2,500 का लेन-देन UPI के माध्यम से तकनीकी त्रुटि के कारण विफल रहा। संदर्भ: 102938... कृपया बाद में पुनः प्रयास करें।`
- **Gold:** `{"result": "not_transaction", "reason": "तकनीकी त्रुटि के कारण लेन-देन विफल रहा; कोई राशि नामांकित या जमा नहीं की गई।", "txn_type": null, "amount": null, "currency": null, "channel": null, "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "failed", "amount": 2500.0, "currency": "INR", "channel": "UPI", "account_last4": null, "counterparty": "दुकान", "date": null, "reference_id": "102938", "balance_after": null}`

**7. [dev | en | netbanking_compact]** Diff: `counterparty: None -> 'Myntra'` | Gold issue: `MERCHANT:<name> in text but counterparty=null`
- **Message:** `TXN:IMPS|DR|INR 2200|AC:XX6677|MERCHANT:Myntra|DT:17-05-24|REF:6677889900|BAL:21300`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 2200.0, "currency": "INR", "channel": "IMPS", "account_last4": "6677", "counterparty": null, "date": "2024-05-17", "reference_id": "6677889900", "balance_after": 21300.0}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 2200.0, "currency": "INR", "channel": "IMPS", "account_last4": "6677", "counterparty": "Myntra", "date": "2024-05-17", "reference_id": "6677889900", "balance_after": 21300.0}`

**8. [dev | en | netbanking_compact]** Diff: `counterparty: None -> 'TATA_PLAY'` | Gold issue: `MERCHANT:<name> in text but counterparty=null`
- **Message:** `TXN:UPI|DR|INR 15.00|AC:XX0012|MERCHANT:TATA_PLAY|DT:22-03-24|REF:88990011|BAL:10500.00`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 15.0, "currency": "INR", "channel": "UPI", "account_last4": "0012", "counterparty": null, "date": "2024-03-22", "reference_id": "88990011", "balance_after": 10500.0}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 15.0, "currency": "INR", "channel": "UPI", "account_last4": "0012", "counterparty": "TATA_PLAY", "date": "2024-03-22", "reference_id": "88990011", "balance_after": 10500.0}`

**9. [dev | hi | hard_negatives]** Diff: `result: not_transaction -> uncertain` | Gold issue: `hold/pending labelled not_transaction`
- **Message:** `लंबित: XX5566 में ₹13000.00 का इनवर्ड रिमिटेंस। प्रसंस्करण समय 24 घंटे।`
- **Gold:** `{"result": "not_transaction", "reason": "uncertain_transaction", "txn_type": null, "amount": null, "currency": null, "channel": null, "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`
- **Pred:** `{"result": "uncertain", "reason": "लेन-देन की दिशा और वास्तविक राशि अनुपलब्ध", "txn_type": null, "amount": null, "currency": null, "channel": null, "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`

**10. [dev | en | netbanking_compact]** Diff: `counterparty: None -> 'Tea Stall'` | Gold issue: `MERCHANT:<name> in text but counterparty=null`
- **Message:** `TXN:UPI|DR|INR 45.00|AC:XX1122|MERCHANT:Tea Stall|DT:15-05-24|REF:UPI887766|BAL:450`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 45.0, "currency": "INR", "channel": "UPI", "account_last4": "1122", "counterparty": null, "date": "2024-05-15", "reference_id": "UPI887766", "balance_after": 450.0}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 45.0, "currency": "INR", "channel": "UPI", "account_last4": "1122", "counterparty": "Tea Stall", "date": "2024-05-15", "reference_id": "UPI887766", "balance_after": 450}`


## (d) genuinely ambiguous message (`n=19`)

**1. [dev | en | hard_negatives]** Diff: `result: parsed -> uncertain`
- **Message:** `Rs.10,000.00 debited from A/c XX1122. Reference number is not available. Please contact bank.`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 10000.0, "currency": "INR", "channel": null, "account_last4": "1122", "counterparty": null, "date": null, "reference_id": "erence", "balance_after": null}`
- **Pred:** `{"result": "uncertain", "reason": "Missing reference number prevents verification", "txn_type": null, "amount": null, "currency": null, "channel": null, "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`

**2. [dev | hi | hard_negatives]** Diff: `result: not_transaction -> uncertain`
- **Message:** `खाता XX1122 से ₹10,000.00 नामांकित किए गए। संदर्भ संख्या उपलब्ध नहीं है। कृपया बैंक से संपर्क करें।`
- **Gold:** `{"result": "not_transaction", "reason": "अनिश्चित SMS: संदर्भ संख्या स्पष्ट रूप से अनुपलब्ध बताई गई है और उपयोगकर्ता को बैंक से संपर्क करने का निर्देश दिया गया है, जो सफल लेनदेन की पुष्टि के बजाय संभावित त्रुटि, अधूरे लेनदेन या सिस्टम समस्या को इंगित करता है।", "txn_type": null, "amount": null, "currency": null, "channel": null, "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`
- **Pred:** `{"result": "uncertain", "reason": "संदेशात्मक लेन-देने काशी है", "txn_type": null, "amount": null, "currency": null, "channel": null, "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`

**3. [dev | en | hard_negatives]** Diff: `result: parsed -> uncertain`
- **Message:** `Incomplete SMS: Credited INR 9000 to A/c XX2244. Source unidentifiable. Please verify with bank.`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "credit", "amount": 9000.0, "currency": "INR", "channel": null, "account_last4": "2244", "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`
- **Pred:** `{"result": "uncertain", "transaction_id": null, "amount": null, "currency": null, "date": null, "recipient": null, "reason": "Source unidentifiable in provided text", "txn_type": null, "channel": null, "account_last4": null, "counterparty": null, "reference_id": null, "balance_after": null}`

**4. [dev | en | ambiguous_uncertain]** Diff: `result: uncertain -> parsed`
- **Message:** `Dr 890.50 INR at ATM-HDFC ref A2910 on xx7732. Bal 5,600. Failed? No, success. Parse the debit channel and final balance.`
- **Gold:** `{"result": "uncertain", "reason": "Uncertain transaction status due to conflicting indicators ('Failed?' vs 'success') and ambiguous date format ('xx7732')", "txn_type": null, "amount": null, "currency": null, "channel": null, "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 890.5, "currency": "INR", "channel": "ATM", "account_last4": "7732", "counterparty": "ATM-HDFC", "date": null, "reference_id": "A2910", "balance_after": 5600.0}`

**5. [dev | en | ambiguous_uncertain]** Diff: `result: uncertain -> parsed`
- **Message:** `UPI payment of Rs 150.00 failed from XX6655. Transaction pending. Balance Rs 4500.00.`
- **Gold:** `{"result": "uncertain", "reason": "Transaction status is uncertain: payment failed and marked as pending with unclear finality", "txn_type": null, "amount": null, "currency": null, "channel": null, "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "failed", "amount": 150.0, "currency": "INR", "channel": "UPI", "account_last4": "6655", "counterparty": "XX6655", "date": null, "reference_id": null, "balance_after": 4500.0}`

**6. [dev | en | ambiguous_uncertain]** Diff: `result: uncertain -> not_transaction`
- **Message:** `Your A/c XX2218 is currently under a temporary hold. Please visit your nearest branch with valid KYC documents to resolve this immediately.`
- **Gold:** `{"result": "uncertain", "reason": "Service alert regarding account hold, not a transaction", "txn_type": null, "amount": null, "currency": null, "channel": null, "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`
- **Pred:** `{"result": "not_transaction", "reason": "message indicates account hold status", "txn_type": null, "amount": null, "currency": null, "channel": null, "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`

**7. [dev | en | hard_negatives]** Diff: `result: parsed -> uncertain`
- **Message:** `A/c 7712 credited with Rs 1,000.00. However, a dispute is raised for Rs 1,000.00. Ref: 4410293`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "credit", "amount": 1000.0, "currency": "INR", "channel": null, "account_last4": "7712", "counterparty": null, "date": null, "reference_id": "4410293", "balance_after": null}`
- **Pred:** `{"result": "uncertain", "transaction_id": null, "amount": null, "currency": null, "date": null, "merchant": null, "reason": "Dispute prevents finalizing transaction", "txn_type": null, "channel": null, "account_last4": null, "counterparty": null, "reference_id": null, "balance_after": null}`

**8. [dev | en | ambiguous_uncertain]** Diff: `result: uncertain -> parsed`
- **Message:** `Transaction of Rs 1,200.00 via UPI Ref 391028371029 failed on 12-Nov. Amount will be refunded to A/c XX1102 within 3-5 days.`
- **Gold:** `{"result": "uncertain", "reason": "Transaction failed; no funds debited or credited yet. Refund is pending.", "txn_type": null, "amount": null, "currency": null, "channel": null, "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "failed", "amount": 1200.0, "currency": "INR", "channel": "UPI", "account_last4": "1102", "counterparty": null, "date": null, "reference_id": "391028371029", "balance_after": null}`

**9. [dev | en | hard_negatives]** Diff: `result: parsed -> uncertain`
- **Message:** `Your fixed deposit of INR 50000 has matured. Principal and interest credited to A/c XX8899.`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "credit", "amount": 50000.0, "currency": "INR", "channel": null, "account_last4": "8899", "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`
- **Pred:** `{"result": "uncertain", "transaction_id": null, "amount": null, "date": null, "account_number": null, "reason": "Matured deposit confirmation lacks transaction details", "txn_type": null, "currency": null, "channel": null, "account_last4": null, "counterparty": null, "reference_id": null, "balance_after": null}`

**10. [dev | en | hard_negatives]** Diff: `result: not_transaction -> uncertain`
- **Message:** `Mandate active: Rs 500/month to MUTUALFUND from xx3321. Next date 01/11. How do we categorize this recurring instruction in the schema?`
- **Gold:** `{"result": "not_transaction", "reason": "This is a mandate activation notification for a future recurring instruction, not an immediate or completed transaction.", "txn_type": null, "amount": null, "currency": null, "channel": null, "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`
- **Pred:** `{"result": "uncertain", "transaction_id": null, "amount": null, "currency": null, "date": null, "merchant": null, "reason": "Ambiguous categorization due to missing context", "txn_type": null, "channel": null, "account_last4": null, "counterparty": null, "reference_id": null, "balance_after": null}`


## (e) model wrong (`n=33`)

**1. [dev | hi | hard_negatives]** Diff: `result: not_transaction -> parsed`
- **Message:** `खाता XX5501 से 12-अक्टूबर-23 को मासिक SMS शुल्क के लिए INR 500.00 नामांकित किए गए। शेष: INR 14,200.00। संदर्भ: CHG99102`
- **Gold:** `{"result": "not_transaction", "reason": "मासिक शुल्क के लिए सेवा अलर्ट, कोई मानक वित्तीय लेनदेन नहीं", "txn_type": null, "amount": null, "currency": null, "channel": null, "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 500.0, "currency": "INR", "channel": "OTHER", "account_last4": "5501", "counterparty": "मासिक SMS शुल्क", "date": "2023-10-12", "reference_id": "CHG99102", "balance_after": 14200.0}`

**2. [dev | hi | hard_negatives]** Diff: `account_last4: None -> '9900', date: None -> '2023-10-19', balance_after: None -> 5600.0`
- **Message:** `19-OCT को CARD reversal के माध्यम से XX9900 में Rs 350.00 का रिफंड जमा किया गया। शेष राशि Rs 5600.00 है।`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "refund", "amount": 350.0, "currency": "INR", "channel": "CARD", "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "refund", "amount": 350.0, "currency": "INR", "channel": "CARD", "account_last4": "9900", "counterparty": null, "date": "2023-10-19", "reference_id": null, "balance_after": 5600.0}`

**3. [dev | en | hard_negatives]** Diff: `account_last4: None -> '5566', date: None -> '2024-01-15'`
- **Message:** `Refund of Rs 190.00 credited to XX5566 via NETBANKING reversal on 15-JAN. Balance Rs 6800.00.`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "refund", "amount": 190.0, "currency": "INR", "channel": "NETBANKING", "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": 6800.0}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "refund", "amount": 190.0, "currency": "INR", "channel": "NETBANKING", "account_last4": "5566", "counterparty": null, "date": "2024-01-15", "reference_id": null, "balance_after": 6800.0}`

**4. [dev | en | atm_withdrawal]** Diff: `counterparty: 'ATM withdrawal at Mumbai Central' -> 'Mumbai Central'`
- **Message:** `Your A/c x7712 is debited by Rs 5,000.00 for ATM withdrawal at Mumbai Central on 22-Oct-23. Avail Bal: Rs 8,900.00`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 5000.0, "currency": "INR", "channel": "ATM", "account_last4": "7712", "counterparty": "ATM withdrawal at Mumbai Central", "date": "2023-10-22", "reference_id": null, "balance_after": 8900.0}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 5000.0, "currency": "INR", "channel": "ATM", "account_last4": "7712", "counterparty": "Mumbai Central", "date": "2023-10-22", "reference_id": null, "balance_after": 8900.0}`

**5. [dev | en | hard_negatives]** Diff: `result: not_transaction -> parsed`
- **Message:** `A/c XX5567: Mandate for LIC Premium Rs 8,200.00 processed on 01-Dec-23. Ref: MND99201. Balance: INR 12,400.00`
- **Gold:** `{"result": "not_transaction", "reason": "uncertain_direction", "txn_type": null, "amount": null, "currency": null, "channel": null, "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "mandate", "amount": 8200.0, "currency": "INR", "channel": null, "account_last4": "5567", "counterparty": "LIC Premium", "date": "2023-12-01", "reference_id": "MND99201", "balance_after": 12400.0}`

**6. [dev | en | hard_negatives]** Diff: `txn_type: 'debit' -> 'mandate', counterparty: None -> 'Monthly SMS Charges'`
- **Message:** `A/c XX5501 debited by INR 500.00 for Monthly SMS Charges on 12-Oct-23. Bal: INR 14,200.00. Ref: CHG99102`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "debit", "amount": 500.0, "currency": "INR", "channel": null, "account_last4": "5501", "counterparty": null, "date": "2023-10-12", "reference_id": "CHG99102", "balance_after": 14200.0}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "mandate", "amount": 500.0, "currency": "INR", "channel": null, "account_last4": "5501", "counterparty": "Monthly SMS Charges", "date": "2023-10-12", "reference_id": "CHG99102", "balance_after": 14200.0}`

**7. [dev | en | hard_negatives]** Diff: `account_last4: None -> '5566', balance_after: None -> 300.0`
- **Message:** `Transaction failed for Rs 1500.00 on XX5566 due to insufficient funds. Balance unchanged Rs 300.00.`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "failed", "amount": 1500.0, "currency": "INR", "channel": null, "account_last4": null, "counterparty": null, "date": null, "reference_id": null, "balance_after": null}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "failed", "amount": 1500.0, "currency": "INR", "channel": null, "account_last4": "5566", "counterparty": null, "date": null, "reference_id": null, "balance_after": 300.0}`

**8. [dev | en | ambiguous_uncertain]** Diff: `account_last4: None -> '7788', date: None -> '2023-10-18'`
- **Message:** `Mandate execution of Rs 4000.00 from XX7788 for LOAN EMI on 18-OCT. Balance Rs 12000.00.`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "mandate", "amount": 4000.0, "currency": "INR", "channel": null, "account_last4": null, "counterparty": "LOAN EMI", "date": null, "reference_id": null, "balance_after": 12000.0}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "mandate", "amount": 4000.0, "currency": "INR", "channel": null, "account_last4": "7788", "counterparty": "LOAN EMI", "date": "2023-10-18", "reference_id": null, "balance_after": 12000.0}`

**9. [dev | en | verbose_credit]** Diff: `date: '2005-11-23' -> '2023-11-05'`
- **Message:** `Your A/c XX8812 is credited with Rs.45,000.00 on 2023-11-05 10:15 via IMPS from SUNITA SHARMA. Ref: 320114456789. Bal: Rs.1,12,400.00`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "credit", "amount": 45000.0, "currency": "INR", "channel": "IMPS", "account_last4": "8812", "counterparty": "SUNITA SHARMA", "date": "2005-11-23", "reference_id": "320114456789", "balance_after": 112400.0}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "credit", "amount": 45000.0, "currency": "INR", "channel": "IMPS", "account_last4": "8812", "counterparty": "SUNITA SHARMA", "date": "2023-11-05", "reference_id": "320114456789", "balance_after": 112400.0}`

**10. [dev | en | hard_negatives]** Diff: `counterparty: None -> 'Flipkart'`
- **Message:** `txn failed: Rs 2,500.00 debit from A/c 8812 via UPI to Flipkart. Ref: 99102345. Check balance.`
- **Gold:** `{"result": "parsed", "reason": null, "txn_type": "failed", "amount": 2500.0, "currency": "INR", "channel": "UPI", "account_last4": "8812", "counterparty": null, "date": null, "reference_id": "99102345", "balance_after": null}`
- **Pred:** `{"result": "parsed", "reason": null, "txn_type": "failed", "amount": 2500.0, "currency": "INR", "channel": "UPI", "account_last4": "8812", "counterparty": "Flipkart", "date": null, "reference_id": "99102345", "balance_after": null}`

