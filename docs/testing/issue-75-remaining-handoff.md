# Issue #75 Remaining Work Handoff

**Prepared:** 2026-07-13  
**Current audited main commit:** `9d13c58cb53bbc605520a417b7b4cb31ead58215`

**Latest production deployment:** [29254575276](https://github.com/chindris-mihai-alexandru/evidence-eu/actions/runs/29254575276)
**Completed evidence:** [Issue #75 closure evidence](issue-75-closure-evidence.md)

## Current status

The implementation and required production path are complete. The latest main workflow completed
successfully: backend, frontend, 44 Chromium tests, Cloudflare deployment, BrowserStack, and the
no-interception production login → upload/OCR → translation → SSE search suite passed.

Do not reopen completed CI implementation work unless a regression is found. The remaining Issue #75
work is authenticated observability evidence capture and final issue administration. Hindsight
performance remediation is owned separately by
[#166](https://github.com/chindris-mihai-alexandru/evidence-eu/issues/166).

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
- Open **Issues**, filter to `environment:production` and unresolved/current issues, and record the
  result count. Open an issue's **Events** view for captured event details and stack traces; use
  **Logs** only if log ingestion is enabled for the organization.
- The production organization and project slugs are injected through the `SENTRY_ORG` and
  `SENTRY_PROJECT` GitHub secrets and are intentionally not recoverable from repository content.
- Select the production environment and the same evidence window where practical.
- Capture the unresolved/current error count and issue status; do not claim zero errors if the
  dashboard is filtered to an empty or incorrect environment.
- Archive the screenshot under `docs/testing/evidence/issue-75/` and link it from
  `issue-75-closure-evidence.md`.
- Triage any current production error before closing the issue, or document its owner and why it is
  explicitly accepted.

## Separately tracked NFR remediation

Production Hindsight retrieval is functional, and bounded `Retry-After`-aware retry is deployed.
The post-fix 2026-07-13 10-VU run recorded full-stream p95 of 10.037s, missing NFR-01. The post-fix
50-VU run recorded 31.33% errors, missing NFR-02; every failure remained a Hindsight Cloud HTTP 429.
The older 50-user baseline measured the stub path and must not be presented as real-RAG latency or
capacity evidence. Issue #166 owns the provider-capacity decision, stage-level profiling, remediation,
and controlled reruns. Separating that work does not convert either failed NFR into a pass.

- Request managed-service capacity or change the hosting plan; application retry improved the error
  rate from 39.27% to 31.33% but cannot satisfy the <1% target.
- Profile Hindsight recall and Apertus answer generation separately before revising the latency target
  or retrieval budget.

## Resolved follow-up

The informational Lighthouse runner cleanup was completed in
[#161](https://github.com/chindris-mihai-alexandru/evidence-eu/pull/161). The previously archived report
remains available as artifact `8272258681` from run `29232406391` (performance 77, accessibility 100,
FCP 1.8 s, LCP 6.1 s; expires 2026-10-11).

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
- [x] Live Hindsight baseline recorded and remaining remediation tracked by Issue #166.
- [x] Lighthouse runner cleanup completed by PR #161.
- [ ] `issue-75-closure-evidence.md` contains final authenticated links and no placeholder evidence language.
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

- Authenticated Datadog and Sentry captures are not available in the current browser session, so they
  remain explicit, unverified closure prerequisites instead of being represented as completed.
- Hindsight remediation moved to Issue #166 after the valid production baseline isolated provider
  capacity and latency as NFR work independent of the completed CI/CD implementation.
- PR #161 resolved the informational Lighthouse runner cleanup.
