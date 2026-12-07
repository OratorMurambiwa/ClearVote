"""Compare candidate political-content classifiers on the shared passages."""

import argparse
import re
from pathlib import Path

from ai.benchmarks.classifier import load_model, measure, write_report

MODELS = {
    "bart": "facebook/bart-large-mnli",
    "deberta": "MoritzLaurer/deberta-v3-base-zeroshot-v1.1-all-33",
}
HYPOTHESES = (
    "This passage concerns public governance or elections.",
    "This passage concerns a topic outside public governance and elections.",
)
CIVIC_TERMS = re.compile(r"\b(government|politic\w*|elect\w*|council|school board|campaign|president|senate|incumbent)\b", re.I)


def lexical(text):
    """Use a simple keyword control, including its ambiguous uses."""
    return bool(CIVIC_TERMS.search(text))


def entailment_id(labels):
    """Resolve the entailment logit from the model's declared labels."""
    ids = [index for index, label in labels.items() if label.casefold().startswith("entail")]
    if len(ids) != 1:
        raise ValueError("The model must declare one entailment label.")
    return ids[0]


def predictor(candidate):
    if candidate == "lexical":
        return lexical, {"candidate": "civic-keyword-control", "revision": "v1", "device": "cpu"}
    infer, labels, metadata = load_model(MODELS[candidate])
    entailment = entailment_id(labels)

    def predict(text):
        logits = infer([text] * len(HYPOTHESES), list(HYPOTHESES))
        return bool(logits[0, entailment] > logits[1, entailment])

    return predict, {**metadata, "hypotheses": HYPOTHESES}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", choices=("lexical", *MODELS), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    predict, metadata = predictor(args.candidate)
    write_report(args.output, measure("political", predict, metadata))


if __name__ == "__main__":
    main()
