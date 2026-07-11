---
name: evidenceeu
description: EvidenceEU canonical project conventions — frontend revamp, backend wiring, and CI/CD. Read this before every session.
---

## Execution Environment (Zed IDE)
- This skill runs inside **Zed IDE** — the agent auto-loads it before every session.
- MCP servers are wired via `~/.zed/settings.json` (project config), including `stitch` (Stitch source of truth) and `github`.
- stitch-mcp: `npx -y stitch-mcp-server@latest`, authenticated via the `STITCH_API_KEY` env var (set in `~/.zshrc`, inherited by Zed).
- Verify MCP connection: green dot in Agent Panel → Settings → MCP Servers.
- Live preview: `bun run dev` → http://localhost:3000 (Next.js HMR). Component preview: `bun run storybook` → :6006 (optional; deps not installed).
- Live URLs: Frontend `https://evidence-eu-frontend.pages.dev` · API `https://evidence-eu-api.mc146.workers.dev`
- Execution target is **Zed IDE** (retargeted from arena.ai / AdaL CLI) — do not route work through AdaL.

## Stitch Source of Truth
- ALWAYS use project ID: 16375579204261083556 (Mihai's canonical)
- NEVER use: 14853395309297419919 (Karen's legacy, archived)

## Hard Product Constraints (overrides everything else)
- This is a REAL PRODUCT. Zero "demo", "Sprint 3", "mock",
  "prototype", "recording", or "backend offline" copy anywhere.
- No "Connecting to backend…", "Connecting…" or any
  connecting status text visible to users. Ever.
- No GitHub repo link anywhere in the UI.
- No emojis anywhere in frontend/src — including
  unicode-escaped \u{…} variants. Use lucide-react icons only
  (already in package.json ^0.378.0).
- Canonical primary token: #005796. NEVER #1D70B8 as primary.
- SSE error copy: "Search is temporarily unavailable —
  please try again." Never "Connection lost."
- Offline fallback banner: "You're viewing sample data."
  Never "demo mode" or "backend offline."
- Truncation copy: "Preview limited to first N pages."
  Never "truncated for demo."

## Design Tokens (reconciled — single source of truth)
- primary: #005796 → bg-primary / text-primary
- on-primary: #ffffff → text-on-primary
- secondary-accent: #1d70b8 → bg-primary-container (NOT primary)
- error: #D4351C → bg-error
- warning: #F47738 → bg-warning
- success: #00703C → bg-success
- surface: #faf9f8 → bg-surface
- on-surface: #1a1c1c → text-on-surface
- on-surface-variant: #414751 → text-on-surface-variant
- outline: #717782 → text-outline
- outline-variant: #c1c7d2 → border-outline-variant
- focus: #FFDD00 → ring-focus
- Typography: -apple-system, BlinkMacSystemFont, "Inter",
  "Segoe UI", system-ui, sans-serif
- Spacing unit: 4px base → xs:8 sm:12 md:16 lg:24 xl:32
- Radius: sm:0.25rem md:0.5rem lg:0.75rem full:9999px
- Glass: backdrop-filter:blur(12-20px) + rgba fill +
  1px outline-variant border + inset highlight
  MUST degrade to solid under prefers-reduced-transparency
  MUST meet WCAG 2.1 AA ≥4.5:1 contrast at all times

## Frontend Rules
- Next.js 14 App Router, TypeScript with Readonly<T> props
- Tailwind theme-mapped only — zero hardcoded hex
- Atomic Design: atoms → molecules → organisms → pages
- Barrel index.ts per folder
- Logic ONLY in src/hooks/ — never in components
- Static data ONLY in src/data/mockData.ts
- Co-located *.stories.tsx + __tests__/*.test.tsx per component
- Every screen in 4 states: loading/success/error/empty
- WCAG 2.1 AA — 0 axe-core violations
- prefers-reduced-motion: always wrap animations
- prefers-reduced-transparency: always degrade glass to solid
- Run node scripts/validate.js after every change
- Old UI is fully deleted — build only from Stitch screens
- Use lucide-react for ALL icons (already installed)
- Free stock imagery from Unsplash/Pexels/Pixabay only
  (no attribution required, no recognizable persons/brands)
  Store in frontend/public/assets/ via next/image

## Authentication Rules
- Standard email + password sign-in only
- No "Matrix authentication", "Sprint 3", or "mock" copy
- Demo credentials: test@test.com / test123
- Document in docs/demo/demo-script.md ONLY (not in code)

## Backend Contract
- Read docs/demo/api-contracts.md before any wiring
- GDPR: X-GDPR-Consent header for POST, ?gdpr_consent= for SSE
- SSE retry: 2s backoff, max 3 retries
- Error copy: "Search is temporarily unavailable —
  please try again." (never "Connection lost")
- Health warm-up: GET /api/v1/health/ — silent, background only
- Demo fallback: frontend/public/demo-fallback.json —
  renders as normal success UI, no scary copy

## Specific Files With Known Violations (fix in relevant session)
- landing/HeroSection.tsx:16 → "Connecting to backend…" (§1.1)
- landing/HeroSection.tsx:21 → "Demo mode — backend offline" (§1.1)
- dashboard/DashboardView.tsx:41 → "Demo mode — backend offline" (§1.1)
- matrix-login/MatrixLoginModal.tsx:85 → sprint copy (§1.3)
- exchange/ExchangeView.tsx:16,51 → mock/sprint copy (§1.3)
- translation/TranslationView.tsx:129 → "truncated for demo" (§1.1)
- hooks/useSearchSSE.ts:119,127 → "Connection lost" copy (§1.5)
- shell/Footer.tsx:15 → GitHub link (§1.2)
- TrustSection.tsx:17 → GitHub prose (§1.2)
- TrustSection.tsx:13,18,23 → emojis (§1.6)
- HowItWorksSection.tsx:15,21,27 → emojis (§1.6)
- compare/CompareView.tsx:112 → emoji (§1.6)

## CI/CD Rules (Issue #75)
- Read .github/workflows/ci.yml before any changes
- Every change must be additive and backward-compatible
- Do NOT enable turbo-cache remote or Depot — marked dormant
- Warm critical path target: ≤115s
- Playwright E2E: isolated job, continue-on-error:true,
  Chromium only, non-blocking
