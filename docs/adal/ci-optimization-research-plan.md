# CI/CD Optimization — Deep Research Plan

**Date:** 2026-07-08
**POC:** Mihai / AdaL
**Deadline constraint:** Capstone submission. User directive: "nothing post-capstone — all done now."
**TL;DR:** Validate (with external evidence) which of the 8 CI candidates + inferred wins are genuinely worth doing *before the capstone submission*. Honest pushback where "do it now" is wrong (e.g. Depot private-repo block). Apply DRY.

## Research questions
1. Playwright E2E in GitHub Actions — is a parallel *split job* or *sharding matrix* the best practice? Artifact-reuse pattern? Cost of runner fan-out vs saving?
2. Turborepo remote cache — Vercel free tier vs self-hosted Cloudflare R2 (AdiRishi impl). Real perf, setup cost, GDPR/data-residency truth. Worth it for a low-parallelism solo repo NOW?
3. Depot runners — definitive eligibility for a PRIVATE repo. Is the "AGPL OSS discount" real for private? Cost NOW?
4. Docker buildx `type=gha` cache for docker-compose/bake — real saving, friction, break risk on BabelDOC contract test.
5. uv + Bun caching — confirm current impl is already best-practice (no-op validation).
6. GitHub Actions irreducible floor — runner spin-up, checkout depth, what's the realistic minimum?
7. Storybook broken webpack build — keep-and-swallow vs disable.

## Known unknowns / what I might be wrong about
- Whether remote cache helps AT ALL at solo/low-PR volume (my Turn-0 claim: marginal).
- Depot private-repo eligibility (Turn-0 claim: blocked — needs hard confirmation).
- Whether E2E *sharding* beats *single-split-job* at only 54 tests / ~15s.
- Whether "do everything now" is even net-positive vs risk before a demo.

## Search strategy
Landscape: Playwright sharding, Turbo remote cache CF R2, Depot pricing/OSS, buildx gha cache, GH Actions floor.
Depth: fetch official docs (Turborepo, Playwright, Depot, Docker) + the AdiRishi CF impl README + benchmark blogs.
Validation: search for contradicting evidence on remote-cache value at low volume.

## Report structure (target ~2500-3500 words)
1. Verdict up front (do-now vs don't, with the honesty flag)
2. Evidence per candidate (perf numbers, complexity, break risk)
3. DRY analysis (duplication in current pipeline)
4. Revised "all now" priority table + realistic time targets
5. Explicit risks / what I'd refuse to do before the capstone submission