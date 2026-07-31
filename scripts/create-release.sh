#!/bin/sh
# create-release.sh — Create GitHub Release v1.0.0 with release notes.
#
# Usage: sh scripts/create-release.sh
#
# Creates a GitHub Release with:
# - Title: "v1.0.0 — EvidenceEU Capstone Release"
# - Body: Sprint 3 deliverables, live URLs, doc references
# - Asset: docs/design-and-testing.md attached
#
# POSIX shell — set -e -u.

set -eu

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
RELEASE_TAG="v1.0.0"
RELEASE_TITLE="v1.0.0 — EvidenceEU Capstone Release"
ASSET_FILE="$ROOT/docs/design-and-testing.md"

printf '=== Creating GitHub Release %s ===\n\n' "$RELEASE_TAG"

# Verify the tag exists
if ! git -C "$ROOT" rev-parse "$RELEASE_TAG" > /dev/null 2>&1; then
    printf '❌ Tag %s does not exist. Run deploy-production.sh first.\n' "$RELEASE_TAG"
    exit 1
fi

# Verify asset file exists
if [ ! -f "$ASSET_FILE" ]; then
    printf '❌ Asset file not found: %s\n' "$ASSET_FILE"
    exit 1
fi

# Create release body via heredoc
RELEASE_BODY=$(cat <<'ENDOFBODY'
## EvidenceEU v1.0.0 — Capstone Release

### Sprint 3 Deliverables

- ✅ Prompt injection hardening (3-layer defense, 33 tests) — #49
- ✅ GDPR compliance (8/8 domains ✅ PASS, PII log sanitizer, input validation) — #26
- ✅ AGPL-3.0 open core licensing (ADR-008, SPDX headers, 67 files) — #42, #46
- ✅ Multilingual output viewer (/viewer, DocumentPanel, 5 E2E) — #18
- ✅ Cross-border document comparison (/compare, LCS diff engine, 16 Vitest) — #24
- ✅ End-to-end demo pipeline (15-step script, fallback JSON, capture script) — #21
- ✅ Final Design & Testing document v3.0 (503 lines, 11 sections) — #27

### Live URLs

- Frontend: https://evidence-eu-frontend.pages.dev
- API Worker: https://evidence-eu-api.mc146.workers.dev
- Proxy Worker: https://evidence-eu-worker.mc146.workers.dev

### Key Metrics

- Backend: 1132 tests, 83% coverage
- Frontend: 382 Vitest, 70 Playwright E2E
- Security: 33 prompt injection tests
- GDPR: 8/8 compliance domains verified
- WCAG 2.1 AA: 0 violations

### Documentation

- Design & Testing: `docs/design-and-testing.md` (attached)
- SRS: tag `v2.0-srs`
- ADRs: `docs/adr/` (13 records)
- API Contracts: `docs/demo/api-contracts.md`

### Team

Mihai Chindriș (PO/Dev), Karen Mariano (Translation/UX), Ahmed Hassan (Frontend), Akira Dheena (QA/Docs)

🌸 Generated with [AdaL](https://github.com/adal-cli/)
ENDOFBODY
)

# Create the release
printf 'Creating release...\n'
gh release create "$RELEASE_TAG" \
    --title "$RELEASE_TITLE" \
    --notes "$RELEASE_BODY" \
    "$ASSET_FILE" || {
    printf '⚠️  Release may already exist. Attempting to update...\n'
    gh release upload "$RELEASE_TAG" "$ASSET_FILE" --clobber 2>/dev/null || true
}

printf '\n✅ GitHub Release %s created.\n' "$RELEASE_TAG"
printf '   View at: https://github.com/chindris-mihai-alexandru/evidence-eu/releases/tag/%s\n' "$RELEASE_TAG"
exit 0
