#!/usr/bin/env bash
set -euo pipefail

SYNAPSE_CONTAINER="synapse-evidenceeu"
DATA_DIR="/Volumes/990Pro2TB/ExcerciseFiles/MSSE @ Quantic School of Business and Technology/Capstone/evidence-eu/deploy/local/synapse/data"
SERVER_NAME="evidenceeu.eu.mihai.codes"
DEMO_USER="demo_bot"
DEMO_PASS="evidence-eu-demo-2026"

if [ ! -f "$DATA_DIR/$SERVER_NAME.signing.key" ]; then
  echo "Generating signing key..."
  openssl rand -hex 32 > /tmp/synapse-signing-key
  echo "ed25519:$(cat /tmp/synapse-signing-key)" > "$DATA_DIR/$SERVER_NAME.signing.key"
  rm /tmp/synapse-signing-key
fi

if ! docker ps --format '{{.Names}}' | grep -q "^$SYNAPSE_CONTAINER$"; then
  echo "Starting Synapse..."
  docker compose -f deploy/local/docker-compose.yml up -d synapse
fi

echo "Waiting for Synapse to be ready..."
for i in $(seq 1 30); do
  if curl -sf http://localhost:8008/_matrix/client/versions > /dev/null 2>&1; then
    echo "Synapse is ready!"
    break
  fi
  if [ "$i" -eq 30 ]; then
    echo "Timed out waiting for Synapse"
    exit 1
  fi
  sleep 2
done

if ! docker exec "$SYNAPSE_CONTAINER" sh -c "sqlite3 /data/homeserver.db \"SELECT name FROM users WHERE name='@$DEMO_USER:$SERVER_NAME';\"" 2>/dev/null | grep -q "$DEMO_USER"; then
  echo "Registering demo user..."
  docker exec "$SYNAPSE_CONTAINER" register_new_matrix_user \
    -c /data/homeserver.yaml \
    -u "$DEMO_USER" -p "$DEMO_PASS" --admin \
    http://localhost:8008
fi

echo "Logging in to get access token..."
TOKEN=$(curl -s -X POST http://localhost:8008/_matrix/client/v3/login \
  -H "Content-Type: application/json" \
  -d "{\"type\":\"m.login.password\",\"user\":\"$DEMO_USER\",\"password\":\"$DEMO_PASS\"}" | \
  python3 -c "import sys,json; print(json.load(sys.stdin).get('access_token',''))")

if [ -n "$TOKEN" ]; then
  echo ""
  echo "=== Demo user ready ==="
  echo "MATRIX_ACCESS_TOKEN=$TOKEN"
  echo "MATRIX_HOMESERVER_URL=https://synapse.evidenceeu.eu.mihai.codes"
  echo "========================="
else
  echo "Failed to get access token"
  exit 1
fi
