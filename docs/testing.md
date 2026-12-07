# Automated checks

| Option | Fit for the current stack |
| --- | --- |
| Python unittest and Node's test runner | Run the existing Python suite and lightweight extension tests with built-in runners. |
| pytest and Vitest | Offer richer fixtures and watch workflows, with new dependencies and migration work for the current suite. |
| Playwright | Covers Chrome interactions and end-to-end flows once there is a working integration to exercise. |
| GitHub Actions or local-only checks | Actions provides consistent pull request checks. Local checks give quicker feedback while editing. |

The initial workflow uses GitHub Actions, unittest, the Node test runner,
and the frontend's existing lint and build scripts. This comparison covers
setup and stack fit. It does not report performance measurements.

Run from the repository root with Python 3.11 or newer and Node 24:

```sh
python -m pip install -r backend/requirements-dev.txt
python -m unittest discover -s backend/tests -p 'Test*.py' -v
python -m unittest discover -s ai -p 'Test*.py' -v
npm --prefix frontend ci
npm --prefix frontend run lint
npm --prefix frontend run build -- --mode testing
npm --prefix frontend run test --if-present
node --test extension/tests/*.test.cjs
```

The workflow runs for pull requests and pushes to main with read-only repository
permissions. It needs no provider credentials. The manifest smoke test checks
packaging references. Verify browser interactions separately in Chrome.

Use the [fixture demo](demo.md) and [local development](local-development.md)
for the packaged extension and website tests. CI builds both production
packages with a non-live HTTPS fixture endpoint, then uses a separate
testing build for Chromium. No job requires provider credentials.
