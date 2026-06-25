# Bun + Turborepo Migration — Rollback Plan

> Created: 2026-06-25 | Sprint 3 | Owner: Mihai Chindriș
> Updated: 2026-06-25 — Reflects actual migration state (wrangler 4.x, hoisted linker, deploy job changes)

If Bun causes Cloudflare build failures, test breakage, or CI instability, follow these steps to revert to Node.js/npm.

## When to Rollback

| Symptom | Severity | Action |
|---------|----------|--------|
| Cloudflare Pages build fails in deploy job | **Critical** | Rollback immediately |
| `bun install --frozen-lockfile` fails in CI | High | Try `bun install` (non-frozen) first; rollback if persistent |
| Vitest tests fail under Bun runtime | Medium | Investigate first; rollback if not resolved in 1 hour |
| Playwright E2E tests fail | Low | Expected — Playwright runs under Node.js, not Bun |
| Segmentation faults in CI under load | High | Rollback (known Bun <1.3 issue; 1.3.14 should be stable) |
| Next.js build produces incorrect output | **Critical** | Rollback immediately |

## Rollback Steps

### Step 1: Revert CI Workflow (`.github/workflows/ci.yml`)

**Frontend job:**
1. Remove the `oven-sh/setup-bun@v2` step
2. Restore `cache: npm` + `cache-dependency-path: frontend/package-lock.json` on `actions/setup-node@v6`
3. Change `bun install --frozen-lockfile` → `npm ci --no-audit --no-fund` (set `working-directory: frontend`)
4. Change all `bun run` → `npm run` and `bunx prettier` → `npx prettier`
5. Remove the Turborepo cache step
6. Restore cache keys from `hashFiles('bun.lock')` → `hashFiles('frontend/package-lock.json')`

**BrowserStack job:**
1. Remove `oven-sh/setup-bun@v2`
2. Restore `cache: npm` + `cache-dependency-path: frontend/package-lock.json`
3. Change `bun install --frozen-lockfile` → `npm ci --no-audit --no-fund`
4. Change `bun run build` → `npm run build`

**Deploy job:**
1. Remove `oven-sh/setup-bun@v2`
2. Restore `cache: npm` + `cache-dependency-path: worker/package-lock.json`
3. Change `bun install --frozen-lockfile` → `npm ci --no-audit --no-fund` (set `working-directory: worker`)
4. Restore PATH: `echo "$PWD/node_modules/.bin" >> $GITHUB_PATH` (was `echo "$PWD/worker/node_modules/.bin"`)
5. Remove `rm -rf backend/.venv-workers backend/python_modules` (only needed with Bun)
6. Restore `.venv` cache step (removed during migration — see Step 4 note below)

### Step 2: Revert Makefile

```bash
# In Makefile, change:
#   cd frontend && bun run test     →  cd frontend && npm run test
#   cd frontend && npx playwright test  (already npx, no change needed)
#   cd frontend && bun run lint     →  cd frontend && npm run lint
#   cd frontend && bun run format   →  cd frontend && npm run format
```

### Step 3: Revert Package Config

1. Delete `frontend/bunfig.toml`
2. Delete `frontend/.bun-version`
3. Delete `bunfig.toml` (root — contains `linker = "hoisted"`)
4. Delete `turbo.json`
5. Delete root `package.json`
6. Delete `bun.lock`
7. Remove `"packageManager": "bun@1.3.14"` from `frontend/package.json`
8. Restore `/package.json` and `/package-lock.json` to `.gitignore`
9. Remove `/.turbo/` from `.gitignore`
10. Downgrade `wrangler` in `worker/package.json` from `^4.0.0` back to `^3.57.0` (optional — wrangler 4.x works with npm too, but 3.x was the pre-migration version)

### Step 4: Restore Lockfile-Based CI

```bash
# Verify package-lock.json is still present (kept for rollback during transition)
ls -la frontend/package-lock.json worker/package-lock.json

# Run npm install to verify lockfile is valid
cd frontend && npm ci && cd ..
cd worker && npm ci && cd ..
```

> **Note on `.venv` cache**: The migration removed the deploy job's `.venv` cache
> (absolute paths break across runners — uv#11454). If rolling back, you can
> restore the cache but it may cause the same FastAPI ModuleNotFoundError on
> different runners. Safer to keep `uv sync` fresh (no cache) even after rollback.

### Step 5: Verify Cloudflare Pages Build

```bash
cd frontend && npm run build
# Verify frontend/out/ directory is generated correctly
# Deploy to Cloudflare Pages preview to confirm
```

### Step 6: Commit Rollback

```bash
git add -A
git commit -m "rollback: revert Bun + Turborepo migration (reason: <describe issue>)"
git push origin main
```

## Rollback Time Estimate

- **CI workflow revert**: 10 minutes (multiple jobs to update)
- **Makefile revert**: 2 minutes
- **Config file deletion**: 3 minutes
- **Verification**: 10 minutes (npm ci + build + test)
- **Total**: ~25 minutes to fully revert

## Post-Rollback Actions

1. Document the failure reason in this file (append to "Known Issues" below)
2. Create a GitHub issue describing the Bun incompatibility
3. Re-evaluate Bun version after next stable release
4. Keep `bun-migration-benchmark.md` for future reference

## Known Issues

(Empty — no rollback has been triggered yet.)
