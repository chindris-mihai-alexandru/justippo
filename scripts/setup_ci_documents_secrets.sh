#!/usr/bin/env bash
# Resolve CI documents-layer secrets (FASTAPI_ORIGIN, NUDOCS_URL, NUDOCS_API_KEY).
# NUDOCS_API_KEY is the live key the user supplied; it is stored in the repo
# GitHub secrets so CI can reach the Nudocs cloud API. It is never printed.
set -euo pipefail
cd /Volumes/990Pro2TB/MyProjects/justippo || exit 1

NUDOCS_API_KEY="$(cat /tmp/nudocs_api_key.txt)"

gh secret set NUDOCS_API_KEY -f /tmp/nudocs_api_key.txt
gh secret set FASTAPI_ORIGIN -f <(printf '%s' 'https://evidence-eu-api.mc146.workers.dev')
gh secret set NUDOCS_URL -f <(printf '%s' 'https://nudocs.ai')

echo "secrets set:"
gh secret list --json name,selectedRepos --jq '.[] | .name'
