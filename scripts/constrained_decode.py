#!/usr/bin/env python3
"""Token-level schema-constrained logits processor for UPIParse JSON generation.

Works with both mlx-lm (`logits_processors=[proc]`) and HuggingFace transformers
(`logits_processor=[proc]`). Masks out tokens that would violate enum constraints
for `result`, `txn_type`, `currency`, and `channel` during autoregressive decoding.
"""

import re
from functools import lru_cache

ENUM_LITERALS: dict[str, tuple[str, ...]] = {
    "result": ('"parsed"', '"not_transaction"', '"uncertain"'),
    "txn_type": ('"debit"', '"credit"', '"refund"', '"failed"', '"mandate"', '"balance_alert"', "null"),
    "currency": ('"INR"', "null"),
    "channel": ('"UPI"', '"CARD"', '"IMPS"', '"NEFT"', '"ATM"', '"NETBANKING"', '"OTHER"', "null"),
}

FIELD_VAL_RE = re.compile(r'"(result|txn_type|currency|channel)"\s*:\s*([^,}\n]*)$')


def _is_valid_prefix(cand: str, literals: tuple[str, ...]) -> bool:
    """True if cand is a prefix of any literal, or starts with a complete literal + delimiter."""
    s = cand.lstrip()
    if not s:
        return True
    for lit in literals:
        if lit.startswith(s):
            return True
        if s.startswith(lit):
            rest = s[len(lit):]
            # Allow comma, closing brace, or trailing whitespace after complete literal
            if all(ch in ",} \t\r\n" for ch in rest):
                return True
    return False


class SchemaEnumLogitsProcessor:
    """Logits processor enforcing valid JSON enum values at token generation time."""

    def __init__(self, tokenizer, prompt_len: int = 0):
        self.tokenizer = tokenizer
        self.prompt_len = prompt_len
        vocab = tokenizer.get_vocab()
        self.vocab_size = max(vocab.values()) + 1
        # Decode each token ID once so BPE space markers (Ġ) are handled accurately
        self.tok_strs: list[str] = [""] * self.vocab_size
        for tok, tid in vocab.items():
            self.tok_strs[tid] = tokenizer.convert_tokens_to_string([tok])

    def set_prompt_len(self, prompt_len: int):
        self.prompt_len = prompt_len

    @lru_cache(maxsize=512)
    def _allowed_mask_list(self, field: str, prefix: str) -> list[int]:
        literals = ENUM_LITERALS[field]
        return [
            tid for tid, tstr in enumerate(self.tok_strs)
            if tstr and _is_valid_prefix(prefix + tstr, literals)
        ]

    def __call__(self, tokens, logits):
        # Handle both mlx.core.array and torch.Tensor
        is_mlx = type(logits).__module__.startswith("mlx")
        if is_mlx:
            import mlx.core as mx
            gen_ids = tokens[self.prompt_len:].tolist()
            text = self.tokenizer.decode(gen_ids) if gen_ids else ""
            m = FIELD_VAL_RE.search(text)
            if not m:
                return logits
            field, prefix = m.group(1), m.group(2)
            # If literal is already complete + comma/brace, stop constraining
            if any(prefix.lstrip().startswith(lit) and len(prefix.lstrip()) > len(lit) for lit in ENUM_LITERALS[field]):
                return logits
            allowed = self._allowed_mask_list(field, prefix)
            if not allowed:
                return logits
            mask = mx.full(logits.shape, float("-inf"), dtype=logits.dtype)
            idx = mx.array(allowed, dtype=mx.int32)
            if logits.ndim == 1:
                mask[idx] = logits[idx]
            else:
                mask[:, idx] = logits[:, idx]
            return mask
        else:
            import torch
            # Batched torch tensor: tokens shape (B, T), logits shape (B, V)
            out = logits.clone()
            for b in range(tokens.shape[0]):
                gen_ids = tokens[b, self.prompt_len:].tolist()
                text = self.tokenizer.decode(gen_ids, skip_special_tokens=False) if gen_ids else ""
                m = FIELD_VAL_RE.search(text)
                if not m:
                    continue
                field, prefix = m.group(1), m.group(2)
                if any(prefix.lstrip().startswith(lit) and len(prefix.lstrip()) > len(lit) for lit in ENUM_LITERALS[field]):
                    continue
                allowed = self._allowed_mask_list(field, prefix)
                if not allowed:
                    continue
                row_mask = torch.full_like(out[b], float("-inf"))
                row_mask[allowed] = out[b, allowed]
                out[b] = row_mask
            return out
