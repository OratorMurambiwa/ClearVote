"""Shared measurement helpers for local passage classifiers."""

import json
import platform
from importlib.metadata import version
from statistics import median
from time import perf_counter

from ai.evaluation.metrics import classification
from ai.evaluation.score import DATA_DIR, read_rows


def load_model(model_id, *, revision=None, use_safetensors=True):
    """Load model weights without remote model code and record the revision."""
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    torch.set_num_threads(2)
    model = AutoModelForSequenceClassification.from_pretrained(
        model_id, revision=revision, use_safetensors=use_safetensors, weights_only=True,
    )
    tokenizer = AutoTokenizer.from_pretrained(model_id, revision=model.config._commit_hash)

    def infer(text, hypotheses=None):
        kwargs = {"return_tensors": "pt", "truncation": True, "max_length": 256, "padding": True}
        batch = tokenizer(text, hypotheses, **kwargs)
        with torch.inference_mode():
            return model(**batch).logits

    metadata = {
        "candidate": model_id, "revision": model.config._commit_hash,
        "device": "cpu", "threads": torch.get_num_threads(),
        "torch": version("torch"), "transformers": version("transformers"),
    }
    return infer, model.config.id2label, metadata


def measure(task, predict, metadata):
    """Measure one warmed prediction per passage and retain errors by ID."""
    references = read_rows(DATA_DIR / "passages.jsonl")
    predict(next(iter(references.values()))["text"])
    cases = []
    for key, row in references.items():
        started = perf_counter()
        prediction = predict(row["text"])
        elapsed = (perf_counter() - started) * 1000
        cases.append({"id": key, "prediction": prediction, "expected": row[task], "latency_ms": round(elapsed, 4)})
    metrics = classification(
        [row["expected"] for row in cases], [row["prediction"] for row in cases], (False, True),
    )
    return {
        **metadata, "platform": platform.platform(), "python": platform.python_version(),
        "task": task, "median_latency_ms": median(row["latency_ms"] for row in cases),
        "quality": metrics, "cases": cases,
    }


def write_report(path, result):
    path.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
