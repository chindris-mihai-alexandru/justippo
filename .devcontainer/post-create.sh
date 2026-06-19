#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

if ! command -v uv >/dev/null 2>&1; then
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi

if [ ! -f backend/.env ]; then
  cp .env.example backend/.env
fi

if [ ! -f frontend/.env.local ]; then
  cat > frontend/.env.local <<'ENV'
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_SUPPORTED_LANGUAGES=en,de,fr
ENV
fi

(
  cd backend
  uv sync --extra dev
)

(
  cd frontend
  npm ci --no-audit --no-fund
)

cat <<'MSG'

EvidenceEU Codespace ready.

Useful commands:
  make dev
  cd backend && uv run ruff check app/ tests/
  cd backend && uv run ruff format --check app/ tests/
  cd backend && uv run pytest tests/ -q --tb=short
  cd frontend && npm run lint && npm run test

Note: GitHub Codespaces helps continue development while Actions minutes are exhausted,
but it does not make GitHub-hosted Actions CI run. Use local/Codespaces validation until
the Actions quota resets or billing is enabled.
MSG
