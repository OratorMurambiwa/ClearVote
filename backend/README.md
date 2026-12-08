# ClearVote Backend

The FastAPI backend exposes `GET /health`. Text preprocessing is available
and has its own unit tests. [The API contract](../docs/api-contract.md) describes the `POST /analyze` endpoint.

## Prerequisites

- Python 3.11 or newer with pip.
- A local clone of this repository. See the [root setup guide](../README.md#getting-started).

## Install and start the backend

From the repository root:

```sh
python -m pip install -r backend/requirements.txt
python -m uvicorn backend.app.main:app --reload
```

Use `python3` in place of `python` if that is how your interpreter is named.
Open [the local health endpoint](http://127.0.0.1:8000/health) with the server
running. With the default configuration, it returns:

```json
{"status":"ok","environment":"development"}
```

## Run the preprocessing tests

From the repository root:

```sh
python -m unittest backend.tests.TestAnalyzeRequestPreprocessor
```

Expected output includes `Ran 7 tests` and `OK`. The suite uses the Python
standard library and covers valid input, whitespace normalization, empty and
non-string input rejection, and the 5,000-character limit. If Python cannot
import `backend`, check that your terminal is in the repository root.

## Configuration and current behavior

The backend reads `CLEARVOTE_ENV` from the process environment and defaults to
`development`. The [example environment file](.env.example) documents available
configuration names. Uvicorn's command above uses the process environment
directly.

Configure browser access using `CLEARVOTE_ALLOWED_ORIGIN`, a comma-separated
list of exact origins. Development defaults to `http://localhost:5173` and
`http://127.0.0.1:5173`. Production defaults to an empty allowlist and rejects
wildcards. The API does not permit cross-origin credentials.

`CLEARVOTE_ANALYSIS_TIMEOUT_SECONDS` defaults to 10 seconds. A deadline returns
HTTP 504 with `SERVICE_UNAVAILABLE`. Unexpected analysis errors return HTTP 500
with `ANALYSIS_FAILED`. Both omit exception details and request text.

No API keys are required for the health check or tests. Keep credentials out of
source control. The extension and backend can be verified independently.
The analysis flow defaults to attribution-first evidence retrieval.


## Analysis and readiness

`POST /analyze` uses the evidence pipeline by default. Set
`CLEARVOTE_GOOGLE_FACT_CHECK_API_KEY` in the backend environment for authorized
Google searches. Optional live retrieval requires
`CLEARVOTE_ENABLE_LIVE_RETRIEVAL=1` and a server-side `TAVILY_API_KEY`.
The disabled-by-default advisory ranker accepts `CLEARVOTE_ADVISORY_MODEL=bart`
with optional model dependencies and a locally cached checkpoint.

A development mock is available only with `CLEARVOTE_ENV=development`
and `CLEARVOTE_ENABLE_MOCK_ANALYSIS=1`. The mock is explicitly labeled.
The `/ready` endpoint reports configuration presence and mode without
provider calls or exposing credentials. It does not establish provider
availability. The analysis worker uses a single slot, holds it until any
timed-out job exits, and rejects excess requests with a structured 503.
