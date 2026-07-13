# Issue #75 Closure Evidence

**Date:** 2026-07-13  
**Controlled baseline commit:** `cb9a7ef6418bc1da5be1f4a23a024d0fe5e9af55`

**Latest deployed performance-fix commit:** `7f8d4633542786d759d527409b6b6315ba1d9f3a`

**Pull requests:** [#157](https://github.com/chindris-mihai-alexandru/evidence-eu/pull/157),
[#163](https://github.com/chindris-mihai-alexandru/evidence-eu/pull/163), and
[#164](https://github.com/chindris-mihai-alexandru/evidence-eu/pull/164)

**Controlled workflow:** [run 29232406391](https://github.com/chindris-mihai-alexandru/evidence-eu/actions/runs/29232406391)
**Latest deployment workflow:** [run 29254575276](https://github.com/chindris-mihai-alexandru/evidence-eu/actions/runs/29254575276)

## Closure results

| Requirement | Evidence | Result |
| --- | --- | --- |
| PR #154 merged and production deployed | PR #154 merge `2c3e91f`; production run `29229441273` | Pass |
| Documentation-only fast path | PR #156 and main run `29230503019`; backend, frontend, sidecar, E2E, visual, deploy, and post-deploy jobs skipped | Pass |
| Early architecture validation | `Validate frontend architecture` runs immediately after dependency installation | Pass |
| Playwright uses production output | `playwright.config.ts` serves `frontend/out`; 44/44 Chromium tests pass | Pass |
| No-interception production suite | Two live runs cover anonymous landing, email/password login, upload/OCR, translation, and SSE search | Pass |
| Canonical authentication wording | Issue #75 uses email/password registration/login, not Matrix login | Pass |
| Live Hindsight functionality | Real retrieval results, answer chunks, and terminal `done` recorded in `performance-report.md` | Functional pass; NFR remediation tracked in #166 |
| Dormant cache decision | `ci.yml` points to `docs/adal/ci-optimization-implementation.md` §2 | Pass |

Reconnect and application-error behavior remain deterministic isolated E2E cases because forcing
those failures on the deployed production API would require interception or intentionally degrading
the live service. The no-interception suite covers the complete production success path; the isolated
search suite covers retry, SSE error, and terminal-event behavior.

## Controlled critical-path measurements

The two executions used the same commit. Attempt 2 immediately reran attempt 1, so the runner and
dependency/build caches had been primed. Critical path is measured from workflow creation until the
`Deploy to Cloudflare` job completed; informational jobs after deployment are excluded.

| Measurement | Attempt 1 | Attempt 2 (warm) |
| --- | ---: | ---: |
| Detect changes | 17 s | 18 s |
| Backend job | 122 s | 131 s |
| Frontend job | 100 s | 76 s |
| Frontend Next.js build step | 29 s | 18 s |
| Deploy job | 113 s | 110 s |
| Post-deploy smoke step | 26 s | 18 s |
| **Creation → deployed** | **267 s** | **275 s** |
| Post-deploy live E2E | 51 s, pass | 55 s, pass |

The original ≤115-second goal is rejected by measurement. The backend verification and deployment
phases alone take 241 seconds in the warm attempt before scheduling overhead. The revised target is
**≤300 seconds (5 minutes) from workflow creation to successful production deployment** on the
current self-hosted macOS ARM64 runner. A future reduction below 115 seconds requires changing the
test/deploy architecture or runner capacity, not another cache toggle.

## Archived reports

GitHub Actions retains the green reports from the warm attempt:

| Artifact | Artifact ID | Retention / expiry | Result |
| --- | ---: | --- | --- |
| [`playwright-report-cb9a7ef...`](https://github.com/chindris-mihai-alexandru/evidence-eu/actions/runs/29232406391/artifacts/8272201625) | `8272201625` | 30 days / 2026-08-12 | 44 Chromium tests passed against `frontend/out` |
| [`playwright-live-report-cb9a7ef...`](https://github.com/chindris-mihai-alexandru/evidence-eu/actions/runs/29232406391/artifacts/8272261097) | `8272261097` | 30 days / 2026-08-12 | Production login → OCR → translation → SSE search passed |
| [`lighthouse-report-cb9a7ef...`](https://github.com/chindris-mihai-alexandru/evidence-eu/actions/runs/29232406391/artifacts/8272258681) | `8272258681` | 90 days / 2026-10-11 | Performance 77, accessibility 100, FCP 1.8 s, LCP 6.1 s |

## Outstanding authenticated evidence

| Evidence | Current status | Required action |
| --- | --- | --- |
| Datadog RUM p95 | Not captured; team invitation is pending | Capture the production application, environment, percentile, time window, and value |
| Sentry production error status | Not captured; Sentry is signed out in the current browser session | Open the production project, capture current/unresolved issues, and triage or explicitly accept each current error |

These are Issue #75 closure prerequisites. No zero-error, percentile, or dashboard-status claim is made
until the authenticated screenshots are archived under `docs/testing/evidence/issue-75/` and linked here.

## Separately tracked NFR remediation

Issue [#166](https://github.com/chindris-mihai-alexandru/evidence-eu/issues/166) owns the remaining
Hindsight capacity and latency work. The post-fix baseline remains a failed NFR result: 10-VU
full-stream p95 was 10.037s and the 50-VU error rate was 31.33%, with every failure classified as a
Hindsight HTTP 429. Moving remediation to a named issue does not change those results.

## YAML, graph, and rollback validation

- Ruby parsed `.github/workflows/ci.yml` successfully.
- A programmatic graph check found 12 jobs, no missing `needs` references, and no cycles.
- `ci-ok` depends only on backend and frontend; the informational BabelDOC job cannot delay deploy.
- Deploy depends on `ci-ok`, backend, and frontend. Post-deployment live E2E depends on a successful deploy.
- The production deployment lock remains `deploy-production` with `cancel-in-progress: false`.
- Backend and proxy deploy exit codes are captured independently; either failure stops secrets,
  frontend deployment, smoke checks, and live E2E.
- There is no unsafe automatic rollback after a partial Cloudflare deployment. Recovery is an explicit
  rerun of the last known-good main commit, preserving auditable deployment history.
- The runner reports version 2.335.1, above the Node 24 action minimum. The final evidence changes
  upgrade `actions/cache` to v5, `upload-artifact` to v7, `download-artifact` to v8, and
  `astral-sh/setup-uv` to v8.1.0 to remove the Node 20 deprecation annotations observed during the
  controlled and final production runs.

## Deviations from plan

- The live dry run exposed OCR language code `und`; unsupported OCR source languages are now normalized
  to `en` before translation, with a regression test.
- The measured critical path did not meet ≤115 seconds, so the target is revised to ≤300 seconds with
  two controlled runs as evidence.
- Authenticated Datadog and Sentry evidence was unavailable during this update and remains explicitly
  unverified; the document now states the exact evidence required instead of placeholder language.
- Hindsight remediation is tracked in Issue #166 so the failed NFRs retain an owner without obscuring
  the completed Issue #75 CI/CD scope.
