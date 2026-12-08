# ClearVote Backend

The FastAPI scaffold exposes `GET /health`. Text preprocessing is available
and has its own unit tests. [The API contract](../docs/api-contract.md) describes
the `POST /analyze` endpoint.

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

## Try the mock analysis endpoint

Send JSON containing a text field, for example `{"text":"Example claim."}`, to
`POST /analyze`. The endpoint returns a labeled mock `NOT_ENOUGH_EVIDENCE` with no
sources. It performs no verification or retrieval. Invalid JSON or missing or
blank text returns HTTP 422 with `INVALID_REQUEST`. A normalized passage over
5,000 characters returns HTTP 413 with `TEXT_TOO_LONG`.

From the repository root, install the HTTP test dependency and run the suite.

```sh
python -m pip install httpx
python -m unittest discover -s backend/tests -p 'Test*.py' -v
```
