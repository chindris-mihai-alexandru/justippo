# Bun + Turborepo Migration — Rollback Plan

> Created: 2026-06-25 | Sprint 3 | Owner: Mihai Chindriș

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

### Step 1: Revert CI Workflow

In `.github/workflows/ci.yml`:

1. **Frontend job**: Remove the `oven-sh/setup-bun@v2` step and restore `cache: npm` on `actions/setup-node@v6`
2. **Frontend job**: Change `bun install --frozen-lockfile` → `npm ci --no-audit --no-fund`
3. **Frontend job**: Change all `bun run` / `bunx` commands back to `npm run` / `npx`
4. **BrowserStack job**: Same changes as frontend job
5. **Deploy job**: No changes needed (already uses Node.js/npm)

### Step 2: Revert Makefile

```bash
# In Makefile, change:
#   cd frontend && bun run test     →  cd frontend && npm run test
#   cd frontend && bunx --bun playwright test  →  cd frontend && npx playwright test
#   cd frontend && bun run lint     →  cd frontend && npm run lint
#   cd frontend && bun run format   →  cd frontend && npm run format
```

### Step 3: Revert Package Config

1. Delete `frontend/bunfig.toml`
2. Delete `frontend/.bun-version`
3. Delete `turbo.json`
4. Delete root `package.json`
5. Remove `"packageManager": "bun@1.3.14"` from `frontend/package.json`
6. Remove `.turbo/` from `.gitignore`
7. Restore `/package.json` to `.gitignore` (line was removed during migration)

### Step 4: Restore Lockfile-Based CI

```bash
# Verify package-lock.json is still present (kept for rollback during transition)
ls -la frontend/package-lock.json worker/package-lock.json

# Run npm install to verify lockfile is valid
cd frontend && npm ci && cd ..
```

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

- **CI workflow revert**: 5 minutes (string replacements)
- **Makefile revert**: 2 minutes
- **Config file deletion**: 2 minutes
- **Verification**: 10 minutes (npm ci + build + test)
- **Total**: ~20 minutes to fully revert

## Post-Rollback Actions

1. Document the failure reason in this file (append to "Known Issues" below)
2. Create a GitHub issue describing the Bun incompatibility
3. Re-evaluate Bun version after next stable release
4. Keep `bun-migration-benchmark.md` for future reference

## Known Issues

(Empty — no rollback has been triggered yet.)
