"""Benchmark cached local NLI inference at fixed concurrency."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import platform
from statistics import median, quantiles
from threading import Event, Thread
from time import perf_counter

from ai.benchmarks.verification import FIXTURES, MODELS, PairVerifier
from ai.evaluation.score import read_rows


def measure_requests(predict, payloads, workers):
    """Measure model service time and aggregate completion throughput."""
    def run(payload):
        started = perf_counter()
        predict(payload)
        return (perf_counter() - started) * 1000

    started = perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as executor:
        latencies = list(executor.map(run, payloads))
    wall = perf_counter() - started
    return {
        "concurrent_workers": workers, "requests": len(latencies),
        "throughput_requests_per_second": len(latencies) / wall,
        "median_service_ms": median(latencies),
        "p95_service_ms": quantiles(latencies, n=20, method="inclusive")[18],
        "service_ms": latencies, "wall_seconds": wall,
    }


def benchmark(candidate, device, threads):
    """Measure model initialization, first call, warm requests, and peak samples."""
    import psutil
    import torch

    config = {"candidate": candidate, "device": device, "cpu_threads": threads,
              "platform": platform.platform(), "logical_cpus": psutil.cpu_count(),
              "host_memory_bytes": psutil.virtual_memory().total, "cuda_available": torch.cuda.is_available(),
              "torch": torch.__version__}
    if device == "cuda" and not config["cuda_available"]:
        return {**config, "status": "unavailable", "reason": "CUDA runtime or GPU unavailable"}
    process = psutil.Process()
    before = process.memory_info().rss
    samples = [before]
    stop = Event()

    def sample_memory():
        while not stop.wait(.02):
            samples.append(process.memory_info().rss)

    sampler = Thread(target=sample_memory, daemon=True)
    sampler.start()
    try:
        if device == "cuda":
            torch.cuda.reset_peak_memory_stats()
        started = perf_counter()
        model = PairVerifier(candidate, device=device, threads=threads)
        config["cached_initialization_ms"] = (perf_counter() - started) * 1000
        config["rss_after_load_bytes"] = process.memory_info().rss
        payloads = [
            [(case["evidence"][0]["text"], case["claim"])]
            for case in read_rows(FIXTURES / "development.jsonl").values()
        ]
        started = perf_counter()
        model.predict(payloads[0])
        config["first_inference_ms"] = (perf_counter() - started) * 1000
        config["model"] = model.name
        config["revision"] = model.revision
        config["warm_measurements"] = [measure_requests(model.predict, payloads, n) for n in (1, 2)]
        if device == "cuda":
            config["gpu_name"] = torch.cuda.get_device_name()
            config["gpu_peak_allocated_bytes"] = torch.cuda.max_memory_allocated()
    finally:
        stop.set()
        sampler.join()
    return {**config, "status": "measured", "rss_before_load_bytes": before,
            "sampled_peak_rss_bytes": max(samples), "rss_sample_interval_ms": 20}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", choices=MODELS, required=True)
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.threads < 1:
        parser.error("--threads must be positive")
    report = benchmark(args.candidate, args.device, args.threads)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
