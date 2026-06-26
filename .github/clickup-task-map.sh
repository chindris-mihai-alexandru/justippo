#!/usr/bin/env bash
# ClickUp ↔ GitHub Issue Task Map (single source of truth)
# Both sync-user-stories-to-clickup.yml and sync-clickup-reverse.yml source this file.
# To add a new task: add one entry to both ISSUE_NUMS and TASK_IDS.
#
# NOTE: uses indexed arrays (not associative) for macOS bash 3.2 compatibility.

ISSUE_NUMS=(
  1  2  3  4  5  6  7  8  9 10
  11 12 13 14 15 16 17 18 19 20
  21 22 23 24 25 26 27 28 29 30
  31 32 33 34 35 36 37 38 39 40
  41 42 48 56
)
TASK_IDS=(
  "869dexdyn" "869dexdyp" "869dexdyw" "869dexdz3" "869dexb0k"
  "869dexb0p" "869dexb0v" "869dexb0z" "869dexb11" "869dexb13"
  "869dexb14" "869dexb16" "869dexb1e" "869dexb1g" "869dexb1n"
  "869dexb1r" "869dexb21" "869dexb26" "869dexb27" "869dexb2c"
  "869dexb2f" "869dexb2n" "869dexb2t" "869dexb2x" "869dexb32"
  "869dexb38" "869dexb3a" "869dexb3j" "869dexb3w" "869dexb40"
  "869dexb43" "869dexv68" "869dey6c9" "869df865u" "869df8661"
  "869df866c" "869df866n" "869df866w" "869df8677" "869dfdqah"
  "869dgc2np" "869dja24c" "869dqq9fe" "869dvvwd6"
)
TASK_COMMENTS=(
  "Decide on domain name"
  "Cloudflare Students tier"
  "Onboard Akira"
  "Faculty check-in"
  "S1: Cloudflare Pages + Workers"
  "S1: AI Gateway"
  "S1: Hindsight Docker"
  "S1: FastAPI endpoints"
  "S1: EU corpus index"
  "S1: Next.js scaffold"
  "S1: UI wireframes"
  "S1: Design & Testing doc"
  "S1: Review recording"
  "S2: BabelDOC"
  "S2: Mistral OCR"
  "S2: SSE endpoint"
  "S2: Upload UI"
  "S2: Multilingual viewer"
  "S2: Frontend ↔ Backend"
  "S2: QA translation tests"
  "S2: E2E demo EN→DE"
  "S2: Sprint 2 recording"
  "S3: Matrix protocol"
  "S3: Cross-border view"
  "S3: DE+FR document index"
  "S3: GDPR review"
  "S3: Final design doc"
  "S3: Production deploy"
  "S3: Capstone demo video"
  "S3: Code freeze & submission"
  "S3: Sprint 3 recording"
  "S2: Domain glossary management"
  "S3: Favicon — Cloudflare Pages frontend"
  "S1: pytest test suite — FastAPI backend (Akira)"
  "S1: Vitest test suite — Next.js frontend (Akira)"
  "S2: Playwright E2E tests (Akira)"
  "S2: OCR quality benchmark (Akira)"
  "S3: Performance test /query (Akira)"
  "S3: Accessibility audit a11y (Akira)"
  "S1: Review & finalize requirements.md (all team)"
  "S1: Replace PyMuPDF (AGPL) with license-safe PDF extraction"
  "Backlog: AGPL Open Core vs Proprietary licensing decision"
  "S3: Multilingual RAG evaluation suite with lm-eval-harness"
  "S3: Bun + Turborepo migration (CI/CD optimization)"
)

# Lookup functions (bash 3 compatible)
function lookup_task_id() {
  local issue_num=$1
  for i in "${!ISSUE_NUMS[@]}"; do
    if [ "${ISSUE_NUMS[$i]}" = "$issue_num" ]; then
      echo "${TASK_IDS[$i]}"
      return 0
    fi
  done
  return 1
}

function lookup_task_comment() {
  local issue_num=$1
  for i in "${!ISSUE_NUMS[@]}"; do
    if [ "${ISSUE_NUMS[$i]}" = "$issue_num" ]; then
      echo "${TASK_COMMENTS[$i]}"
      return 0
    fi
  done
  return 1
}
