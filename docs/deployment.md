# ClearVote deployment guide

## Recommendation

Use a **Render Static Site and one Render Docker Web Service** for an
authorized, supervised fellowship demo. Start on free tiers only if the
account is configured to avoid overages. Keep live retrieval, mock analysis,
and optional ML disabled. Use an authorized Google Fact Check key only
after the project owner approves use and its quota. The backend needs no
database or model volume for this configuration.

If the free backend's wake delay is unacceptable, seek approval for the
$7/month 512 MB tier. That is $21 for three months, 2.1% of the $1,000
fellowship budget before bandwidth, domains, provider usage, and other costs.
The measured BART worker exceeded 1.8 GiB RSS and does not fit this plan.
The comparison uses published provider specifications checked December 6,
2026. No hosted cold-start, throughput, or availability measurements were
performed. No service is provisioned by this guide.

| Platform | Cost and compute | Cold start, deadlines, and deployment |
| --- | --- | --- |
| Render | Free backend has 0.1 CPU/512 MB and 750 shared monthly hours. Static site can be free. Starter is 0.5 CPU/512 MB at $7/month. A 1 CPU/2 GB tier is $25/month. | Free sleeps after 15 minutes idle and Render estimates about one minute to wake. Render documents a 100-minute HTTP ceiling, while ClearVote uses 10 seconds for analysis. Managed TLS, server environment variables, Docker support, and static CDN. Free disk is ephemeral. [Plans](https://render.com/docs/compute-plans) · [Pricing](https://render.com/pricing) · [Free limits](https://render.com/docs/free) · [HTTP limits](https://render.com/articles/why-does-my-render-app-time-out-after-30-seconds) |
| Railway | Free plan lists $5/month usage and a 1 vCPU/512 MB ceiling; Hobby minimum $5/month. Published RAM is $10/GB-month and CPU $20/vCPU-month. Average 0.25 GB plus 0.15 vCPU for a full month is $5.50 before storage/egress. | Sleep depends on service settings; wake latency unmeasured. Edge allows 15 minutes with continuing transfer and five minutes idle. HTTPS, service variables, Docker, and optional paid volumes. Use billed resource limits and budget alerts. [Plans and rates](https://docs.railway.com/pricing/plans) · [Edge limits](https://docs.railway.com/networking/public-networking/specs-and-limits) |
| Hugging Face Spaces | Static Spaces can be free. CPU Basic hardware lists 2 vCPU/16 GB and ephemeral 50 GB disk at no hourly charge. Creating Docker compute Spaces requires an eligible paid account; PRO lists $9/month. | CPU Basic can sleep; startup timeout defaults to 30 minutes, which is not a request timeout. Request ceiling and wake time for this app remain unverified. Use Docker SDK, HTTPS Space URL, and Space secrets. Persistent storage or repeated cache initialization adds complexity. [Spaces](https://huggingface.co/docs/hub/spaces-overview) · [Configuration](https://huggingface.co/docs/hub/spaces-config-reference) · [Pricing](https://huggingface.co/pricing) |
| Google Cloud Run | Request-based free allowance in Iowa includes 180,000 vCPU-seconds, 360,000 GiB-seconds, and two million requests per month. A demo at 1 vCPU/512 MiB with 1,000 ten-second requests uses 10,000 vCPU-seconds and 5,000 GiB-seconds before startup or retries. Billing account, registry, logs, and egress can still cost money. | Scale to zero, cold latency unmeasured, default five-minute request timeout adjustable to 60 minutes. Supports managed HTTPS, Secret Manager, container health probes, and max-instance controls. Set concurrency to one for analysis and keep images small. [Pricing](https://cloud.google.com/run/pricing) · [Runtime](https://cloud.google.com/run/docs/container-contract) · [Timeouts](https://cloud.google.com/run/docs/configuring/request-timeout) |
| Vercel | Free Hobby static hosting subject to personal or non-commercial use terms and quotas. Use a separate backend for this design; CPU/model costs are excluded. | Static assets have no application cold start. Function time limits are irrelevant to a Vite static deploy. Public build variables contain only the API URL; server credentials stay on the backend. [Hobby](https://vercel.com/docs/plans/hobby) · [Terms](https://vercel.com/legal/terms) · [Function limits](https://vercel.com/docs/functions/configuring-functions/duration) |
| AWS Lightsail | Linux public IPv4 option lists 2 vCPU/4 GB at $24/month, or $72 for three months. | Always-on VM can retain a model cache on disk. Team owns reverse-proxy deadlines, TLS, secrets, patching, monitoring, and restarts. Benchmark Linux memory and concurrency first. [Pricing](https://aws.amazon.com/lightsail/pricing/) |

## Local production-shaped smoke test

From the repository root, with Python 3.13 and Docker:

```sh
docker build -f backend/Dockerfile -t clearvote-backend .
docker run --rm -p 127.0.0.1:8080:8080 --cpus 1 --memory 512m clearvote-backend
curl -fsS http://127.0.0.1:8080/health
curl -fsS http://127.0.0.1:8080/ready
```

To run the same production entry point without a container, install
`backend/requirements-production.txt` in an isolated environment and run
`python -m backend.deploy`. This binds all interfaces. Use a local
firewall or isolated environment for the rehearsal.

A 1,000-request monthly rehearsal is a planning scenario, not a measured
capacity guarantee. The process accepts one analysis at a time and no
backlog of analysis jobs. Application ingress is bounded to 32 KiB and
five seconds to receive the body, with a 16-connection server limit,
five-second keep-alive and ten-second configured analysis deadline.
A five-second mean analysis time would cap a single worker at about
12 requests/minute before network, health traffic and failures.

## Authorized Render manual deployment

1. Use an approved repository revision containing the backend and frontend
   stacks. In the authorized workspace choose **New → Web Service**.
   Connect the repository and exact approved branch. Choose Docker, keep
   the root directory at the repository root, and set Dockerfile Path to
   `backend/Dockerfile`. Use `/health` as the health check path and disable
   automatic deployment until the review stack is approved.
2. Choose Free only if that workspace can keep spending disabled. Copy
   variable names from [the production environment template](../backend/.env.production.example).
   Leave advisory and live retrieval disabled. Set any authorized Google key
   as a secret in the backend dashboard. Never put provider keys in build
   arguments or static-site variables. Deploy, then copy the HTTPS service URL.
3. Create a Static Site from the same revision, with root directory
   `frontend`, build command `npm ci && npm run build`, and publish
   directory `dist`. Use Node 24 and set only the public
   `CLEARVOTE_API_URL` to the backend URL ending in `/analyze`.
   Add the static site's exact HTTPS origin to the backend's
   `CLEARVOTE_ALLOWED_ORIGIN` and redeploy the backend if needed.
4. Set the same public API URL locally and run
   `npm --prefix frontend run build:extension -- --mode production`.
   Load `extension/dist` unpacked for the authorized demo. Confirm the
   generated host permission names only the chosen API hostname and scheme.
5. Check `/health` over HTTPS, then check `/ready` shows evidence mode and
   the expected configuration booleans. Verify the static site's CORS
   preflight and a public test passage. Missing credentials should produce
   an unavailable result for an eligible claim. Record the deployed commit
   and observed results separately from fixture runs.

Use only status and duration aggregates from application logs. Leave
access logs disabled and do not forward request bodies, query URLs, origins,
provider errors, or headers to monitoring. Review backend 429/503/504 and
health failures after the demo. Check provider log retention and deletion
controls before public access. On free Render, open `/health` once to wake
the demo service before the extension's 15-second client deadline applies.
Avoid automated keepalive traffic. To roll back, restore the previously
verified backend revision and matching static build, then rerun the health,
readiness, and CORS checks.

## Local observations and remaining verification

The locked dependencies installed and passed pip check in a clean Windows
Python 3.14 environment. One native startup reached the first loopback
health response in 1.199 seconds and used approximately 59.1 MiB of process
tree RSS with models disabled. A non-civic request returned
`NO_CHECKABLE_CLAIM`. The startup forced evidence mode even when the parent
environment set the development mock flag. These are one local observation,
not a container or a cloud benchmark. Docker was unavailable on the local
host, so image build, Linux resource sizing, and live endpoint verification
remain pending.
