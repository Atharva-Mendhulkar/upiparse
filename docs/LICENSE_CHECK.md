# Licence Check — `Qwen/Qwen3.5-2B` Merged Weights Redistribution

> **Status: To be verified by me** before publishing weights publicly on Hugging Face or Kaggle.

## Base Model

- **Model:** `Qwen/Qwen3.5-2B`
- **Source:** https://huggingface.co/Qwen/Qwen3.5-2B
- **Declared Licence:** Apache License 2.0 (https://www.apache.org/licenses/LICENSE-2.0)

## Apache 2.0 Redistribution Terms (Summary — Verify Against Official Text)

Under Apache License 2.0, redistributing fine-tuned or merged weights (`UPIParse` = `Qwen/Qwen3.5-2B` + LoRA adapter merged via `scripts/merge_lora.py`) is generally permitted provided:

1. **Include Licence:** Include a copy of the Apache 2.0 `LICENSE` file in both the Hugging Face and Kaggle model repositories.
2. **Preserve Attribution / `NOTICE`:** Retain any existing `NOTICE` file or copyright/attribution notices from the upstream `Qwen/Qwen3.5-2B` repository.
3. **State Modifications:** Clearly state in `MODEL_CARD.md` / `README.md` that the weights were modified (LoRA fine-tuned on synthetic Indian bank/UPI SMS data and merged).
4. **No Trademark Use:** Do not use Qwen / Alibaba trademarks to imply official endorsement.
5. **No Warranty / Liability:** Include the standard Apache 2.0 disclaimer of warranty and limitation of liability.

## Pre-Publish Checklist

- [ ] Confirm `Qwen/Qwen3.5-2B` model card / `LICENSE` on Hugging Face still specifies plain Apache 2.0 with no extra restrictions (**to be verified by me**).
- [ ] Confirm challenge / Adaption rules permit redistributing merged weights under Apache 2.0 (check AMA 1 notes in [AMA_NOTES.md](AMA_NOTES.md)).
- [ ] Upload to Hugging Face Hub (`private=True`) and Kaggle Models (`private`) first, test reload via `notebooks/reload_check.ipynb`, then switch to public only when ready.
