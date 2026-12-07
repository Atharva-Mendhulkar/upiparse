# UPIParse Benchmark & Sample Dataset Card

## Dataset Description

1. **`data/test.jsonl` (400-row benchmark, locked):** A synthetic Indian bank SMS and UPI notification benchmark with ground-truth JSON labels, composed of:
   - **300 template-synthesized rows** generated across template families (seen and held-out), and
   - **100 `gold: true` rows** (`50` `uncertain` + `35` `parsed` + `15` `not_transaction`), written by the AI coding assistant / project author from real-world Indian bank and UPI formats with synthetic values.
2. **`data/train_sample.jsonl` (50-row public training sample):** A 50-row sample from `train_clean_v4_fixed.csv`, generated with Adaption (`Invent a Dataset` + `Expand`) and filtered by `scripts/build_clean_dataset.py`.

### Key Properties (`data/test.jsonl`)

- **400 rows**, completely independent of Adaption's data generator
- **Three result classes:** 250 `parsed`, 100 `not_transaction`, 50 `uncertain`
- **Multilingual:** `255` English, `76` Hindi (Devanagari), `69` Hinglish
- **Template-family splits:** `293` seen rows and `107` unseen rows across 3 held-out families (`app_style`, `hinglish_sms`, `netbanking_compact`), so unseen-format generalisation is measurable
- **Gold subset (`gold: true`):** 100 rows reported separately from the 300 template-synthesized rows
- **Two-pass review:** labelled and reviewed in two passes before locking

### Schema

Each row is a JSON object:

```json
{
  "message": "the SMS or notification text",
  "output": { ... },  // matches schema/output.schema.json
  "language": "en | hi | hinglish",
  "template_family": "family_name",
  "template_family_held_out": true | false
}
```

## Intended Use

- Benchmarking bank SMS / UPI notification parsers
- Evaluating multilingual financial text extraction models
- Measuring abstention quality (uncertain vs wrong)

## Construction

1. Messages were written by hand, referencing common Indian bank SMS formats but never copying real messages.
2. All account numbers, names, UPI IDs, and reference numbers are fake.
3. Labels follow the frozen schema in `schema/output.schema.json`.
4. An n-gram overlap check confirmed no test row is a near-duplicate of any training row.
5. The test set was locked before any training run and never used for training.

## Limitations

- Written by one person, so labelling biases are possible despite the two-pass process.
- 400 rows is small; bootstrap confidence intervals are provided with all results.
- Does not cover all Indian languages or all bank templates.
- Synthetic-origin messages may not fully reflect the noise distribution of real SMS.

## Privacy

All data is synthetic. No real personal or financial information.

## Licence

CC BY 4.0 _(placeholder — to be confirmed by me that no source material or platform terms carry restrictive conditions)_.

## v2 Benchmark (`data/test_v2.jsonl`, `500` rows, 7 held-out families)

- **Composition:** `276` Adaption-generated (`216` `adaption_invent` + `60` `adaption_expand`) + `224` `author_approximation` (`168` `template` + `56` `hand_authored`) across 7 held-out families (`federal_bank_sms`, `indusind_bank_sms`, `gpay_app_notif`, `fastag_toll`, `emi_loan_alert`, `slice_simpl_bnpl`, `jupiter_fi_neobank`), `384` `en`, `88` `hi`, `28` `hinglish`.
- **Shared-author caveat:** The `224` `template` / `hand_authored` rows in `test_v2.jsonl` are `author_approximation` (never real SMS) and **share an author with the training templates**.
- **Reporting rule:** `test_v2.jsonl` results must always be reported broken down by `source` (`template`/`hand_authored`, `adaption_generated`, `real`) and by `family`, never only pooled.
