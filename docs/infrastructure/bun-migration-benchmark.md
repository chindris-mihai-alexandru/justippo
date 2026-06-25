# Bun + Turborepo Migration — Benchmarks

> Created: 2026-06-25 | Sprint 3 | Owner: Mihai Chindriș
>
> **Status: Template — fill in actual numbers after first CI run with Bun.**

## Methodology

- **Environment**: GitHub Actions self-hosted runner (macOS, ARM64)
- **Before**: Node.js 22 + npm ci + package-lock.json (commit `<SHA>`)
- **After**: Bun 1.3.14 + bun install --frozen-lockfile + bun.lock + Turborepo (commit `<SHA>`)
- **Metrics**: Median of 3 runs (warm cache) and 3 runs (cold cache)
- **Test suite**: Full CI pipeline (lint → test → build → E2E)

## Before/After Comparison

| Metric | Node.js + npm (Before) | Bun + Turborepo (After) | Improvement |
|--------|----------------------|------------------------|-------------|
| Install time (cold cache) | _TBD_ s | _TBD_ s | _TBD_× faster |
| Install time (warm cache) | _TBD_ s | _TBD_ s | _TBD_× faster |
| Lint (ESLint) | _TBD_ s | _TBD_ s | _TBD_% |
| Unit tests (Vitest) | _TBD_ s | _TBD_ s | _TBD_% |
| Build (Next.js) | _TBD_ s | _TBD_ s | _TBD_% |
| Storybook build | _TBD_ s | _TBD_ s | _TBD_% |
| E2E (Playwright Chromium) | _TBD_ s | _TBD_ s | _TBD_% |
| **CI total pipeline (cold)** | **_TBD_ min** | **_TBD_ min** | **_TBD_% faster** |
| **CI total pipeline (warm)** | **_TBD_ min** | **_TBD_ min** | **_TBD_% faster** |
| Cloudflare Pages build time | _TBD_ s | _TBD_ s | Similar (expected) |

## Expected Improvements (from research)

Based on Bun 1.3 benchmarks and similar Next.js 14 monorepo migrations:

| Metric | Expected | Source |
|--------|----------|--------|
| Install time (cold) | 7.5× faster (45s → 6s) | Bun official benchmarks |
| Install time (warm) | 7× faster (30s → 4s) | setup-bun cache |
| CI pipeline total | 40-60% faster | Turborepo caching + Bun install |
| Build time | 3-4× faster | Bun's native TS transpiler |
| Cloudflare Pages build | No regression | Build output is V8-compatible |

## How to Capture Metrics

### Local (Quick Check)

```bash
# Before (Node.js)
cd frontend && time npm ci && time npm run build && time npm run test

# After (Bun)
cd frontend && time bun install && time bun run build && time bun run test
```

### CI (Authoritative)

1. Note the last CI run time before merge (Node.js baseline)
2. After merge, trigger 3 CI runs (cold cache — push a change to bust cache)
3. Trigger 3 more CI runs (warm cache — no changes, cache hit)
4. Record median times in the table above
5. Use GitHub Actions `workflow_run` event to capture total duration

### Turborepo Cache Hit Rate

```bash
# In CI logs, look for:
# "• Full Turborepo cache miss" → cold run
# "• Cached output restored" → warm run
# Record cache hit rate in benchmark doc
```

## Notes

- Cloudflare Pages build time should remain similar — the build output (`next build`) is Node.js/V8-compatible regardless of whether Bun or Node runs the build command.
- Playwright E2E times should be unchanged — Playwright runs under Node.js (Bun unsupported).
- Storybook test-runner times should be unchanged — uses Playwright under the hood.
- The primary speed gains are in: (1) `bun install` vs `npm ci`, (2) Turborepo task caching across runs.
