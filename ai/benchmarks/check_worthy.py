"""Benchmark check-worthy assertion selection at the passage level."""

import argparse
import re
from pathlib import Path

from ai.benchmarks.classifier import load_model, measure, write_report
from ai.evaluation.score import DATA_DIR, read_rows

MODELS = {
    "mdeberta": ("Nithiwat/mdeberta-v3-base_claimbuster", "f0d23ebd02e98325f19419eee10637f9167f8a47"),
    "deberta-v2": ("whispAI/ClaimBuster-DeBERTaV2", "c11ea47289daa1d4cf47745bbe38ca7b10568574"),
}
FACTUAL_MARKERS = re.compile(r"\b(approved|voted|won|determine|selects|chosen|picks|freezes)\b|\d", re.I)
SPECULATION = re.compile(r"\b(probably|think|wonder|should|could|might|most exciting)\b", re.I)


def lexical(text):
    """Select a conservative local baseline without using gold labels."""
    return not text.endswith("?") and not SPECULATION.search(text) and bool(FACTUAL_MARKERS.search(text))


def check_worthy_id(labels):
    indexes = [index for index, label in labels.items() if label.casefold().startswith("check-worthy")]
    if len(indexes) != 1:
        raise ValueError("The checkpoint must declare one check-worthy label.")
    return indexes[0]


def predictor(candidate):
    if candidate == "lexical":
        return lexical, {"candidate": "factual-marker-control", "revision": "v1", "device": "cpu"}
    model, revision = MODELS[candidate]
    infer, labels, metadata = load_model(model, revision=revision, use_safetensors=False)
    positive = check_worthy_id(labels)
    return lambda text: infer(text)[0].argmax().item() == positive, metadata


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", required=True, choices=("lexical", *MODELS))
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    report = measure("check_worthy", *predictor(args.candidate))
    passages = read_rows(DATA_DIR / "passages.jsonl")
    for case in report["cases"]:
        case["selected_passage"] = passages[case["id"]]["text"] if case["prediction"] else None
    report["cost_basis"] = "Local CPU inference. No metered provider calls. Compute cost not priced."
    write_report(args.output, report)


if __name__ == "__main__":
    main()
