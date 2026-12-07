"""Run the same public civic queries against shortlisted retrieval providers."""

import argparse
import json
import os
from pathlib import Path
from statistics import median
from time import perf_counter, sleep
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from ai.evaluation.score import DATA_DIR, read_rows

QUERY_IDS = ("text-03", "text-04", "text-05")
PROVIDERS = ("gdelt", "tavily")
MAX_BODY = 512_000


class NoRedirects(HTTPRedirectHandler):
    """Keep provider credentials attached only to the configured endpoint."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def request_json(request):
    """Read a bounded JSON response with a transport timeout."""
    with build_opener(NoRedirects()).open(request, timeout=10) as response:
        body = response.read(MAX_BODY + 1)
    if len(body) > MAX_BODY:
        raise ValueError("oversized response")
    return json.loads(body)


def normalize(payload, field, date_field):
    """Keep ranked, distinct web links and their available dates."""
    if not isinstance(payload, dict) or not isinstance(payload.get(field), list):
        raise ValueError("missing result list")
    items = {}
    for row in payload[field]:
        if not isinstance(row, dict) or not isinstance(url := row.get("url"), str):
            continue
        try:
            url_parts = urlsplit(url)
            if url_parts.scheme not in ("http", "https") or not url_parts.hostname or url_parts.username:
                continue
        except ValueError:
            continue
        items.setdefault(url, {
            "url": url,
            "title": row.get("title") if isinstance(row.get("title"), str) else None,
            "date": row.get(date_field) if isinstance(row.get(date_field), str) else None,
        })
    return list(items.values())[:5]


def gdelt(claim):
    params = urlencode({
        "query": claim, "mode": "artlist", "format": "json", "maxrecords": 5, "timespan": "3months",
    })
    payload = request_json(Request("https://api.gdeltproject.org/api/v2/doc/doc?" + params))
    if payload == {}:
        return []
    return normalize(payload, "articles", "seendate")


def tavily(claim):
    token = os.getenv("TAVILY_API_KEY", "").strip()
    if not token:
        raise LookupError("missing_credentials")
    payload = request_json(Request(
        "https://api.tavily.com/search",
        data=json.dumps({
            "query": claim, "search_depth": "basic", "max_results": 5,
            "include_answer": False, "include_raw_content": False,
        }).encode(),
        headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"},
    ))
    return normalize(payload, "results", "published_date")


def measure(provider, case_ids=QUERY_IDS):
    """Record unavailable queries separately from successful empty responses."""
    cases = read_rows(DATA_DIR / "passages.jsonl")
    adapter = {"gdelt": gdelt, "tavily": tavily}[provider]
    timings, rows = [], []
    for index, case in enumerate(case_ids):
        if index and provider == "gdelt":
            sleep(6)
        started = perf_counter()
        hits, failure = [], None
        try:
            hits = adapter(cases[case]["text"])
        except LookupError:
            failure = "missing_credentials"
        except HTTPError as exc:
            failure = f"http_{exc.code}"
            exc.close()
        except TimeoutError:
            failure = "timeout"
        except (URLError, OSError):
            failure = "transport_error"
        except ValueError:
            failure = "malformed_response"
        elapsed = round((perf_counter() - started) * 1000, 2)
        if failure != "missing_credentials":
            timings.append(elapsed)
        rows.append({"id": case, "hits": hits, "error": failure, "elapsed_ms": elapsed if failure != "missing_credentials" else None})
    successful = [row for row in rows if row["error"] is None]
    return {
        "provider": provider, "queries": rows, "successful_queries": len(successful),
        "queries_with_results": sum(bool(row["hits"]) for row in successful),
        "median_attempt_ms": median(timings) if timings else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", choices=PROVIDERS, action="append", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = [measure(provider) for provider in args.provider]
    args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
