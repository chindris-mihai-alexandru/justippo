#!/bin/bash
set -euo pipefail

# cf-setup.sh: Automated Cloudflare deployment script for EvidenceEU
# Ensures essential environment variables are set and deploys the Worker and Pages frontend.

echo "🌸 Starting EvidenceEU Cloudflare deployment process..."

# 1. Validation checks
if [ -z "${CLOUDFLARE_ACCOUNT_ID:-}" ]; then
  echo "❌ Error: CLOUDFLARE_ACCOUNT_ID is not set." >&2
  exit 1
fi

if [ -z "${CLOUDFLARE_API_TOKEN:-}" ]; then
  echo "❌ Error: CLOUDFLARE_API_TOKEN is not set." >&2
  exit 1
fi

# Export to match Wrangler's expected environment variables
export CF_ACCOUNT_ID="$CLOUDFLARE_ACCOUNT_ID"
export CF_API_TOKEN="$CLOUDFLARE_API_TOKEN"

# Determine script base directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# 2. Deploy Cloudflare Worker (Backend API) using pywrangler
echo "⚡ Deploying backend Cloudflare Worker (evidence-eu-api) using pywrangler..."
cd "$PROJECT_ROOT/backend"
export PATH="$HOME/.local/bin:$PATH"

if ! command -v pywrangler &> /dev/null; then
  echo "📦 Installing pywrangler..."
  uv tool install workers-py --force --quiet
fi

# Execute pywrangler deploy
pywrangler deploy

# 3. Deploy Cloudflare Pages (Frontend App)
echo "🌐 Deploying frontend Next.js app to Cloudflare Pages..."
cd "$PROJECT_ROOT/frontend"

# Check if Next.js project has been built
if [ ! -d ".vercel/output/static" ]; then
  echo "⚠️ Warning: .vercel/output/static not found. Building the project first..."
  bun install --silent
  bunx @cloudflare/next-on-pages
fi

# Deploy Pages
bunx wrangler pages deploy .vercel/output/static --project-name=evidence-eu-frontend

echo "🌸 Cloudflare deployment completed successfully!"
