"""Optional, lazy advisory reranking without a verdict role."""

import time


class AdvisoryRanker:
    """Rerank unresolved context only. The caller bounds worker concurrency."""

    MODEL = "facebook/bart-large-mnli"
    REVISION = "d7645e127eaf1aefc7862fd59a17a5aa8558b8ce"

    def __init__(self, mode="none"):
        if mode not in {"none", "bart"}:
            raise ValueError("Unsupported advisory model.")
        self.mode = mode
        self._loaded = None
        self._failed = False

    def rank(self, claim, records, deadline):
        if self.mode == "none" or self._failed or deadline - time.monotonic() < 1:
            return records
        try:
            import torch
            from transformers import AutoModelForSequenceClassification, AutoTokenizer

            if self._loaded is None:
                tokenizer = AutoTokenizer.from_pretrained(
                    self.MODEL, revision=self.REVISION, local_files_only=True,
                )
                model = AutoModelForSequenceClassification.from_pretrained(
                    self.MODEL, revision=self.REVISION, use_safetensors=True, local_files_only=True,
                ).eval()
                self._loaded = tokenizer, model
            tokenizer, model = self._loaded
            if time.monotonic() >= deadline:
                return records
            batch = tokenizer([row.snippet or row.title or "" for row in records[:5]],
                              [claim] * min(5, len(records)), max_length=256, truncation=True,
                              padding=True, return_tensors="pt")
            with torch.inference_mode():
                scores = model(**batch).logits.softmax(dim=1)
            neutral = next(key for key, value in model.config.id2label.items() if value.casefold() == "neutral")
            return sorted(records[:5], key=lambda row: float(scores[records.index(row), neutral]))
        except Exception:
            self._failed = True
            return records
