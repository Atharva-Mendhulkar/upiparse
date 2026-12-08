# AutoScientist Configuration

## Outcome Statement (Draft)

Maximise record-level exact match on the dev set, with JSON schema validity of at least 99%, a wrong-but-confident rate under 3%, and a model of 3B parameters or fewer.

## Verified Base Model Candidates (from `client.autoscientist.list_models()`)

- **Primary target (≤3B):** `Qwen/Qwen3.5-2B` (2B params, `sft`/`dpo`, `lora`/`full`, context 262k, `train_with_reasoning=True`)
- **Note:** Next smallest models on the platform are 4B (`Qwen/Qwen3.5-4B`, `Qwen/Qwen3-4B-Base`, `google/gemma-3-4b-pt`), which exceed the ≤3B size target.

## Run Log

| Run | Date | Dataset Size | Base Model | Credits Used | Dev/Test Exact Match | Notes |
|-----|------|--------------|------------|-------------|----------------------|-------|
| Pilot-1 (`6374430a-...`) | 2026-11-30 | 106 + 900 aug | `Qwen/Qwen3.5-2B` | 9 (unverified: likely 900 aug rows × 0.01) | — | `succeeded`, LoRA (`r=16, alpha=32, lr=5e-5, cosine`), prose output due to aug |
| Clean-v1 (`28c09f3c-...`) | 2026-11-30 | 1,702 clean (EN+HI) | `Qwen/Qwen3.5-2B` | none visible (balance unchanged at 1,071) | 13.2% (400-test) | `n_epochs=1.0, batch_size='max', lr=5e-5` → only 22 steps (`eval_loss=0.207`) |
| Clean-v2 (`6abce9e6-...`) | 2026-12-01 | 1,702 clean v2 (EN+HI) | `Qwen/Qwen3.5-2B` | none visible (balance unchanged at 1,071) | 72.2% (400-test) | `n_epochs=3.0, batch_size=8, lr=1.5e-4` (66 steps, `eval_loss=0.0527`) |
| Clean-v3 (`5a9023cb-...`) | 2026-12-01 | 1,692 clean v3 (EN+HI) | `Qwen/Qwen3.5-2B` | none visible (balance unchanged at 1,071) | 75.8% (400-test) | `n_epochs=6.0, batch_size=8, lr=2e-4` (126 steps, `eval_loss=0.0488`), 88.6% Macro-F1, 94.5% strict schema |
| LC-25pct (`bd1fe97c-...`) | 2026-12-01 | 422×3 (1,266) | `Qwen/Qwen3.5-2B` | none visible (balance verified 1,071) | 61.3% (dev) | `n_epochs=2.0, batch_size=8, lr=2e-4` (`+1.3%` vs Untuned, `p=0.694`) |
| LC-50pct (`ae1b7acb-...`) | 2026-12-01 | 845×2 (1,690) | `Qwen/Qwen3.5-2B` | none visible (balance verified 968 post-v4) | 68.0% (dev) | `n_epochs=3.0, batch_size=8, lr=2e-4` (`+8.0%` vs Untuned, `p=0.00369`) |
| Clean-v4 Run A (`bab72c6f-...`) | 2026-12-01 | 2,331 clean v4 (EN+HI+Hinglish) | `Qwen/Qwen3.5-2B` | none visible | 63.7% (dev) | `n_epochs=6.0, batch_size=8, lr=2e-4`, `87.1%` Macro-F1; unfixed Hinglish `2023-10-27` dates |
| v4-fixed Run A (`fec8edfb-...`) | 2026-12-02 | 2,331 clean v4-fixed | `Qwen/Qwen3.5-2B` | none visible (verified 953) | **72.7%** (dev) | `n_epochs=6.0, batch_size=8, lr=2e-4`, date-grounded (`+12.7%` vs Untuned, `p=4.116e-6`, `87.8%` F1, `99.7%` schema) |
| v4-fixed Run B (`4a2c101b-...`) | 2026-12-02 | 2,331 clean v4-fixed | `Qwen/Qwen3.5-2B` | none visible (verified 953) | 70.0% (dev) | `max_iterations=3`, chose `n_epochs=4.0, lr=5e-5, batch_size='max', r=48, alpha=96` (`+10.0%` vs Untuned, `p=0.0002269`, `86.2%` F1, `100.0%` schema) |
| v4-fixed s101 (`c34b84a5-...`) | 2026-12-05 | 2,331 clean v4-fixed (seed 101) | `Qwen/Qwen3.5-2B` | none visible | 72.7% (dev) / 82.2% (test) | Replicate of `Run A` recipe (`win=0.6551`) for 3-seed variance only |
| v4-fixed s202 (`1c877f7d-...`) | 2026-12-05 | 2,331 clean v4-fixed (seed 202) | `Qwen/Qwen3.5-2B` | none visible | 70.7% (dev) / 81.8% (test) | Replicate of `Run A` recipe (`win=0.6518`) for 3-seed variance only |
| v2a (`a2223f04-...`) | 2026-12-05 | 2,331 `train_clean_v4_fixed_v2.csv` | `Qwen/Qwen3.5-2B` | none visible | **81.5%** (`dev_v2+dev2_v2`) | Label-normalized ablation of `Run A` recipe (`win=0.6777`, `+8.0%` vs `Run A`, `p=8.963e-06`) |
| v2b (`7cad3c93-...`) | 2026-12-07 | 4,163 `train_v2_final.csv` | `Qwen/Qwen3.5-2B` | none visible | _Pending dev eval_ | `Run A` recipe on `v2-train-frozen` (`win=0.6899`) |
| v2b_s101 (`d4b0b295-...`) | 2026-12-07 | 4,163 `train_v2_final_s101.csv` | `Qwen/Qwen3.5-2B` | none visible | _Pending dev eval_ | Seed 2 replicate (`win=0.7005`) |
| v2b_s202 (`89b30426-...`) | 2026-12-07 | 4,163 `train_v2_final_s202.csv` | `Qwen/Qwen3.5-2B` | none visible | _Pending dev eval_ | Seed 3 replicate (`win=0.7462`) |

## Chosen Recipe

- **Selected by Dev (`dev.jsonl`, 300 rows):** **`v4-fixed Run A`** (`fec8edfb-d4d3-4a19-8043-8cad25302e1a`) — `72.7%` Dev EM (`+12.7%` vs Untuned Base Constrained, McNemar `p=4.116e-06`), `87.8%` Macro-F1, `99.7%` Schema Validity.
- LoRA: `r=16, alpha=32, all-linear`, `n_epochs=6.0, batch_size=8, lr=2e-4`, `cosine` (`min_lr_ratio=0.1, warmup_ratio=0.05`), `train_on_inputs=False`.

## Export Details

_To be filled after export._
