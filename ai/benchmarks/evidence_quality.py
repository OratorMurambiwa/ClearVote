"""Score manually reviewed fact-check and retrieval results."""

import argparse
import json
from datetime import date
from pathlib import Path
from statistics import median
from time import perf_counter

from ai.benchmarks.retrieval import QUERY_IDS
from ai.evaluation.score import DATA_DIR, read_rows

LABELS = {"direct", "related", "irrelevant"}


def google_run():
    """Collect the same civic queries through the backend fact-check adapter."""
    from backend.app.services.FactCheckError import FactCheckError
    from backend.app.services.GoogleFactCheckClient import GoogleFactCheckClient

    client = GoogleFactCheckClient()
    cases = read_rows(DATA_DIR / "passages.jsonl")
    rows = []
    for key in QUERY_IDS:
        started = perf_counter()
        error, hits = None, []
        try:
            reviews = client.search(cases[key]["text"])
            unique = {}
            for review in reviews:
                unique.setdefault(review.url, {
                    "url": review.url, "title": review.title, "date": review.review_date,
                })
            hits = list(unique.values())[:5]
        except FactCheckError as failure:
            error = failure.reason
        elapsed = round((perf_counter() - started) * 1000, 2)
        rows.append({"id": key, "error": error, "hits": hits, "elapsed_ms": elapsed if error != "not_configured" else None})
    return {"provider": "google_fact_check", "queries": rows}


def publication_age(value, reference_date):
    """Return age only for an actual date the reviewer verified."""
    if not isinstance(value, str):
        return None
    try:
        published = date.fromisoformat(value)
    except ValueError:
        return None
    days = (reference_date - published).days
    return days if days >= 0 else None


def report_quality(run, annotations, reference_date):
    """Report quality on judged sources and availability on all queries."""
    queries = run["queries"]
    if sorted(row["id"] for row in queries) != sorted(QUERY_IDS):
        raise ValueError("Every report must contain each shared retrieval query once.")
    successful = [row for row in queries if row["error"] is None]
    hits = [
        (row["id"], hit["url"]) for row in successful for hit in row["hits"]
    ]
    judgments = [
        (claim_id, annotations[(run["provider"], claim_id, url)])
        for claim_id, url in hits if (run["provider"], claim_id, url) in annotations
    ]
    if any(item["label"] not in LABELS for _, item in judgments):
        raise ValueError("Unsupported evidence relevance label.")
    direct = sum(item["label"] == "direct" for _, item in judgments)
    direct_claims = len({claim_id for claim_id, item in judgments if item["label"] == "direct"})
    ages = [
        age for _, item in judgments
        if (age := publication_age(item.get("published_date"), reference_date)) is not None
    ]
    return {
        "provider": run["provider"],
        "queries": len(queries),
        "failed_or_unavailable": len(queries) - len(successful),
        "successful_empty": sum(not row["hits"] for row in successful),
        "successful_with_results": sum(bool(row["hits"]) for row in successful),
        "results": len(hits), "judged": len(judgments),
        "queries_with_direct_evidence": direct_claims if judgments else None,
        "direct_precision_on_judged": direct / len(judgments) if judgments else None,
        "related_on_judged": sum(item["label"] == "related" for _, item in judgments) if judgments else None,
        "verified_publication_dates": len(ages),
        "median_publication_age_days": median(ages) if ages else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retrieval", type=Path, required=True)
    parser.add_argument("--annotations", type=Path)
    parser.add_argument("--as-of", required=True, type=date.fromisoformat)
    parser.add_argument("--google", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    runs = json.loads(args.retrieval.read_text(encoding="utf-8"))
    if args.google:
        runs.append(google_run())
    annotations = {}
    if args.annotations:
        for row in read_rows(args.annotations).values():
            key = (row["provider"], row["claim_id"], row["url"])
            if key in annotations:
                parser.error("Duplicate annotation for a provider, claim, and URL.")
            annotations[key] = row
    report = [report_quality(run, annotations, args.as_of) for run in runs]
    output = {"as_of": args.as_of.isoformat(), "summary": report, "runs": runs}
    args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
