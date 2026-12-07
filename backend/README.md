# ClearVote Backend

The FastAPI scaffold exposes `GET /health`. Text preprocessing is available
and has its own unit tests. [The API contract](../docs/api-contract.md) describes
the planned `POST /analyze` endpoint.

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
directly. `CLEARVOTE_ALLOWED_ORIGIN` is reserved for CORS configuration.

No API keys are required for the health check or tests. Keep credentials out of
source control. The extension and backend can be verified independently.
Claim detection, evidence retrieval, and HTTP analysis remain future work.
