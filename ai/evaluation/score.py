"""Score benchmark predictions against the checked-in development set."""

import argparse
import json
import math
from pathlib import Path

from ai.evaluation.metrics import classification, ranking

DATA_DIR = Path(__file__).resolve().parent
TASKS = ("political", "check_worthy", "matching", "verification")
VERDICTS = ("supported", "refuted", "insufficient", "conflicting")


def read_rows(path):
    """Index a nonempty JSONL file by unique, nonempty IDs."""
    rows = {}
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            key = row.get("id") if isinstance(row, dict) else None
            if not isinstance(key, str) or not key or key in rows:
                raise ValueError("expected a unique nonempty id")
        except ValueError as exc:
            raise ValueError(f"{path.name}:{line_number}: {exc}") from exc
        rows[key] = row
    if not rows:
        raise ValueError(f"{path.name} is empty")
    return rows


def validate_prediction(task, key, value):
    """Reject unsupported prediction values before computing metrics."""
    if task == "matching":
        if type(value) in (int, float) and math.isfinite(value):
            return
    elif task == "verification":
        if value in VERDICTS:
            return
    elif type(value) is bool:
        return
    raise ValueError(f"Invalid {task} prediction for {key}")


def score(task, prediction_path, k):
    """Require complete prediction coverage and score one evaluation task."""
    filename = "passages.jsonl" if task in ("political", "check_worthy") else "evidence.jsonl"
    rows = read_rows(DATA_DIR / filename)
    supplied = read_rows(prediction_path)
    missing, unknown = rows.keys() - supplied.keys(), supplied.keys() - rows.keys()
    if missing or unknown:
        raise ValueError(f"Missing IDs: {sorted(missing)}. Unknown IDs: {sorted(unknown)}.")
    predictions = {key: row.get("prediction") for key, row in supplied.items()}
    for key, value in predictions.items():
        validate_prediction(task, key, value)

    if task == "matching":
        return ranking(rows.values(), predictions, k)

    field = "verdict" if task == "verification" else task
    labels = VERDICTS if task == "verification" else (False, True)
    expected = [row[field] for row in rows.values()]
    predicted = [predictions[key] for key in rows]
    report = classification(expected, predicted, labels)
    if task == "verification":
        report["false_confident_answers"] = sum(
            given in ("supported", "refuted") and given != actual
            for actual, given in zip(expected, predicted, strict=True)
        )
        report["correct_abstentions"] = sum(
            actual == given == "insufficient"
            for actual, given in zip(expected, predicted, strict=True)
        )
    return report


def main():
    """Validate CLI arguments and write a machine-readable score report."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=TASKS)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("--k", type=int, default=3)
    parser.add_argument("--candidate", required=True, help="Model or service name and version")
    if (args := parser.parse_args()).k < 1:
        parser.error("--k must be at least 1")
    try:
        report = score(args.task, args.predictions, args.k)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps({"candidate": args.candidate, "task": args.task, **report}, indent=2))


if __name__ == "__main__":
    main()
