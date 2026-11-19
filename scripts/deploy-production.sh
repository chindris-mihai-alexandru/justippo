#!/bin/sh
# deploy-production.sh — Full production deployment for EvidenceEU v1.0.0.
#
# Usage: sh scripts/deploy-production.sh
#
# Steps:
#   1. Pre-deploy checks (lint, tests, health)
#   2. Apply D1 migrations (--remote)
#   3. Deploy Python API Worker (pywrangler)
#   4. Deploy Proxy Worker (wrangler --env production)
#   5. Build frontend (bun run build)
#   6. Deploy frontend Pages
#   7. Smoke test
#   8. Tag release v1.0.0
#
# POSIX shell — set -e -u.

set -eu

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
D1_DB_NAME="evidence-eu-db"
API_URL="https://evidence-eu-api.mc146.workers.dev"
PROXY_URL="https://evidence-eu-worker.mc146.workers.dev"
FRONTEND_URL="https://evidence-eu-frontend.pages.dev"

printf '=== EvidenceEU Production Deploy v1.0.0 ===\n\n'

# ── 1. Pre-deploy checks ─────────────────────────────────────────
printf 'Step 1: Pre-deploy checks...\n'
sh "$ROOT/scripts/pre-deploy-check.sh" || {
    printf '❌ Pre-deploy checks failed. Aborting.\n'
    exit 1
}
printf '✅ Pre-deploy checks passed.\n\n'

# ── 2. D1 migrations ─────────────────────────────────────────────
printf 'Step 2: Apply D1 migrations (--remote)...\n'
cd "$ROOT/backend"
npx wrangler d1 migrations apply "$D1_DB_NAME" --remote || {
    printf '❌ D1 migrations failed. Aborting.\n'
    exit 1
}
printf '✅ D1 migrations applied.\n\n'

# ── 3. Deploy Python API Worker ──────────────────────────────────
printf 'Step 3: Deploy Python API Worker...\n'
cd "$ROOT/backend"
uv run --group workers pywrangler deploy || {
    printf '❌ API Worker deploy failed. Aborting.\n'
    exit 1
}
printf '✅ API Worker deployed: %s\n\n' "$API_URL"

# ── 4. Deploy Proxy Worker ───────────────────────────────────────
printf 'Step 4: Deploy Proxy Worker...\n'
cd "$ROOT/worker"
npx wrangler deploy --env production || {
    printf '❌ Proxy Worker deploy failed. Aborting.\n'
    exit 1
}
printf '✅ Proxy Worker deployed: %s\n\n' "$PROXY_URL"

# ── 5. Build frontend ────────────────────────────────────────────
printf 'Step 5: Build frontend...\n'
cd "$ROOT/frontend"
bun run build || {
    printf '❌ Frontend build failed. Aborting.\n'
    exit 1
}
printf '✅ Frontend built.\n\n'

# ── 6. Deploy frontend Pages ─────────────────────────────────────
printf 'Step 6: Deploy frontend Pages...\n'
cd "$ROOT/frontend"
npx wrangler pages deploy out \
    --project-name evidence-eu-frontend \
    --branch main || {
    printf '❌ Frontend Pages deploy failed. Aborting.\n'
    exit 1
}
printf '✅ Frontend deployed: %s\n\n' "$FRONTEND_URL"

# ── 7. Smoke test ────────────────────────────────────────────────
printf 'Step 7: Smoke test...\n'
sh "$ROOT/scripts/smoke-test.sh" "$API_URL" "$FRONTEND_URL" || {
    printf '⚠️  Smoke test had failures — check output above.\n'
}
printf '\n'

# ── 8. Tag release ───────────────────────────────────────────────
printf 'Step 8: Tag release v1.0.0...\n'
cd "$ROOT"
if git rev-parse v1.0.0 > /dev/null 2>&1; then
    printf 'ℹ️  Tag v1.0.0 already exists — skipping.\n'
else
    git tag -a v1.0.0 -m "v1.0.0 — EvidenceEU Sprint 3 final capstone release"
    git push origin v1.0.0
    printf '✅ Tagged v1.0.0 and pushed.\n'
fi

# ── Summary ──────────────────────────────────────────────────────
printf '\n=== Deployment Complete ===\n'
printf 'API Worker:  %s\n' "$API_URL"
printf 'Proxy Worker: %s\n' "$PROXY_URL"
printf 'Frontend:    %s\n' "$FRONTEND_URL"
printf 'Health:      %s/api/v1/health/\n' "$API_URL"
printf '\n✅ v1.0.0 deployed successfully.\n'
exit 0
