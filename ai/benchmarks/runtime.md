# AI runtime and hosting benchmark

Run on a host with CPU PyTorch, Transformers, SentencePiece and psutil.
Cache the published checkpoint and set `HF_HUB_OFFLINE=1` before timing
so initialization includes local file I/O and model loading, not downloads.

```sh
python -m ai.benchmarks.runtime --candidate deberta --device cpu --output runtime-deberta-cpu.json
python -m ai.benchmarks.runtime --candidate bart --device cpu --output runtime-bart-cpu.json
python -m ai.benchmarks.runtime --candidate deberta --device cuda --output runtime-gpu.json
```

One process per model, two Torch CPU threads, a fixed 12-pair workload,
and one then two concurrent callers. The service times exclude waiting in
the executor queue. Throughput includes it. This measures in-process
single-pair inference. It excludes network, retrieval, API parsing, hosting
startup, and simultaneous residency of other pipeline models. Host RSS is
sampled every 20 ms. These short runs do not measure uptime or reliability
under prolonged load.

## Hosted options and estimates

US dollar estimates from provider lists checked December 6, 2026. No
endpoint was provisioned and no hosted request was made.

| Option | Documented resources | Estimated compute expense | Integration and reliability tradeoffs |
| --- | --- | --- | --- |
| Local CPU | Existing hardware | No metered provider cost. Electricity and operator time excluded. | Lowest integration effort for a local demo. Availability depends on the host. |
| AWS Lightsail Linux public IPv4 | 2 vCPU, 4 GB RAM | $24/month, $72 over three months | Run one worker with persistent model cache. Team manages TLS, backups, limits, patches, and uptime. |
| AWS Lightsail Linux public IPv4 | 2 vCPU, 8 GB RAM | $44/month, $132 over three months | More headroom for encoder and NLI in the same process. Fit still requires telemetry and a Linux load test. |
| Hugging Face Inference Endpoints CPU | AWS Sapphire Rapids, 2 vCPU, 4 GB | $0.067/hour, $6.70 for 100 active hours or $48.91 for 730 hours | Managed deployment with a separate endpoint, tokens, region choice, and request limits. Network time and startup require measurement. |
| Hugging Face Inference Endpoints GPU | AWS T4, one GPU, 14 GB | $0.50/hour, $50 for 100 active hours or $365 for 730 hours | Faster inference is unmeasured. Bills for running and initializing time. Validate quotas and scale-to-zero cold starts. |

A three-month $72 CPU compute estimate is 7.2% of the fellowship’s
$1,000 overall budget. The budget also covers retrieval, any paid API
usage, domain, and operational needs. Three always-on T4 months would
cost about $1,095 before those expenses. Test one bounded CPU worker
first. Commit to paid hosting only after approval and an actual deployment
load test. No amount in this table is a measured bill or a spending authorization.

- [AWS Lightsail pricing](https://aws.amazon.com/lightsail/pricing/)
- [Hugging Face Inference Endpoints pricing](https://huggingface.co/docs/inference-endpoints/pricing)

## Observed local runtime

| Model | Cached init | First call | One caller p95 / req/s | Two callers p95 / req/s | Sampled process peak |
| --- | ---: | ---: | ---: | ---: | ---: |
| [DeBERTa small](runtime-deberta-cpu.json) | 3.98 s | 250 ms | 139 ms / 8.38 | 358 ms / 6.79 | 748 MiB |
| [BART large](runtime-bart-cpu.json) | 3.95 s | 3.02 s | 370 ms / 3.16 | 1,231 ms / 2.29 | 1,846 MiB |

Two callers increased tail latency and reduced throughput on this machine
for both models. Start with one model slot, a bounded request queue and
a deadline. Profile queued wait time separately at deployment. Small
DeBERTa uses less CPU memory, but #36 shows a civic quality tradeoff.

[The CUDA probe](runtime-gpu.json) found no available device. Hosted
latency, uptime, capacity, cold starts, and end-to-end service cost remain
unmeasured.
