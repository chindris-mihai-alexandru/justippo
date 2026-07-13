# CI Path-Filter Evidence

Issue #75 requires documentation-only changes on `main` to avoid backend, frontend, end-to-end, visual, and deployment work.

## Expected classification

For a commit whose changed paths are all under `docs/`:

| Job | Expected result |
| --- | --- |
| Detect changes | Success |
| Backend | Skipped |
| Frontend | Skipped |
| BabelDOC Sidecar | Skipped |
| Playwright Chromium | Skipped |
| Chromatic | Skipped |
| CI OK | Success |
| Deploy to Cloudflare | Skipped |
| Lighthouse | Skipped |
| BrowserStack | Skipped |

## Proof protocol

1. Merge the path-filter correction from PR #155.
2. Submit this file as the only changed repository path.
3. Confirm the pull-request workflow matches the expected classification.
4. Merge the documentation-only pull request.
5. Confirm the resulting `main` push matches the same classification.
6. Record both workflow URLs and conclusions in the Issue #75 closure evidence.

This proof deliberately changes no application, test, build, deployment, or workflow file.

## Recorded proof

| Event | Commit / PR | Workflow run | Result |
| --- | --- | --- | --- |
| Pull request | PR #156 | [29230362690](https://github.com/chindris-mihai-alexandru/evidence-eu/actions/runs/29230362690) | Detect changes and CI OK succeeded; all heavy jobs and deployment skipped |
| `main` push | `34bb20c` | [29230503019](https://github.com/chindris-mihai-alexandru/evidence-eu/actions/runs/29230503019) | Detect changes and CI OK succeeded; backend, frontend, sidecar, E2E, visual, deployment, and post-deployment jobs skipped |

The actual documentation-only `main` push therefore proves the corrected path-filter behavior.
