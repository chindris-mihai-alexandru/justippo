#!/bin/bash
# Post-deploy smoke test — 5 checks run in parallel.
# Serial time was ~25s (5 × 10s curl max-time). Parallel = ~12s (slowest single check).
# Usage: scripts/smoke.sh <api_url> <frontend_url>

set -uo pipefail  # -e intentionally omitted — individual check failures are handled below

API_URL="${1:?Usage: $0 <api_url> <frontend_url>}"
FRONTEND_URL="${2:?Usage: $0 <api_url> <frontend_url>}"

echo "=== Smoke Test (5 checks in parallel) ==="

# Warm-up: hit a lightweight endpoint first so the proxy Worker cold-starts
# before the parallel probes. This avoids HTTP 000 connection resets caused
# by simultaneous TLS/HTTP handshakes to a freshly deployed Worker.
warmed=false
for _ in 1 2 3; do
  if curl -sf --max-time 15 -H "X-GDPR-Consent: smoke-test" "$API_URL/api/v1/health/" >/dev/null 2>&1; then
    warmed=true
    break
  fi
  sleep 3
done
if [ "$warmed" != "true" ]; then
  echo "  [✗] Proxy warm-up failed — cannot reach $API_URL/api/v1/health/"
  exit 1
fi

# ── Checks (each runs as a background subshell; exit 1 = failure) ────────────

_check_backend_health() {
  # Retry up to 3 times with 3s delay — cold-start race condition after fresh deploy
  # can cause the first parallel request to return empty even when the endpoint is healthy.
  local attempts=0
  local max_attempts=3
  local HEALTH=""
  while [ $attempts -lt $max_attempts ]; do
    HEALTH=$(curl -sf --max-time 12 "$API_URL/api/v1/health/" 2>/dev/null || true)
    if echo "$HEALTH" | python3 -c "import sys,json; d=json.load(sys.stdin); assert d.get('status')=='ok'" 2>/dev/null; then
      echo "  [✓] Backend /api/v1/health/ returns ok"
      return 0
    fi
    attempts=$((attempts + 1))
    if [ $attempts -lt $max_attempts ]; then
      sleep 3
    fi
  done
  echo "  [✗] Backend /api/v1/health/ — got: $(echo "$HEALTH" | head -c 200) (after $max_attempts attempts)"
  exit 1
}

_check_frontend() {
  STATUS=$(curl -s -o /dev/null -w "%{http_code}" --max-time 10 "$FRONTEND_URL" 2>/dev/null || echo "000")
  if [[ "$STATUS" =~ ^(200|301|302)$ ]]; then
    echo "  [✓] Frontend responds $STATUS"
  else
    echo "  [✗] Frontend status: $STATUS (expected 200/301/302)"
    exit 1
  fi
}

_check_api_404() {
  # Retry on 000/connection errors — freshly deployed Workers can reset the first
  # TLS/HTTP request before routing is fully warmed up.
  local attempts=0
  local max_attempts=3
  local STATUS=""
  while [ $attempts -lt $max_attempts ]; do
    STATUS=$(curl -s -o /dev/null -w "%{http_code}" --max-time 10 \
      -H "X-GDPR-Consent: smoke-test" "$API_URL/api/v1/nonexistent" 2>/dev/null || echo "000")
    if [ "$STATUS" = "404" ]; then
      echo "  [✓] API 404 returns 404"
      return 0
    fi
    attempts=$((attempts + 1))
    if [ "$STATUS" = "000" ] && [ $attempts -lt $max_attempts ]; then
      sleep 3
    else
      break
    fi
  done
  echo "  [✗] API 404 expected 404, got $STATUS"
  exit 1
}

_check_readiness() {
  # Retry up to 3 times with 3s delay — same cold-start race condition pattern
  # as _check_backend_health. A freshly deployed Worker needs time for D1
  # and service bindings to initialize.
  local attempts=0
  local max_attempts=3
  local READY=""
  while [ $attempts -lt $max_attempts ]; do
    READY=$(curl -sf --max-time 12 "$API_URL/api/v1/health/ready" 2>/dev/null || true)
    if echo "$READY" | python3 -c "import sys,json; d=json.load(sys.stdin); assert 'dependencies' in d" 2>/dev/null; then
      echo "  [✓] Readiness probe returns dependencies"
      return 0
    fi
    attempts=$((attempts + 1))
    if [ $attempts -lt $max_attempts ]; then
      sleep 3
    fi
  done
  echo "  [✗] Readiness probe — got: $(echo "$READY" | head -c 200) (after $max_attempts attempts)"
  exit 1
}

_check_security_headers() {
  XCTO=$(curl -sI --max-time 10 "$FRONTEND_URL" 2>/dev/null | grep -i 'x-content-type-options: nosniff' || true)
  if [ -n "$XCTO" ]; then
    echo "  [✓] Frontend sets X-Content-Type-Options: nosniff"
  else
    echo "  [✗] Frontend missing X-Content-Type-Options: nosniff"
    exit 1
  fi
}

# ── Run all checks concurrently ───────────────────────────────────────────────
_check_backend_health  & P1=$!
_check_frontend        & P2=$!
_check_api_404         & P3=$!
_check_readiness       & P4=$!
_check_security_headers & P5=$!

# Collect results — wait for each PID so we get correct exit codes
FAIL=0
wait $P1 || FAIL=1
wait $P2 || FAIL=1
wait $P3 || FAIL=1
wait $P4 || FAIL=1
wait $P5 || FAIL=1

echo ""
if [ $FAIL -ne 0 ]; then
  echo "=== Some smoke checks failed — see [✗] lines above ==="
  exit 1
fi
echo "=== All checks passed ==="
