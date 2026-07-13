# Issue #75 Remaining Work Handoff

**Prepared:** 2026-07-13  
**Current main commit:** `db42d448cafad49bbbece55c427bbecc04c12580`  
**Latest production CI run:** [29234540482](https://github.com/chindris-mihai-alexandru/evidence-eu/actions/runs/29234540482)  
**Completed evidence:** [Issue #75 closure evidence](issue-75-closure-evidence.md)

## Current status

The implementation and required production path are complete. The latest main workflow completed
successfully: backend, frontend, 44 Chromium tests, Cloudflare deployment, BrowserStack, and the
no-interception production login → upload/OCR → translation → SSE search suite passed.

Do not reopen completed CI implementation work unless a regression is found. The remaining work is
evidence capture, one performance re-baseline, and final issue administration.

## Required before closing Issue #75

### 1. Capture Datadog RUM p95

- Sign in to the EvidenceEU Datadog organization.
- Open RUM Explorer for the production frontend.
- Select the production environment and a time window containing traffic from run `29234540482`.
- Record the p95 page-load/Core Web Vitals measurement and the exact time window.
- Capture a screenshot that includes the application, environment, percentile, time window, and value.
- Archive the screenshot under `docs/testing/evidence/issue-75/` and link it from
  `issue-75-closure-evidence.md`.
- If there is insufficient RUM traffic, run a small controlled production navigation session first
  and state that limitation beside the captured result.

### 2. Capture current Sentry error status

- Sign in to the EvidenceEU Sentry organization and open the production project.
- Select the production environment and the same evidence window where practical.
- Capture the unresolved/current error count and issue status; do not claim zero errors if the
  dashboard is filtered to an empty or incorrect environment.
- Archive the screenshot under `docs/testing/evidence/issue-75/` and link it from
  `issue-75-closure-evidence.md`.
- Triage any current production error before closing the issue, or document its owner and why it is
  explicitly accepted.

### 3. Remediate and revalidate live Hindsight performance

Production Hindsight retrieval is functional and has now been baselined. The 2026-07-13 10-VU run
recorded full-stream p95 of 11.486s, missing NFR-01. The 50-VU run recorded 39.27% errors, missing
NFR-02; a diagnostic rerun identified Hindsight Cloud HTTP 429 rate limiting on every captured
failure. The older 50-user baseline measured the stub path and must not be presented as real-RAG
latency or capacity evidence.

- Deploy the bounded, `Retry-After`-aware Hindsight 429 retry change.
- Warm production and repeat both the 10-user normal-load and 50-user capacity scenarios.
- If 429 errors persist, request managed-service capacity or change the hosting plan; do not disguise
  the provider limit with the historical stub result.
- Profile Hindsight recall and Apertus answer generation separately before revising the latency target
  or retrieval budget.

## Non-blocking follow-up discovered in the final run

### Lighthouse execution failure

The overall workflow succeeded because Lighthouse is informational, but job `86767043818` in run
`29234540482` failed during `Run Lighthouse against deployed frontend` before score reporting. The
previous archived report remains available as artifact `8272258681` from run `29232406391`
(performance 77, accessibility 100, FCP 1.8 s, LCP 6.1 s; expires 2026-10-11).

Investigate with:

```bash
gh run view 29234540482 --job 86767043818 --log-failed
```

Classify the failure as runner/browser infrastructure, network availability, or application audit
failure. Re-run only the affected workflow when possible. If a new report is produced, archive it
and update the evidence file. Performance below the configured target remains non-blocking but must
be reported accurately.

## Known warnings that require a separate decision

- The deploy log warns that Cloudflare `compatibility_date` values are stale. Updating the three
  `wrangler.toml` files requires explicit approval and local deployment testing; do not change them
  as part of evidence-only closeout.
- GitHub cache restore/save availability has been intermittent. This is an external service issue and
  helps explain warm-run variance; do not enable dormant remote Turbo cache or Depot.
- The measured warm production critical path was 275 s. The evidence-backed target is now ≤300 s;
  the original ≤115 s target is not achievable on the current runner and workflow architecture.

## Final closeout checklist

- [ ] Datadog RUM p95 screenshot archived and linked.
- [ ] Sentry production error-status screenshot archived and linked.
- [ ] Any current Sentry errors triaged or explicitly accepted with an owner.
- [ ] Live Hindsight 50-user performance baseline recorded, or tracked as a separate named NFR task.
- [ ] Latest Lighthouse failure classified and evidence updated if a new report is available.
- [ ] `issue-75-closure-evidence.md` contains final links and no deferred-evidence wording.
- [ ] Issue #75's last evidence checkbox is checked.
- [ ] A closing comment links the production run, static/live Playwright artifacts, Datadog capture,
  Sentry capture, and performance report.
- [ ] Issue #75 is closed only after every required evidence item is verifiable.

## Validation before merging the handoff updates

```bash
make lint
cd backend && uv run pytest tests/ -q
```

For any workflow edit, also parse every workflow YAML file and re-check the `needs` graph for missing
dependencies or cycles. Preserve the production deployment lock and explicit last-known-good rerun
rollback procedure documented in `issue-75-closure-evidence.md`.

## Deviations from plan

- Authenticated Datadog and Sentry captures were not available to the original implementer, so this
  document provides reproducible capture criteria instead of inventing dashboard results.
- The final production run exposed an informational Lighthouse execution failure after all required
  deployment and Playwright paths passed; it is recorded as follow-up rather than silently omitted.
