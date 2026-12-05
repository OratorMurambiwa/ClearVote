"""Dependency-free metrics for shared evaluation fixtures."""

from collections import defaultdict
from statistics import mean


def ratio(numerator, denominator):
    """Return zero when a metric has no eligible examples."""
    return numerator / denominator if denominator else 0.0


def classification(expected, predicted, labels):
    """Return accuracy, per-label metrics, and macro F1."""
    by_label = {}
    for label in labels:
        true_positive = sum(a == b == label for a, b in zip(expected, predicted, strict=True))
        actual_count = expected.count(label)
        predicted_count = predicted.count(label)
        precision = ratio(true_positive, predicted_count)
        recall = ratio(true_positive, actual_count)
        by_label[str(label).lower()] = {
            "support": actual_count,
            "false_positives": predicted_count - true_positive,
            "false_negatives": actual_count - true_positive,
            "precision": precision,
            "recall": recall,
            "f1": ratio(2 * precision * recall, precision + recall),
        }
    return {
        "examples": len(expected),
        "accuracy": ratio(sum(a == b for a, b in zip(expected, predicted, strict=True)), len(expected)),
        "macro_f1": mean(item["f1"] for item in by_label.values()),
        "labels": by_label,
    }


def ranking(rows, predictions, k):
    """Macro-average precision and recall over claims with relevant evidence."""
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["claim_id"]].append(row)
    precision, recall, reciprocal_rank = [], [], []
    for candidates in grouped.values():
        relevant = sum(row["relevant"] for row in candidates)
        if not relevant:
            continue
        ordered = sorted(candidates, key=lambda row: (-predictions[row["id"]], row["id"]))
        hits = sum(row["relevant"] for row in ordered[:k])
        precision.append(hits / min(k, len(ordered)))
        recall.append(hits / relevant)
        reciprocal_rank.append(1 / next(i for i, row in enumerate(ordered, 1) if row["relevant"]))
    return {
        "k": k,
        "scored_claims": len(precision),
        "claims_without_relevant_evidence": len(grouped) - len(precision),
        "precision_at_k": mean(precision) if precision else None,
        "recall_at_k": mean(recall) if recall else None,
        "mean_reciprocal_rank": mean(reciprocal_rank) if reciprocal_rank else None,
    }
