"""Evaluate NLI checkpoints on multi-source evidence verification."""

import argparse
import json
from pathlib import Path
from statistics import median
from time import perf_counter

from ai.evaluation.metrics import classification
from ai.evaluation.score import DATA_DIR, read_rows

FIXTURES = DATA_DIR / "verification"
MODELS = {
    "deberta": "cross-encoder/nli-deberta-v3-small",
    "roberta": "FacebookAI/roberta-large-mnli",
    "bart": "facebook/bart-large-mnli",
}
REVISIONS = {
    "deberta": "fa2804872c3b4bd748f38c0185cc85775361e735",
    "roberta": "2a8f12d27941090092df78e4ba6f0928eb5eac98",
    "bart": "d7645e127eaf1aefc7862fd59a17a5aa8558b8ce",
}
LABELS = ("supported", "refuted", "insufficient", "conflicting")
DEFAULT_THRESHOLD = 0.80


def nli_label_ids(labels):
    """Map a model's explicit three-way NLI label names to output fields."""
    names = {"entailment": "supported", "contradiction": "refuted", "neutral": "insufficient"}
    result = {names[label.casefold()]: index for index, label in labels.items() if label.casefold() in names}
    if len(result) != len(names):
        raise ValueError("Expected explicit entailment, contradiction, and neutral labels.")
    return result


class PairVerifier:
    """Load one local model and predict evidence/claim relation probabilities."""

    def __init__(self, name, device="cpu", threads=2):
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        self.torch = torch
        self.device = device
        torch.set_num_threads(threads)
        self.name = MODELS[name]
        self.model = AutoModelForSequenceClassification.from_pretrained(
            self.name, revision=REVISIONS[name], use_safetensors=True, trust_remote_code=False,
        ).to(device).eval()
        self.revision = self.model.config._commit_hash
        self.tokenizer = AutoTokenizer.from_pretrained(self.name, revision=self.revision, trust_remote_code=False)
        self.labels = nli_label_ids(self.model.config.id2label)

    def predict(self, pairs):
        """Put observed evidence first and the candidate claim second."""
        premises, hypotheses = zip(*pairs)
        inputs = self.tokenizer(list(premises), list(hypotheses), return_tensors="pt",
                                padding=True, truncation="only_first", max_length=256).to(self.device)
        with self.torch.inference_mode():
            probabilities = self.model(**inputs).logits.softmax(dim=1).cpu().tolist()
        return [{name: row[index] for name, index in self.labels.items()} for row in probabilities]


def decide(probabilities, threshold):
    """Abstain if no direction clears the threshold; preserve conflicts."""
    support = any(p["supported"] >= threshold for p in probabilities)
    refute = any(p["refuted"] >= threshold for p in probabilities)
    if support and refute:
        return "conflicting"
    if support:
        return "supported"
    if refute:
        return "refuted"
    return "insufficient"


def measure(verifier, cases, threshold):
    """Return case-level predictions, correct abstentions, and diagnostics."""
    import psutil

    process = psutil.Process()
    latencies, records = [], []
    for case in cases:
        pairs = [(source["text"], case["claim"]) for source in case["evidence"]]
        started = perf_counter()
        probabilities = verifier.predict(pairs) if pairs else []
        elapsed = (perf_counter() - started) * 1000
        prediction = decide(probabilities, threshold)
        latencies.append(elapsed)
        records.append({"id": case["id"], "expected": case["expected"], "prediction": prediction,
                        "latency_ms": round(elapsed, 3), "probabilities": probabilities})
    expected = [row["expected"] for row in records]
    actual = [row["prediction"] for row in records]
    report = classification(expected, actual, LABELS)
    report["confusion_matrix"] = {
        label: {other: sum(a == label and b == other for a, b in zip(expected, actual, strict=True))
                for other in LABELS} for label in LABELS
    }
    report["false_confident_answers"] = sum(
        actual_label in ("supported", "refuted") and actual_label != gold
        for gold, actual_label in zip(expected, actual, strict=True)
    )
    report["abstained"] = actual.count("insufficient")
    report["correct_abstentions"] = report["confusion_matrix"]["insufficient"]["insufficient"]
    report["median_latency_ms"] = round(median(latencies), 3)
    report["rss_after_inference_bytes"] = process.memory_info().rss
    report["cases"] = records
    return report


def main():
    import psutil

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", choices=MODELS, required=True)
    parser.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not 0.5 < args.threshold <= 1:
        parser.error("Choose a probability threshold above 0.5 and no greater than 1.")
    process = psutil.Process()
    before = process.memory_info().rss
    verifier = PairVerifier(args.candidate)
    verifier.predict([("The fixture vote passed.", "The vote passed.")])
    report = {
        "model": verifier.name, "revision": verifier.revision,
        "torch": verifier.torch.__version__, "device": verifier.device, "cpu_threads": 2,
        "max_length": 256, "truncation": "only_first", "score_threshold": args.threshold,
        "rss_before_model_bytes": before,
        "splits": {
            path.stem: measure(verifier, list(read_rows(path).values()), args.threshold)
            for path in sorted(FIXTURES.glob("*.jsonl"))
        },
    }
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
