# ClearVote frontend

Use Node 24. Run `npm --prefix frontend ci` from the repository root.
Start the [backend](../backend/README.md) on port 8000.

| Mode | React site | Extension |
| --- | --- | --- |
| Development | `npm --prefix frontend run dev` | `npm --prefix frontend run build:extension -- --mode development` |
| Testing | `npm --prefix frontend run build -- --mode testing` | `npm --prefix frontend run build:extension -- --mode testing` |
| Production | `npm --prefix frontend run build` | `npm --prefix frontend run build:extension` |

Dev and test modes default to `http://127.0.0.1:8000/analyze`. Production
requires a non-loopback HTTPS `/analyze` URL. Set `CLEARVOTE_API_URL` in the
build process or copy the [example](.env.example) to the corresponding
ignored local Vite environment file, such as `.env.production.local`.
The legacy extension-specific variable remains an extension-only fallback.

The API endpoint and mock policy are the only injected values. Keep
provider credentials on the backend. Development and testing support
labeled mock responses; production clients reject them.

Load the packaged extension from `extension/dist` or serve the static
website from `frontend/dist`. The site and extension both POST the
passage to the configured endpoint. See the [extension guide](../extension/README.md)
for unpacked loading and the [backend guide](../backend/README.md) for CORS.

Run `npm --prefix frontend test` and `npm --prefix frontend run lint`.
