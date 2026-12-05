# ClearVote Backend

FastAPI backend for the ClearVote browser extension and results page.

## Requirements

- Python 3.11+
- pip

## Install Dependencies

From the project root:

```powershell
pip install -r backend\requirements.txt
```

## Run the Backend

From the project root:

```powershell
python -m uvicorn backend.app.main:app --reload
```

The API will run locally at:

```text
http://127.0.0.1:8000
```

## Health Check

With the backend running, open:

```text
http://127.0.0.1:8000/health
```

Expected response:

```json
{
  "status": "ok",
  "environment": "development"
}
```

## Run Preprocessing Tests

From the project root:

```powershell
python -m unittest backend.tests.TestAnalyzeRequestPreprocessor
```

Expected output includes:

```text
Ran 7 tests
OK
```

The preprocessing tests cover:

- valid text input
- whitespace normalization
- empty input rejection
- non-string input rejection
- the 5,000-character request limit

## Environment Configuration

`backend/.env.example` documents the environment variables used by the backend.

Current configuration includes:

```text
CLEARVOTE_ENV=development
CLEARVOTE_ALLOWED_ORIGIN=http://localhost:5173,http://127.0.0.1:5173
CLEARVOTE_ANALYSIS_TIMEOUT_SECONDS=10
```

A local `.env` file can be added later when environment-specific configuration or secrets are required.

Do not commit `.env` files, API keys, or other secrets.

## Current Backend Features

The backend currently includes:

- FastAPI application setup
- `/health` endpoint
- application configuration
- request text preprocessing
- whitespace normalization
- input validation
- 5,000-character request limit

POST `/analyze` accepts JSON such as `{"text":"Example claim."}`. It returns a
mock `NOT_ENOUGH_EVIDENCE` response with no sources. The mock performs no
verification or retrieval. Invalid JSON or missing/blank text returns HTTP
422 with `INVALID_REQUEST`. Normalized passages over 5,000 characters return
HTTP 413 with `TEXT_TOO_LONG`.

Install `httpx` alongside the backend requirements to run the HTTP tests:

```powershell
python -m pip install httpx
python -m unittest discover -s backend/tests -p 'Test*.py' -v
```
Configure browser access with a comma-separated list of exact origins,
including any results site or extension origin. Production defaults to an
empty cross-origin allowlist and rejects wildcard configuration. The API
does not permit cross-origin credentials.

The analysis timeout defaults to 10 seconds. A deadline returns HTTP 504
with `SERVICE_UNAVAILABLE`. Unexpected analysis errors return HTTP 500
with `ANALYSIS_FAILED`. Both responses omit exception details and request text.
