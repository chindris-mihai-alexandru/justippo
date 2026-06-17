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

# 1. Backend v1 health (through proxy — proxy only forwards /api/v1/*)
HEALTH=$(curl -sf --max-time 10 "$API_URL/api/v1/health/" 2>/dev/null || true)
if echo "$HEALTH" | python3 -c "import sys,json; d=json.load(sys.stdin); assert d.get('status')=='ok'" 2>/dev/null; then
  pass "Backend /api/v1/health/ returns ok"
else
  fail "Backend /api/v1/health/ — got: $(echo "$HEALTH" | head -c 200)"
fi

# 2. Frontend loads
STATUS=$(curl -s -o /dev/null -w "%{http_code}" --max-time 10 "$FRONTEND_URL" 2>/dev/null || echo "000")
if [ "$STATUS" = "200" ] || [ "$STATUS" = "301" ] || [ "$STATUS" = "302" ]; then
  pass "Frontend responds $STATUS"
else
  fail "Frontend status: $STATUS"
fi

# Backend 404 returns 404 (add GDPR consent — non-exempt path)
STATUS=$(curl -s -o /dev/null -w "%{http_code}" --max-time 10 \
  -H "X-GDPR-Consent: smoke-test" "$API_URL/api/v1/nonexistent" 2>/dev/null || echo "000")
if [ "$STATUS" = "404" ]; then
  pass "API 404 returns $STATUS"
else
  fail "API 404 expected 404, got $STATUS"
fi

# 4. Readiness probe returns expected shape
READY=$(curl -sf --max-time 10 "$API_URL/api/v1/health/ready" 2>/dev/null || true)
if echo "$READY" | python3 -c "import sys,json; d=json.load(sys.stdin); assert 'dependencies' in d" 2>/dev/null; then
  pass "Readiness probe returns dependencies"
else
  fail "Readiness probe — got: $(echo "$READY" | head -c 200)"
fi

# 5. Frontend sets default Cloudflare security headers
XCTO=$(curl -sI --max-time 10 "$FRONTEND_URL" 2>/dev/null | grep -i 'x-content-type-options: nosniff' || true)
if [ -n "$XCTO" ]; then
  pass "Frontend sets X-Content-Type-Options"
else
  fail "Frontend missing X-Content-Type-Options"
fi

echo "=== Done ==="
exit $FAILED
