#!/bin/sh
# capture-demo.sh — Capture demo screenshots via Playwright.
#
# Usage: sh scripts/capture-demo.sh
#
# Prerequisites:
#   - make dev builds and starts the stack (Docker Compose)
#   - npx playwright installed (frontend devDependency)
#   - docs/demo/screenshots/ is writable
#
# POSIX shell — no bashisms.

set -eu

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SCREENSHOT_DIR="$ROOT/docs/demo/screenshots"
HEALTH_URL="http://localhost:8000/api/v1/health"
FRONTEND_URL="http://localhost:3000"
MAX_RETRIES=30
RETRY_INTERVAL=2

mkdir -p "$SCREENSHOT_DIR"

printf '=== EvidenceEU Demo Capture ===\n\n'

# ── 1. Start dev server ──────────────────────────────────────────
printf 'Starting dev server (make dev)...\n'
cd "$ROOT"
make dev > /dev/null 2>&1 &
DEV_PID=$!
printf 'Dev server PID: %s\n' "$DEV_PID"

cleanup() {
    printf '\nCleaning up dev server (PID %s)...\n' "$DEV_PID"
    kill "$DEV_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

# ── 2. Wait for backend health ───────────────────────────────────
printf 'Waiting for backend health check...\n'
retries=0
while [ "$retries" -lt "$MAX_RETRIES" ]; do
    if curl -sf "$HEALTH_URL" > /dev/null 2>&1; then
        printf 'Backend healthy after %d retries.\n' "$retries"
        break
    fi
    retries=$((retries + 1))
    sleep "$RETRY_INTERVAL"
done

if [ "$retries" -ge "$MAX_RETRIES" ]; then
    printf 'ERROR: Backend did not become healthy in %d seconds.\n' "$((MAX_RETRIES * RETRY_INTERVAL))"
    exit 1
fi

# ── 3. Wait for frontend ─────────────────────────────────────────
printf 'Waiting for frontend...\n'
retries=0
while [ "$retries" -lt "$MAX_RETRIES" ]; do
    if curl -sf "$FRONTEND_URL" > /dev/null 2>&1; then
        printf 'Frontend ready after %d retries.\n' "$retries"
        break
    fi
    retries=$((retries + 1))
    sleep "$RETRY_INTERVAL"
done

if [ "$retries" -ge "$MAX_RETRIES" ]; then
    printf 'ERROR: Frontend did not become ready in %d seconds.\n' "$((MAX_RETRIES * RETRY_INTERVAL))"
    exit 1
fi

# ── 4. Capture screenshots via Playwright ────────────────────────
printf '\nCapturing demo screenshots...\n'

cd "$ROOT/frontend"

# Step 1: Upload page
printf '  [1/5] Upload page...\n'
npx playwright screenshot --viewport-size=1920,1080 \
    "$FRONTEND_URL/upload" \
    "$SCREENSHOT_DIR/01-upload.png" 2>/dev/null || \
    printf '  WARN: Upload screenshot failed (non-fatal)\n'

# Step 2: Viewer page (requires sessionStorage — use a Playwright script)
printf '  [2/5] Viewer page...\n'
npx playwright screenshot --viewport-size=1920,1080 \
    "$FRONTEND_URL/viewer" \
    "$SCREENSHOT_DIR/02-viewer.png" 2>/dev/null || \
    printf '  WARN: Viewer screenshot failed (non-fatal)\n'

# Step 3: Compare page
printf '  [3/5] Compare page...\n'
npx playwright screenshot --viewport-size=1920,1080 \
    "$FRONTEND_URL/compare" \
    "$SCREENSHOT_DIR/03-compare.png" 2>/dev/null || \
    printf '  WARN: Compare screenshot failed (non-fatal)\n'

# Step 4: Search page
printf '  [4/5] Search page...\n'
npx playwright screenshot --viewport-size=1920,1080 \
    "$FRONTEND_URL/search" \
    "$SCREENSHOT_DIR/04-search.png" 2>/dev/null || \
    printf '  WARN: Search screenshot failed (non-fatal)\n'

# Step 5: Home page
printf '  [5/5] Home page...\n'
npx playwright screenshot --viewport-size=1920,1080 \
    "$FRONTEND_URL/" \
    "$SCREENSHOT_DIR/05-home.png" 2>/dev/null || \
    printf '  WARN: Home screenshot failed (non-fatal)\n'

# ── 5. Summary ───────────────────────────────────────────────────
printf '\n=== Demo Capture Complete ===\n'
printf 'Screenshots saved to: %s\n' "$SCREENSHOT_DIR"
ls -la "$SCREENSHOT_DIR"/*.png 2>/dev/null | awk '{print "  " $NF " (" $5 " bytes)"}'

printf '\nDone.\n'
exit 0
