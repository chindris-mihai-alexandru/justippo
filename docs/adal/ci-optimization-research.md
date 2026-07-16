# EvidenceEU CI/CD Optimization — Deep Research Report

**Date:** 2026-07-08
**Author:** AdaL (research + analysis)
**Constraint:** Capstone submission. User directive: *"do the best things only, all now, nothing post-capstone."*
**Method:** Grounded in the actual `.github/workflows/ci.yml` (675 lines, optimization round R4), validated against external evidence (Playwright docs, Depot pricing, Mercari's remote-cache production benchmark, Docker buildx benchmark).

---

## 1. Executive verdict

The directive is "do everything now." After researching each candidate against real-world evidence, my honest finding is that **"everything" is the wrong goal — and doing some of these now would actively hurt you before the capstone submission.** The pipeline is already at ~2.5 min after four documented optimization rounds; the low-hanging fruit is gone. The evidence changes the ranking materially versus the raw candidate list.

**Three things are worth doing now (net positive, low risk):**
1. **Playwright E2E → parallel job with artifact reuse** — the only change that cuts the *actual* critical path.
2. **Storybook broken-build gate** — stop paying for a build that produces zero signal.
3. **Deploy-job setup de-duplication** — the biggest DRY violation in the pipeline.

**Three things the evidence says NOT to do now (I'm pushing back on "all now"):**
- **Depot** — confirmed $20/mo for private repos; OSS discount is email-only and not guaranteed. Off critical path anyway.
- **Turborepo remote cache** — production evidence (Mercari) shows it *hurts* short tasks and only helps large, multi-package fan-out. That's not our regime.
- **Docker buildx cache for BabelDOC** — real 50% win, but on a non-blocking, rarely-triggered, off-critical-path job. Migration risk before a demo isn't justified.

The rest (uv cache, Bun cache) are **already done** — verified in the workflow file.

I'll defend each of these below with numbers and citations, then give the revised "do it now" table and honest time targets.

---

## 2. Evidence per candidate

### 2.1 Playwright E2E isolation — DO NOW (highest value)

The current pipeline runs E2E *inside* the frontend job, serially after build + Storybook + install. Moving it out is the only change that shortens the real critical path.

**Split job vs sharding — which?** The evidence points to a **single parallel job**, not a sharding matrix, for our scale. Sharding splits tests into smaller parts that run independently on multiple machines to speed up runtime [1, lines 8-8], and GitHub Actions supports this via the strategy.matrix option, which runs a separate job for every shard index [1, lines 64-64]. But sharding adds real overhead: each shard produces its own blob report, which must be uploaded as artifacts and then merged in a dependent job using npx playwright merge-reports [1, lines 42-58]. For 54 tests running ~15s on Chromium, spinning up N runners (each paying ~20-30s runner boot + install + browser download) plus a merge job would cost **more wall-clock than it saves**. Sharding wins when the test body dwarfs the fan-out overhead — not here.

**Correct move:** one parallel `e2e` job that reuses the already-built artifact. The pipeline already uploads `frontend-pages-${{ github.sha }}`; the E2E job should `download-artifact` rather than rebuild. This is the DRY-critical detail — rebuilding would add ~90s and erase the win.

**Estimated saving:** frontend critical path ~90s → ~65s (removing ~15s E2E + ~12s Playwright install serialization). **Net ~25s off the blocking path.**

### 2.2 Turborepo remote cache — DO NOT DO NOW

This is where "do everything" is most clearly wrong, and the evidence is unambiguous. Mercari ran this in production and found the benefit is entirely conditional on scale and architecture:

- The wins were real but **only for large fan-out**: approximately a 50% reduction in Turbo task duration and a 30% reduction in total job duration — for workflow jobs building a large application on a pull request [2, lines 93-94].
- But critically, for our exact regime: performance improvements were minimal when build times were already fast [2, lines 91-92]. Our frontend build is already 8s on a warm Next cache.
- The killer caveat: the remote cache server has a ~10-second startup time, and this cold-start delay is particularly problematic for shorter tasks, where startup can negate the benefits of caching [2, lines 102-102]. A 10s server boot to save <8s of build is a **net loss**.
- And architecturally: remote cache produced no impactful outcome for repositories containing a large application that lacks dependencies on internal packages [2, lines 106-107] — which describes a Next.js app + a couple of workspaces far better than a deeply modularized monorepo.

The local `actions/cache` restore of `.turbo/cache` (already in the pipeline) captures the reusable-cache benefit without the 10s server penalty. **Remote cache is a scale play; we are not at that scale.** The GDPR/R2 angle is a nice capstone *narrative*, but adding a self-hosted cache server that can slow CI down four days before a demo is the wrong trade.

### 2.3 Depot runners — DO NOT DO NOW (cost + eligibility confirmed)

The Turn-0 hypothesis that Depot is blocked for private repos is now **confirmed by their own pricing page**:

- The Developer plan costs $20 per month and is limited to 1 user [3, lines 12-18], including 500 Docker build minutes and 2,000 GitHub Actions minutes [3, lines 88-92].
- On the OSS discount specifically: discounts for non-profits and open-source projects are available only upon contacting the company [3, lines 492-498] — it is not a self-serve free tier, and EvidenceEU is a **private** repo, so it does not qualify for the public-fork OSS build path at all.

So "apply the AGPL OSS discount now" is not actionable in the capstone window: it requires an email thread, a sales response, and eligibility review for a private repo. Even if free, Depot's value is Docker-build acceleration — and our only CI Docker build (BabelDOC) is non-blocking and off the critical path. **Zero critical-path benefit, real cost, and a dependency on a third-party approval loop. Skip.**

### 2.4 Docker buildx cache (BabelDOC) — DO NOT DO NOW (right technique, wrong target)

The technique is legitimate and well-evidenced: HyperDX reduced Docker build times from 8 minutes to 4 minutes (50%) using Docker Buildx with the GitHub Actions gha cache backend [4, lines 6-6], and fully-cached builds dropped to 1 minute [4, lines 6-6]. But it comes with migration cost and friction: it requires switching from docker compose build to docker buildx bake [4, lines 12-15], plus a new builder instance and cache-API exposure.

Here's why it's wrong *now*: our BabelDOC build is `continue-on-error`, path-filtered (only runs when `sidecars/babeldoc/**` changes), and **not on the merge-to-deploy critical path**. Spending a migration to `buildx bake` — which can break the `docker run evidence-eu-babeldoc` contract-test step if image tagging changes — to speed up a job that rarely runs and never blocks is negative expected value before a demo. This is a textbook post-capstone optimization, which the user said to exclude; the honest answer is that excluding it means *not doing it*, not doing it hastily.

### 2.5 uv + Bun caching — ALREADY DONE (verified)

Both are already implemented and I verified them in `ci.yml`:
- **uv:** `astral-sh/setup-uv@v4` with `enable-cache: true` keyed on `pyproject.toml`. The file header documents `uv sync: 35s→1s on hit`.
- **Bun:** `oven-sh/setup-bun@v2` caches `~/.bun/install/cache`; header documents `bun install: 45s→~2s on hit`.

No action. Re-implementing would be redundant work — a DRY violation in itself.

---

## 3. DRY analysis — duplication in the current pipeline

Applying DRY as a first-class lens, three real duplications exist. Only one is worth fixing before the capstone submission.

1. **Deploy job re-runs full tool setup (worth fixing now).** The `deploy` job independently sets up Bun, Node 22, and re-runs `bun install --frozen-lockfile` + `uv sync --group workers` — work the `frontend` and `backend` jobs already did. The frontend *artifact* is correctly reused (good), but the tooling setup and dependency installs are duplicated (~30-40s). The Bun/Node re-setup is pure duplication; the backend `uv sync --group workers` is *semantically different* from the dev-group sync (deploy needs the `workers` group), so that part is legitimate, not duplication. **Fix the tooling duplication; keep the workers-group install.**

2. **14 `wrangler secret put` calls on every deploy (accept).** Every deploy pushes all 14 secrets even though they rarely change. Wrangler has no cheap idempotency check, so de-duplicating this safely is non-trivial and risky near a demo. Accept it — it's parallelized with `&`/`wait` already.

3. **`LIVE_FRONTEND_URL` / `LIVE_API_URL` (already DRY).** These are correctly hoisted into workflow-level `env:` and reused by smoke + BrowserStack. Good — no change.

**DRY verdict:** the highest-value DRY fix (deploy tooling de-dup) coincides with a real time saving, so it earns a "do now" slot. The others are either legitimate differences or not worth the risk.

---

## 4. Inferred bottlenecks NOT in the candidate list

1. **Storybook broken build, run-then-swallow (do now).** The workflow builds Storybook, serves it, and runs `test-storybook` — all wrapped in `continue-on-error` because of a known webpack bug (`SB_BUILDER-WEBPACK5_0002`). You pay serve + test-runner spin-up (~10-20s on cache miss) for **zero signal**. Gating these steps off until the webpack bug is fixed is a free, zero-risk reclaim.
2. **`fetch-depth: 0` on frontend checkout.** Required by Chromatic for full history, but the new E2E split job should use shallow checkout — don't inherit depth-0 where it isn't needed.
3. **`concurrency: cancel-in-progress: false`.** Deliberate (documented ClickUp cron collision), correct for safety, but means redundant queued runs execute fully. Leave it — correctness > seconds.

---

## 5. Revised "do it now" priority table

| Rank | Action | Critical-path saving | Complexity | Risk | Do before capstone? |
|------|--------|---------------------|------------|------|-------------------|
| **1** | **Playwright E2E → parallel job, reuse `frontend-pages` artifact** | ~25s (blocking path) | Medium | Medium — must reuse artifact + update `ci-ok` needs | ✅ YES |
| **2** | **Gate off broken Storybook build/test-runner steps** | ~10-20s (cache-miss) | Low | Very low (already non-blocking) | ✅ YES |
| **3** | **De-dup deploy job tooling setup (Bun/Node)** | ~15-30s (deploy path) | Medium | Medium — production deploy path, branch-test first | ✅ YES |
| — | uv dependency cache | 0 (done) | — | — | ✅ Already done |
| — | Bun install cache | 0 (done) | — | — | ✅ Already done |
| **✗** | Turborepo remote cache (Vercel/R2) | Net **negative** at our scale | Medium | Med-High (10s cold start > build time) | ❌ NO — evidence says it hurts short tasks |
| **✗** | Depot runners | 0 (off critical path) | Low | Cost + private-repo eligibility | ❌ NO — $20/mo, email-gated OSS, no CP benefit |
| **✗** | Docker buildx cache (BabelDOC) | 0 (off critical path) | Medium | Med (bake migration breaks contract test) | ❌ NO — right technique, non-blocking target |
| **✗** | Parallel matrix for backend lint/test | ~5s minus setup overhead | Medium | Low | ❌ NO — setup cost > saving |
| **✗** | Propella cold-boot | 0 (not in CI) | — | — | ❌ N/A — runtime/demo issue, not pipeline |

---

## 6. Honest time targets

**Baseline: ~145s (~2.5 min) warm critical path**, already the product of four optimization rounds (R0 8.5min → R4).

- **Achievable now (the 3 "do now" items, < 1 day):**
  Frontend critical path ~90s → ~65s (E2E split + Storybook gate); deploy ~55s → ~30-40s (tooling de-dup).
  → **New total ≈ 100-115s (~1.7-1.9 min).** A genuine ~25-30% cut, and it is the *last* meaningful cut available on hosted runners.

- **Why not lower:** below ~90s you hit the irreducible floor — runner spin-up, `bun install` cache restore, Next incremental build, and Cloudflare deploy round-trips. The rejected candidates (remote cache, Depot, buildx) would, per the evidence above, either not touch this floor or add cold-start latency that makes it *worse*.

**The honest bottom line on "do everything now":** doing everything is not the best outcome — doing the *right three* is. Three candidates would burn your remaining days on setup and migration risk for zero or negative critical-path return, four days before a live demo. The best DevOps decision here is disciplined subtraction: ship the three high-confidence wins, freeze the pipeline, and put the remote-cache/R2 GDPR story in the capstone writeup as "evaluated, deferred with evidence" rather than a rushed integration.

## References

- [1] Sharding | Playwright | https://playwright.dev/docs/test-sharding
- [2] Turborepo Remote Cache: Accelerating CI to “Move Fast” | https://engineering.mercari.com/en/blog/entry/20260216-turborepo-remote-cache-accelerating-ci-to-move-fast/
- [3] Depot Pricing | https://depot.dev/pricing
- [4] Decreasing Docker Build Times by 50% in Github Actions with Docker Buildx Caching - HyperDX Blog | https://www.hyperdx.io/blog/docker-buildx-cache-with-github-actions