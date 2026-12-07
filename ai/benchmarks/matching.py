"""Measure claim-to-evidence ranking, cutoffs, latency, and CPU model size."""

import argparse
import json
import re
from importlib.metadata import version
from pathlib import Path
from time import perf_counter, process_time

from ai.evaluation.metrics import classification, ranking
from ai.evaluation.score import DATA_DIR, read_rows

MODELS = {
    "minilm": ("sentence-transformers/all-MiniLM-L6-v2", "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"),
    "e5": ("intfloat/e5-small-v2", "ffb93f3bd4047442299a41ebb6fa998a38507c52"),
    "bge": ("BAAI/bge-small-en-v1.5", "5c38ec7c405ec4b44b94cc5a9bb96e735b38267a"),
}
THRESHOLDS = (0.35, 0.55, 0.75, 0.90)


def lexical(claim, evidence):
    left, right = (set(re.findall(r"\w+", text.casefold())) for text in (claim, evidence))
    return len(left & right) / len(left | right) if left or right else 0.0


def model_input(candidate, text, is_query):
    if candidate == "e5":
        return ("query: " if is_query else "passage: ") + text
    if candidate == "bge" and is_query:
        return "Represent this sentence for searching relevant passages: " + text
    return text


def model_scores(candidate, rows):
    import psutil
    import torch
    from transformers import AutoModel, AutoTokenizer

    torch.set_num_threads(2)
    model_id, revision = MODELS[candidate]
    process = psutil.Process()
    rss_before = process.memory_info().rss
    tokenizer = AutoTokenizer.from_pretrained(model_id, revision=revision)
    model = AutoModel.from_pretrained(model_id, revision=revision, use_safetensors=True)

    def encode(texts):
        batch = tokenizer(texts, return_tensors="pt", padding=True, truncation=True,
                          max_length=256 if candidate == "minilm" else 512)
        with torch.inference_mode():
            hidden = model(**batch).last_hidden_state
            if candidate == "bge":
                pooled = hidden[:, 0]
            else:
                mask = batch["attention_mask"].unsqueeze(-1)
                pooled = (hidden * mask).sum(1) / mask.sum(1).clamp_min(1)
            return torch.nn.functional.normalize(pooled, dim=1)

    claims = list(dict.fromkeys(row["claim"] for row in rows))
    evidences = list(dict.fromkeys(row["evidence"] for row in rows))
    encode([model_input(candidate, claims[0], True)])
    started, cpu_started = perf_counter(), process_time()
    queries = dict(zip(claims, encode([model_input(candidate, text, True) for text in claims]), strict=True))
    passages = dict(zip(evidences, encode([model_input(candidate, text, False) for text in evidences]), strict=True))
    scores = {row["id"]: float(queries[row["claim"]] @ passages[row["evidence"]]) for row in rows}
    return scores, {
        "candidate": model_id, "revision": revision, "torch": version("torch"),
        "transformers": version("transformers"), "device": "cpu", "threads": torch.get_num_threads(),
        "encoded_texts": len(claims) + len(evidences),
        "wall_ms": round((perf_counter() - started) * 1000, 4),
        "cpu_ms": round((process_time() - cpu_started) * 1000, 4),
        "process_rss_before_model_bytes": rss_before,
        "process_rss_after_scoring_bytes": process.memory_info().rss,
        "parameter_bytes": sum(parameter.numel() * parameter.element_size() for parameter in model.parameters()),
    }


def assess(rows, scores):
    expected = [row["relevant"] for row in rows]
    return {
        "ranking": [ranking(rows, scores, k) for k in (1, 3)],
        "thresholds": [{
            "cutoff": cutoff,
            **classification(expected, [scores[row["id"]] >= cutoff for row in rows], (False, True)),
        } for cutoff in THRESHOLDS],
        "cases": [{
            "id": row["id"], "score": scores[row["id"]], "relevant": row["relevant"],
        } for row in rows],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", required=True, choices=("lexical", *MODELS))
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    rows = list(read_rows(DATA_DIR / "evidence.jsonl").values())
    if args.candidate == "lexical":
        started, cpu_started = perf_counter(), process_time()
        scores = {row["id"]: lexical(row["claim"], row["evidence"]) for row in rows}
        metadata = {
            "candidate": "token-jaccard-control", "revision": "v1", "device": "cpu",
            "wall_ms": round((perf_counter() - started) * 1000, 4),
            "cpu_ms": round((process_time() - cpu_started) * 1000, 4),
        }
    else:
        scores, metadata = model_scores(args.candidate, rows)
    args.output.write_text(json.dumps({**metadata, **assess(rows, scores)}, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
