#!/usr/bin/env bash
# ClickUp ↔ GitHub Issue Task Map (single source of truth)
# Both sync-clickup.yml and sync-clickup-reverse.yml source this file.
# To add a new task: add one entry here — both workflows pick it up automatically.

declare -A TASK_MAP
TASK_MAP[1]="869dexdyn"   # Decide on domain name
TASK_MAP[2]="869dexdyp"   # Cloudflare Students tier
TASK_MAP[3]="869dexdyw"   # Onboard Akira
TASK_MAP[4]="869dexdz3"   # Faculty check-in
TASK_MAP[5]="869dexb0k"   # S1: Cloudflare Pages + Workers
TASK_MAP[6]="869dexb0p"   # S1: AI Gateway
TASK_MAP[7]="869dexb0v"   # S1: Hindsight Docker
TASK_MAP[8]="869dexb0z"   # S1: FastAPI endpoints
TASK_MAP[9]="869dexb11"   # S1: EU corpus index
TASK_MAP[10]="869dexb13"  # S1: Next.js scaffold
TASK_MAP[11]="869dexb14"  # S1: UI wireframes
TASK_MAP[12]="869dexb16"  # S1: Design & Testing doc
TASK_MAP[13]="869dexb1e"  # S1: Review recording
TASK_MAP[14]="869dexb1g"  # S2: BabelDOC
TASK_MAP[15]="869dexb1n"  # S2: Mistral OCR
TASK_MAP[16]="869dexb1r"  # S2: SSE endpoint
TASK_MAP[17]="869dexb21"  # S2: Upload UI
TASK_MAP[18]="869dexb26"  # S2: Multilingual viewer
TASK_MAP[19]="869dexb27"  # S2: Frontend ↔ Backend
TASK_MAP[20]="869dexb2c"  # S2: QA translation tests
TASK_MAP[21]="869dexb2f"  # S2: E2E demo EN→DE
TASK_MAP[22]="869dexb2n"  # S2: Sprint 2 recording
TASK_MAP[23]="869dexb2t"  # S3: Matrix protocol
TASK_MAP[24]="869dexb2x"  # S3: Cross-border view
TASK_MAP[25]="869dexb32"  # S3: DE+FR document index
TASK_MAP[26]="869dexb38"  # S3: GDPR review
TASK_MAP[27]="869dexb3a"  # S3: Final design doc
TASK_MAP[28]="869dexb3j"  # S3: Production deploy
TASK_MAP[29]="869dexb3w"  # S3: Capstone demo video
TASK_MAP[30]="869dexb40"  # S3: Code freeze & submission
TASK_MAP[31]="869dexb43"  # S3: Sprint 3 recording
TASK_MAP[32]="869dexv68"  # S2: Domain glossary management
TASK_MAP[33]="869dey6c9"  # S3: Favicon — Cloudflare Pages frontend
TASK_MAP[34]="869df865u"  # S1: pytest test suite — FastAPI backend (Akira)
TASK_MAP[35]="869df8661"  # S1: Vitest test suite — Next.js frontend (Akira)
TASK_MAP[36]="869df866c"  # S2: Playwright E2E tests (Akira)
TASK_MAP[37]="869df866n"  # S2: OCR quality benchmark (Akira)
TASK_MAP[38]="869df866w"  # S3: Performance test /query (Akira)
TASK_MAP[39]="869df8677"  # S3: Accessibility audit a11y (Akira)
TASK_MAP[40]="869dfdqah"  # S1: Review & finalize requirements.md (all team)
TASK_MAP[41]="869dgc2np"  # S1: Replace PyMuPDF (AGPL) with license-safe PDF extraction
TASK_MAP[42]="869dja24c"  # Backlog: AGPL Open Core vs Proprietary licensing decision
