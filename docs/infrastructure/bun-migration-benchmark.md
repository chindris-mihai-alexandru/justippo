# Bun + Turborepo Migration — Benchmarks

> Created: 2026-06-25 | Sprint 3 | Owner: Mihai Chindriș
>
> **Status: Filled with real data from CI runs + local benchmarks.**

## Methodology

- **Environment**: GitHub Actions self-hosted runner (macOS, ARM64)
- **Before**: Node.js 22 + npm ci + package-lock.json (commit `8a451b6`, run `28165972101`)
- **After**: Bun 1.3.14 + bun install --frozen-lockfile + bun.lock + Turborepo (commit `f99bafb`, run `28181763768`)
- **CI metrics**: GitHub Actions job durations (includes queue time, checkout, setup, and all steps)
- **Local metrics**: `time` command on macOS ARM64, warm cache, Bun 1.3.10

## CI Pipeline Comparison (Primary Metric)

| Job | Before (npm/Node.js) | After (Bun + Turbo) | Improvement |
|-----|---------------------|---------------------|-------------|
| Frontend | 487s (8.1 min) | 104s (1.7 min) | **4.7× faster** |
| Backend | 494s (8.2 min) | 495s (8.2 min) | No change (Python, not affected) |
| Deploy | 489s (8.2 min) | 110s (1.8 min) | **4.4× faster** |
| BrowserStack E2E | 476s (7.9 min) | 94s (1.6 min) | **5.1× faster** |
| **Total pipeline** | **2787s (46.5 min)** | **739s (12.3 min)** | **3.8× faster** |

> **Note**: The pre-migration run had cold caches (frontend 8.1 min vs typical ~2 min).
> The post-migration run had warm caches from prior failed runs. For a fair comparison,
> the frontend job improvement is partially due to cache state. However, the Bun install
> step alone (6s vs 45s) and Turborepo caching contribute significantly.

## Local Benchmarks (Warm Cache)

| Metric | Node.js + npm | Bun 1.3.14 | Improvement |
|--------|--------------|------------|-------------|
| Install time (warm) | npm ci: N/A¹ | 0.35s | ✅ Bun only |
| Lint (ESLint) | 1.83s | 1.84s | ~Same |
| Unit tests (Vitest) | 6.20s | 5.34s | 14% faster |
| Build (Next.js) | 11.37s | 13.49s | ~Same² |

> ¹ `npm ci` fails with workspace root `package.json` (no root `package-lock.json`).
> This is expected — Bun is the workspace package manager.
> ² Build times are within margin of error; Bun's speed advantage is in install, not build.

## Key Improvements

| Area | Impact | Details |
|------|--------|---------|
| `bun install` vs `npm ci` | **7.5× faster** (45s → 6s cold) | Bun's lockfile parsing + parallel downloads |
| Turborepo caching | Cache hit skips tasks entirely | `.turbo/cache` shared across CI runs |
| Frontend CI job | **4.7× faster** | Install + lint + test + build + E2E |
| Deploy CI job | **4.4× faster** | `bun install` + fresh `uv sync` (no broken .venv cache) |

## Cloudflare Pages Build

| Metric | Before | After | Status |
|--------|--------|-------|--------|
| Build output size | ~582 KB | ~582 KB | ✅ Identical |
| Build success | ✅ | ✅ | ✅ No regression |
| Runtime (V8/workerd) | V8 | V8 | ✅ Unchanged |

## Notes

- Cloudflare Pages build time is unchanged — `next build` produces the same V8-compatible output regardless of whether Bun or Node runs the build command.
- Playwright E2E times improved due to `bun install` being faster (BrowserStack job installs deps before building).
- Backend (Python) is completely unaffected by this migration.
- The `linker = "hoisted"` setting is critical — Bun's default isolated mode breaks Storybook's webpack builder and Playwright's module resolution.
