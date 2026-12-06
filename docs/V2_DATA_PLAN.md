# UPIParse v2 Data Plan & `test_v2` Design

> **Status:** Proposal only — awaiting user approval before any Adaption `Invent` / `Expand` / `Forge` call.

## 1. Current Baseline (`v2a` on `dev_v2 + dev2_v2`, `n=362`)
- **Record Exact Match:** `81.5%` (`+8.0%` vs `Run A`, McNemar `p = 8.963e-06`)
- **Weakest slices:** Hindi (`63.6%`, `n=55`), `failed` (`43.8%`, `n=16`, `n<30`), Hinglish train count (`93` rows), and `Crit-WbC` (`8.0%` of parsed, mostly `result` class flips: `not_transaction→parsed: 7`, `parsed→uncertain: 8`, `uncertain→parsed: 4`, `not_transaction→uncertain: 5`).

## 2. Mandatory Metadata Schema for All New Rows
Every new row (train, `dev_new`, `test_v2`) must carry:
- `family`: one of the 28 format families below
- `language`: `en` | `hi` | `hinglish`
- `source`: `template` | `adaption_invent` | `adaption_expand` | `hand_authored`
- `bank_or_issuer`: e.g. `HDFC`, `SBI`, `Paytm`, `GPay`, `FASTag`, `generic`
- `generation_id`: Adaption dataset/batch ID or local generator run ID

## 3. Format Families (28 Total: 21 Seen, 7 Strictly Held Out)

### Seen Families (21 — Train + `data/dev_new.jsonl` only)
1. `hdfc_bank_sms` (HDFC Bank)
2. `sbi_bank_sms` (SBI)
3. `icici_bank_sms` (ICICI Bank)
4. `axis_bank_sms` (Axis Bank)
5. `kotak_bank_sms` (Kotak Mahindra Bank)
6. `pnb_bank_sms` (PNB)
7. `bob_bank_sms` (Bank of Baroda)
8. `canara_bank_sms` (Canara Bank)
9. `idfc_bank_sms` (IDFC First Bank)
10. `yes_bank_sms` (Yes Bank)
11. `paytm_upi_sms` (Paytm)
12. `phonepe_upi_sms` (PhonePe)
13. `card_alerts` (Debit/Credit card alerts)
14. `atm_withdrawal` (ATM cash withdrawal/deposit)
15. `mandate_autopay` (AutoPay / e-Mandate / SI)
16. `refunds_reversals` (Refunds & reversals)
17. `failed_declined` (Failed/declined transactions)
18. `balance_alerts` (Available/low balance alerts)
19. `otp_security` (OTPs & security alerts — `not_transaction`)
20. `promos_kyc_billdue` (Promos, KYC phishing, bill-due reminders — `not_transaction`)
21. `ambiguous_uncertain` (Holds, pending, truncated, competing amounts — `uncertain`)

### Held-Out Families (7 — `data/test_v2.jsonl` ONLY; never in train or `dev_new`)
All 7 families were audited against all `train_v2`, `dev_v2`, and `dev2_v2` messages (`scripts/v2_task1_task2_audit.py`) and have **max skeleton similarity ≤ 0.500** and **max 5-gram similarity ≤ 0.028**. `netbanking_compact` (`1.000`), `hinglish_sms_unseen` (`1.000`), and `rbl_bandhan_sms` (`0.545`) were rejected and replaced. Hinglish rows in `test_v2` come from these held-out banks/formats (language is not a family):

22. `federal_bank_sms` (`max_skel=0.333`, `max_5g=0.000`) — Federal Bank SMS
23. `indusind_bank_sms` (`max_skel=0.500`, `max_5g=0.028`) — IndusInd Bank SMS
24. `gpay_app_notif` (`max_skel=0.231`, `max_5g=0.000`) — Google Pay / GPay app notification
25. `fastag_toll` (`max_skel=0.292`, `max_5g=0.000`) — NETC FASTag toll & recharge
26. `emi_loan_alert` (`max_skel=0.458`, `max_5g=0.025`) — NBFC / Loan EMI alert
27. `slice_simpl_bnpl` (`max_skel=0.474`, `max_5g=0.000`) — BNPL / Pay-later alert (slice / Simpl)
28. `jupiter_fi_neobank` (`max_skel=0.304`, `max_5g=0.000`) — Neobank alert (Jupiter / Fi)

## 4. Target Additions & New Splits

### A. Training Additions (`+1,500` raw rows → `data/train_v2.csv`)
- **`+600` Devanagari Hindi (`hi`):** Expanding clean EN seen-family rows (`adaption_expand` + `template`).
- **`+400` `failed`/`declined` & hard negatives:** Extra `failed`/`declined` (`+200`) and amount-bearing non-transactions (`+200`: OTPs with amounts, KYC/phishing, promos, bill-due/min-balance warnings).
- **`+300` Romanised Hinglish (`hinglish`):** Seen-family Hinglish variants (`adaption_invent` + `adaption_expand` + `template`).
- **`+200` Seen-bank/app diversity:** Covering HDFC, SBI, ICICI, Axis, Kotak, PNB, BoB, Canara, IDFC, Yes, Paytm, PhonePe.

### B. Fresh Dev Set (`data/dev_new.jsonl`, `400` rows, seen families only)
- Built from the 21 seen families only (0 held-out families).
- Minimum guarantees: `>= 40` `failed`, `>= 40` `refund`, `>= 40` `mandate`, `>= 80` Devanagari Hindi (`hi`), plus `>= 60` `hinglish`, `>= 60` hard-negative `not_transaction`, and `>= 50` `uncertain`.

### C. Held-Out Test Set (`data/test_v2.jsonl`, `500` rows, held-out families only)
- Built exclusively from the 7 held-out families (`~70–75` rows per family).
- **At least 40% (`>= 200` rows) `template` or `hand_authored`** built from documented real SMS formats (not Adaption-generated), each row tagged with `source`. The remaining `<= 300` rows may be Adaption-generated in a separate run from training data.
- Labelled strictly under `docs/LABELING_GUIDE.md` §7 + §8 (once approved).
- Language mix: `>= 100` Hindi/Hinglish rows (`~60` `hi` + `~60` `hinglish` + `~380` `en`) across the 7 held-out families.
- **40-row hand-check:** Before locking and hashing `data/test_v2.jsonl`, 40 stratified rows spanning all 7 held-out families and EN/HI/Hinglish will be exported for your manual review.

## 5. Source & Credit Budget (Hard Cap: `400` Credits, Reserve: `>= 250` until Dec 12)

> **Dashboard Balance:** `953` credits (verified Dec 6, 2026). Every `Invent` brief will embed the frozen §7 + §8 conventions (once approved).

| Batch | Purpose | Source | Est. Rows | Rate | Est. Credits |
|---|---|---|---:|---:|---:|
| Train: Failed / Hard-Neg / Seen-Bank / Hinglish | `+400` failed/hard-neg + `+200` bank + `+100` Hinglish | `adaption_invent` | 700 | 0.10 | 70.0 |
| Train: Hindi + Hinglish Expand | `+600` `hi` + `+200` `hinglish` | `adaption_expand` | 800 | 0.01 | 8.0 |
| `dev_new.jsonl` (EN/Hinglish) | Fresh seen-family dev (`>=40` failed/refund/mandate) | `adaption_invent` + `template` | 320 (200 Invent + 120 tmpl) | 0.10 | 20.0 |
| `dev_new.jsonl` (Hindi) | `>=80` `hi` dev rows | `adaption_expand` | 80 | 0.01 | 0.8 |
| `test_v2.jsonl` (`>=40%` non-Adaption) | `200+` `template`/`hand_authored` across 7 held-out families | `template` + `hand_authored` | 220 | 0.00 | 0.0 |
| `test_v2.jsonl` (Adaption EN + HI/Hinglish) | Separate run on 7 held-out families | `adaption_invent` + `adaption_expand` | 280 (180 Invent + 100 Expand) | 0.10 / 0.01 | 19.0 |
| **Total** | | | **2,400 new** | | **~117.8 credits** |

- **Total estimated spend:** **`~117.8` credits** (well under the `400`-credit hard cap; leaves `~835` credits, well above the `250`-credit reserve).

## 6. Mandatory Quality Gates (All New Rows)
1. `scripts/validate_schema.py --strict`
2. `scripts/check_strings_in_text.py --strict`
3. `scripts/check_amount.py --strict`
4. Date grounding + `scripts/normalize_labels.py` post-normalization invariants (0 violations)
5. 5-gram Jaccard `> 0.8` deduplication (`scripts/dedupe.py`)
6. Cross-split overlap check against `test.jsonl`, `dev_v2.jsonl`, `dev2_v2.jsonl`, `dev_new.jsonl`, and `test_v2.jsonl` (`0` overlaps allowed).
