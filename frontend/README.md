# ClearVote frontend

Use Node 24 and run commands from the repository root.

```sh
npm --prefix frontend ci
npm --prefix frontend run dev
```

Open the local Vite URL. The website has these routes.

| Route | Availability |
| --- | --- |
| `/` | Landing page and five static examples at `/#results`. No backend required. |
| `/privacy/` | Draft policy and GitHub feedback. Emitted as its own static HTML entry. |
| `/analysis` | Development and testing only. Start the local backend on port 8000. |
| `chrome-extension://<extension-id>/src/results.html` | Learn More results inside the packaged extension, using its existing one-use handoff. |

Build a public preview with `npm --prefix frontend run build` and serve
`frontend/dist`, or run `npm --prefix frontend run preview`. The website's
production build excludes the live analysis form. The demo uses fictional
fixtures and sends no claims. The Inter font is served locally under the
[SIL Open Font License](public/fonts/OFL.txt).

## Chrome Web Store release

Both settings default to unpublished. After approval of the public
release and its store listing, set `CLEARVOTE_PUBLIC_RELEASE=1` and
`CLEARVOTE_CHROME_WEB_STORE_URL` to the official HTTPS listing. Use the
build process environment or an ignored Vite environment file such as
`frontend/.env.production.local`. Rebuild and verify all installation
links resolve to the approved listing. Missing or invalid settings leave
the button disabled. The public site contains no extension package.

Build the extension separately with
`npm --prefix frontend run build:extension -- --mode development` for
loopback, `--mode testing` for fixtures, or the default production mode
using a non-loopback HTTPS `CLEARVOTE_API_URL` ending in `/analyze`.
Keep credentials on the backend. See the [extension guide](../extension/README.md)
and [backend guide](../backend/README.md).

## Checks

Run `npm --prefix frontend run lint` and `npm --prefix frontend test`.
The [fixture demo](../docs/demo.md) covers extension browser setup.
With a testing-mode preview on port 5173 and Chromium available, run
`node --test frontend/tests/browser/*.test.cjs`. Set `CLEARVOTE_SCREENSHOTS`
to an absolute folder to save desktop and mobile screenshots.
