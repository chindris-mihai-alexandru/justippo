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
| Datadog RUM p95 | Production `evidence-eu-frontend` RUM Explorer, Views, p95 Loading Time, past 1 day, 279 measured views | **1.56 s; Pass** against NFR-09 ≤3 s |
| Sentry production status | `is:unresolved environment:production`, 14-day window | Three unresolved frontend findings reviewed and accepted below |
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

## Authenticated observability evidence

Authenticated dashboard evidence was captured on 2026-07-13 and archived with the submission
material:

- [Datadog RUM p95 screenshot](evidence/issue-75/datadog-rum-p95-2026-07-13.jpg)
- [Sentry production unresolved screenshot](evidence/issue-75/sentry-production-unresolved-2026-07-13.jpg)

### Datadog RUM

The Datadog US5 RUM Explorer query selected application `evidence-eu-frontend`, event type `Views`,
user sessions, p95 of `@view.loading_time`, and the past-one-day window (UTC+02:00). The application
configuration declares `env: production`. The result was **1.56 seconds across 279 measured views**,
which passes NFR-09's ≤3-second threshold.

### Sentry production triage

Sentry was filtered to `is:unresolved environment:production` over 14 days. The rendered result
contained three issues; none is represented as a zero-error result or silently resolved:

| Sentry issue | Observed production evidence | Triage / acceptance |
| --- | --- | --- |
| `EVIDENCE-EU-FRONTEND-4` — `TypeError: l.uJ is not a function` | One Firefox event on `/search`; stack is inside `nr-spa-1.318.0.min.js` / `nr-loader-spa-current.min.js` | Accepted as third-party New Relic browser-agent noise; no EvidenceEU application frame identifies a product regression |
| `EVIDENCE-EU-FRONTEND-3` — hydration mismatch | 18 `/viewer` events; last seen in release `b2bcc99` | Accepted as a prior-release finding; no event is present in the newer `607beeb` release used by the current production evidence |
| `EVIDENCE-EU-FRONTEND-1` — unhandled promise rejection | Two events; breadcrumbs identify `Tolgee: Failed to fetch record for "en"`; last seen in older releases | Accepted as a transient localization-CDN failure because committed `en`/`de`/`fr` static data is the product fallback; no recurrence appears in the newer release |

This completes Issue #75's authenticated dashboard-capture requirement while preserving the actual
production findings. It does not claim that the unfiltered Sentry project has zero historical issues.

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
- Authenticated Datadog and Sentry access became available after the original evidence pass. The
  follow-up captured the required production filters and values; Sentry contained three findings, so
  the closure evidence records explicit triage instead of making a zero-error claim.
- Hindsight remediation is tracked in Issue #166 so the failed NFRs retain an owner without obscuring
  the completed Issue #75 CI/CD scope.
