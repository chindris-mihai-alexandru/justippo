#!/bin/bash
# Post-deploy smoke test — probes live endpoints after deployment.
# Usage: scripts/smoke.sh <api_url> <frontend_url>

set -euo pipefail

API_URL="${1:?Usage: $0 <api_url> <frontend_url>}"
FRONTEND_URL="${2:?Usage: $0 <api_url> <frontend_url>}"
FAILED=0

pass() { echo "  [✓] $1"; }
fail() { echo "  [✗] $1"; FAILED=1; }

echo "=== Smoke Test ==="

# 1. Backend health
HEALTH=$(curl -sf --max-time 10 "$API_URL/health" 2>/dev/null || true)
if echo "$HEALTH" | python3 -c "import sys,json; d=json.load(sys.stdin); assert d.get('status')=='ok'" 2>/dev/null; then
  pass "Backend /health returns ok"
else
  fail "Backend /health — got: $(echo "$HEALTH" | head -c 200)"
fi

# 2. Frontend loads
STATUS=$(curl -s -o /dev/null -w "%{http_code}" --max-time 10 "$FRONTEND_URL" 2>/dev/null || echo "000")
if [ "$STATUS" = "200" ] || [ "$STATUS" = "301" ] || [ "$STATUS" = "302" ]; then
  pass "Frontend responds $STATUS"
else
  fail "Frontend status: $STATUS"
fi

echo "=== Done ==="
exit $FAILED
