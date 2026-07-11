# EvidenceEU — UI Revamp (#30) + CI/CD (#75) Master Execution Brief

> **This is the canonical prompt for the Zed IDE agent (stitch-mcp + agent loop) running in this repo.**
> It supersedes the 23-session plan pasted into chat. Run it as one continuous agent loop in Zed IDE, or as 23 sessions in the stated order. **Part 2 (#30) must be fully merged + deployed before Part 3 (#75) starts** (issue #75 hard-depends on #30).
>
> **Proof-of-record rule:** after each major phase, update the design docs in §6 to reflect the *actually shipped* design. Delete obsolete scaffolding per §7.

---

## 0. What was missing from the previous plan (read first)

The pasted 23-session plan was technically complete for wiring, but it **did not** carry the product-positioning and "treat-it-like-a-real-product" constraints the owner added later. The gaps this brief closes:

1. **No inspiration-driven design direction.** The plan never told the model to *study* Harvey/Legora/EU-institutional sites and translate them into the EvidenceEU brand. It only listed them. → §2 fixes this with concrete visual direction distilled from live research.
2. **"Demo / Sprint 3 / prototype" copy leaks into the UI.** Confirmed in current `frontend/src`:
   - `landing/HeroSection.tsx:16` → `Connecting to backend…`
   - `landing/HeroSection.tsx:21` + `dashboard/DashboardView.tsx:41` → `Demo mode — backend offline`
   - `matrix-login/MatrixLoginModal.tsx:85` → `Matrix authentication (Sprint 3) — mock login for demo.`
   - `exchange/ExchangeView.tsx:16,51` → `// Mock — Exchange uses Matrix (Sprint 3)` + `mock room state for demo`
   - `translation/TranslationView.tsx:129` → `Document was truncated for demo.`
   - `hooks/useSearchSSE.ts:119,127` → `Connection lost, retrying…` / `Connection lost. Please check your network and try again.`
   - `shell/Footer.tsx:15` → `<a href="https://github.com/mchindris/evidence-eu">` ; `TrustSection.tsx:17` → `…on GitHub.`
   - **7 decorative emojis** (unicode-escaped `\u{…}` so a literal grep misses them): `TrustSection.tsx:13,18,23`, `HowItWorksSection.tsx:15,21,27`, `compare/CompareView.tsx:112`.
3. **No demo account / seeded reference document.** The live demo needs a guaranteed-login + a guaranteed-search-result doc. → §1.4.
4. **Token conflict.** `docs/stitch-generation-prompts.md` and `docs/stitch-reference/README.md` cite primary `#1D70B8` (Government blue) while `frontend-revamp-guide.md` / `revamp-contract.md` cite `#005796` as canonical. → §2.3 reconciles to `#005796`.

---

## 1. Hard product constraints (non-negotiable — overrides any "demo" framing)

### 1.1 Real product, not a demo recording
- The platform ships as a **real product**. No "demo", "Sprint 3", "mock", "prototype", "recording", or "backend offline" copy may appear in user-facing UI.
- Backend health check (`GET /api/v1/health/`) runs **silently in the background**. Never render `Connecting to backend…`, `Connecting…`, or any "connecting" status text. If the backend is unreachable, transition to offline/demo *fallback* silently (no scary error, no "connecting" copy).

### 1.2 No GitHub repo link in the UI
- Remove `<a href="https://github.com/…">` from `shell/Footer.tsx`.
- Remove the `MIT licensed. Inspect, audit, and contribute on GitHub.` prose from `TrustSection.tsx`.
- Footer may show: EvidenceEU wordmark, legal links (Privacy · Terms · GDPR), and `© 2026 EvidenceEU`. Nothing else.

### 1.3 Authentication = real-looking sign-in (no Matrix sprint copy)
- Replace `MatrixLoginModal` copy. It is a standard **email + password** sign-in that matches the brand. No "Matrix authentication", no "Sprint 3", no "mock login for demo".
- Exchange is presented as a **finished, secure document-exchange product** — not a sprint prototype. Remove `// Mock — Exchange uses Matrix (Sprint 3)` and `mock room state for demo`. Build it against the real `api-contracts.md` exchange shape (or a clean static representation that reads as production).

### 1.4 Demo credentials + seeded reference document (for the capstone presentation)
- **Demo account:** `test@test.com` / `test123`. Wire it so the sign-in form *can* authenticate against the live/demo backend, and document the credentials in `docs/demo/demo-script.md` (not committed to public code).
- **Seeded reference document:** guarantee the demo search query returns results. Seed a document such as an **EU residence-permit excerpt** or **GDPR Art. 17 (Right to Erasure)** into the corpus/index so searching `GDPR Germany` (or similar) **always returns ≥1 real result** on the live deploy. Confirm in the E2E platform test (Session 21).

### 1.5 Search must never say "Connection lost"
- Rewrite `useSearchSSE.ts` error copy to production-grade messaging (e.g. `Search is temporarily unavailable — please try again.`). Never `Connection lost. Please check your network and try again.`
- Architect so the demo never hits that path: the seeded reference doc (§1.4) + the `demo-fallback.json` path mean search **always** returns results offline or online.

### 1.6 Emojis → real assets
- **Delete every emoji** from `frontend/src` (including unicode-escaped `\u{…}`). Emojis are banned as UI icons/decorations.
- Replace with **one of**:
  (a) **`lucide-react`** (ALREADY a dependency in `frontend/package.json` — `^0.378.0`) — import named icons (e.g. `import { Shield, Globe, FileText, Search } from "lucide-react"`), color them via `currentColor` + theme tokens. **Do NOT hand-roll `src/components/atoms/Icon/`** — Lucide covers every glyph needed (shield, globe, document, search, bar-chart, etc.) and is the DRY choice. If a specific glyph is missing, add one small inline-SVG atom, not a whole set.
  (b) **free stock imagery** (see §3) for section/hero backgrounds.
- This also satisfies `docs/reference/emoji-conventions-reference.md` (code files: never emojis).

---

## 2. Design direction (the brand EvidenceEU deserves)

### 2.1 Source of truth
- Stitch project **`16375579204261083556`** (105 screens, Mihai's canonical). **Never** Karen's legacy `14853395309297419919`.
- AI picks the needed screens (both anonymous + logged-in modes) and refines them into Atomic Design per `production-component-guide.md`.

### 2.2 Inspiration → unique brand (study these, then differentiate)
Distilled from live research (Jul 2026):

| Source | What to steal | What to avoid |
|--------|----------------|----------------|
| **Harvey** (harvey.ai) | Institutional trust through *restraint*. Semantic (intent-based) tokens, not appearance-based. Copy that signals clarity, accountability, rigor. Deep, confident enterprise aesthetic. | Don't copy their exact layout — make it ours. |
| **Legora** (legora.com) | "Legal work, without limits." Confident precision; communicate platform *capability* without overexplaining. Repositioned-for-enterprise polish (aOS agentic OS framing). | Avoid feeling like a bootstrapped prototype. |
| **EU institutional** (curia.europa.eu, europe2031.ai, law.stanford.edu, legali.ai) | EU credibility cues: deep institutional blue `#003399`, accent yellow `#FFCC00`, generous whitespace, serif/clean sans hierarchy. | Don't make it a government form. Keep startup energy. |
| **Medtech (Phase-2 extensibility)** (openevidence.com, abridge.com, glass.health) | Clinical clarity, high information density done calmly. | Phase 2 only — design must be *extensible*, not copied now. |

**Brand persona (the target):** *institutional credibility (Harvey/Legora/Curia) + the cracked/cool/exciting/smart energy of an Apple product-launch page.* Professional, but unmistakably a sharp startup. Apple "Liquid Glass" (`backdrop-filter: blur()` + translucent fill + 1px hairline border + inner highlight) is the north star for glass surfaces — but **must** degrade to solid under `prefers-reduced-transparency` and stay ≥4.5:1 contrast (WCAG 2.1 AA).

### 2.3 Design tokens (RECONCILED — single source)
> Conflict resolved: **`#005796` is the canonical primary** (per `frontend-revamp-guide.md` + `revamp-contract.md`). **Do NOT use `#1D70B8`.** Fix `stitch-generation-prompts.md` / `stitch-reference/README.md` if they contradict.

Mirror these into `src/styles/tokens.css` as CSS custom properties, referenced by Tailwind theme mapping (zero hardcoded hex — `scripts/validate.js` enforces):

| Role | Hex | Tailwind |
|------|-----|----------|
| primary | `#005796` | `bg-primary` / `text-primary` |
| on-primary | `#ffffff` | `text-on-primary` |
| primary-container | `#1d70b8` → **rename/repurpose as secondary accent only**, not primary | `bg-primary-container` |
| error | `#D4351C` | `bg-error` |
| warning | `#F47738` | `bg-warning` |
| success | `#00703C` | `bg-success` |
| surface | `#faf9f8` | `bg-surface` |
| on-surface | `#1a1c1c` | `text-on-surface` |
| on-surface-variant | `#414751` | `text-on-surface-variant` |
| outline | `#717782` | `text-outline` |
| outline-variant | `#c1c7d2` | `border-outline-variant` |
| focus | `#FFDD00` | `ring-focus` |

- **Typography:** `-apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", system-ui, sans-serif` (SF Pro north star; Inter fallback). Scale: headline-xl `36/44 700`, headline-lg `24/32 700`, headline-md `19/28 700`, body-lg `19/28 400`, body-md `16/24 400`, label-md `16/24 700`, label-sm `14/20 400`, code `14/20 400`.
- **Spacing unit:** `4px` base → xs `8` / sm `12` / md `16` / lg `24` / xl `32`; container-max `1280px`.
- **Radius:** `sm 0.25rem` / `md 0.5rem` / `lg 0.75rem` / `full 9999px`.
- **Glass:** `backdrop-filter: blur(12–20px)` + `rgba` fill + 1px `outline-variant` border + inner `inset` highlight; `prefers-reduced-transparency: reduce` → solid `surface`/`surface-container`.

### 2.4 Landing page scroll narrative (Apple-style)
Engineer mode chooses the best start→end arc (problem → solution → 3 pillars [search / translation / exchange] → social proof → CTA). Tech: CSS `scroll()/view()` timelines (no bundle cost) + Framer Motion `whileInView` for React reveals + GSAP ScrollTrigger only if pinning/scrub is needed. **Always** wrap in `prefers-reduced-motion` with a static, fully-rendered fallback (no blank sections).

---

## 3. Asset strategy (free, commercial-safe)

- **UI glyphs:** build `src/components/atoms/Icon/` as inline SVG (stroke = `currentColor`, themed via tokens). No icon fonts, no emojis.
- **Section / hero imagery:** free commercial-use stock, **no attribution required**:
  - **Unsplash** (`unsplash.com`) — editorial, artistic, modern. Best for hero/trust backgrounds.
  - **Pexels** (`pexels.com`) — broad photos **+ free stock video** (Mixkit-style). Best for motion/ambient loops.
  - **Pixabay** (`pixabay.com`) — photos, vectors, illustrations in one place.
- Reference queries: `legal documents`, `EU architecture / Brussels`, `multilingual papers`, `cross-border / passport`, `abstract data / translation`, `court / institution`.
- **License hygiene:** Unsplash/Pexels/Pixabay are royalty-free + commercial + no-attribution, but avoid images with recognizable persons/brands/logos. Store curated assets in `frontend/public/assets/` (gitignore large binaries if needed) and reference via `next/image`.

---

## 4. Engineering rules (condensed from the design docs — all enforced)

1. **No legacy UI remains** — delete old component/page files; the new Stitch-derived UI is the only UI that ships.
2. **Atomic Design:** `atoms → molecules → organisms → templates → pages`. Barrel `index.ts` per folder. Co-located `*.stories.tsx` + `__tests__/*.test.tsx`.
3. **`Readonly<T>` props** (AST-validated by `scripts/validate.js`). **Logic only in `src/hooks/`**. Static data only in `src/data/mockData.ts`.
4. **Theme-mapped Tailwind + tokens.css only — ZERO hardcoded hex** (`node scripts/validate.js` fails the build on violation).
5. **Every screen in all 4 states:** loading (skeleton) / success / error / empty. Graceful degradation.
6. **WCAG 2.1 AA:** ≥4.5:1 body contrast, full keyboard nav, screen-reader labels, `prefers-reduced-motion` + `prefers-reduced-transparency` fallbacks.
7. **Wiring contract** (read `docs/demo/api-contracts.md` before any wiring): GDPR `X-GDPR-Consent` (header for POST, `?gdpr_consent=` for SSE `EventSource`); SSE `result`/`done`/`error` events; tolerate `: ping` keepalive; retry 2s backoff max 3; typed client via `@hey-api/openapi-ts` from the live OpenAPI.

---

## 5. The 23 sessions (run in order; refinements injected)

> Each session uses the model from the routing table (§8). Prompts below are the *refined* versions — the base mechanics are unchanged from the pasted plan; only the product/design constraints from §1–§3 are added. Do **not** write code before Session 1 (mapping) and Session 2 (tokens) are done.

**Part 2 — Issue #30**

- **S1 Map 105 screens → routes** (gemini-3-1-pro). Group by route, pick one baseline per route (desktop + success). Note variants.
- **S2 Extract tokens** (gemini-3-1-pro). Use §2.3 reconciled tokens. Write `tokens.css`, map Tailwind, import in `globals.css`. Run `node scripts/validate.js` → 0 hex.
- **S3 Foundation + Auth** (gemini-3-1-pro): Landing, Login, Register, Onboarding. **Apply §1.1–§1.3, §1.6**: no "Connecting…" (S1.1), real sign-in (S1.3), SVG/stock icons (S1.6), no GitHub footer yet (S1.2 done in S3 footer or S10).
- **S4 Anonymous public** (gemini-3-1-pro): Search-anon, Chat-logged-out, Public corpus, **Matrix login → rebuild as real sign-in (S1.3)**.
- **S5 Dashboard + Search-logged-in + Chat-context** (gemini-3-1-pro): AuthenticatedLayout. No "Demo mode" badges (S1.1).
- **S6 Upload + history** (gemini-3-1-pro): confidence badges (≥0.9 success / ≥0.7 warning / <0.7 error, theme classes). GDPR consent visible. No "truncated for demo" scary copy — use neutral `Preview limited to first N pages` if needed.
- **S7 Viewer + Translated** (gemini-3-1-pro): DocumentViewer shell. Split view. Language-pair badge.
- **S8 Compare + Exchange** (gemini-3-1-pro): **Exchange = finished product (S1.3), no mock/sprint copy.**
- **S9 Settings** (gemini-3-1-pro): SettingsLayout. GDPR 8 domains. Language i18n switcher.
- **S10 System screens** (claude-sonnet-4-5): `not-found.tsx`, `error.tsx` (log to Sentry silently, no raw error), `ConnectingOverlay.tsx` **→ repurpose as a silent background health check, never showing "Connecting to backend" text (S1.1)**, `OfflineBanner.tsx` → reword to neutral `You're viewing sample data` (no "demo"/"offline" fear copy).
- **S11 SSE Search wiring** (claude-sonnet-4-6): `useSearch.ts`. **Error copy = §1.5 production messaging. Seeded doc (§1.4) guarantees results.**
- **S12 Upload+OCR** (claude-sonnet-4-6): `useUpload.ts`. Neutral truncation copy.
- **S13 Translation** (claude-sonnet-4-6): `useTranslate.ts`.
- **S14 Health + Offline fallback** (claude-sonnet-4-6): silent health check (S1.1); `OfflineModeContext`; `demo-fallback.json` renders as normal success UI.
- **S15 Typed API client** (claude-sonnet-4-6): `@hey-api/openapi-ts` from live `/openapi.json`.
- **S16 Playwright + a11y** (claude-sonnet-4-6): axe-core WCAG 2.1 AA = 0 violations. Reduced-motion static assertion.
- **S17 Full validation** (claude-sonnet-4-5): `validate.js` → `make lint` → `make test-frontend` → `npx playwright test` → `make test-backend`. Fix in-order, no skip.

**→ Commit #30, open PR, merge to `main`, wait for live deploy at `evidence-eu-frontend.pages.dev`.**

**Part 3 — Issue #75 (start only after deploy)**

- **S18 Audit CI** (claude-sonnet-4-6): verify R5 gains, warm critical path ~100–115s. Audit only.
- **S19 paths-filter fast-path** (claude-sonnet-4-6): additive `changes` job, gate heavy jobs, keep license-check + notion-sync always-on.
- **S20 Keep frontend fast** (claude-sonnet-4-6): add `node scripts/validate.js` fail-fast in frontend CI; verify Playwright isolated/non-blocking/Chromium-only.
- **S21 Platform E2E vs live** (claude-sonnet-4-6): `platform.spec.ts` — **uses demo account §1.4 + seeded doc §1.4**; asserts search returns results (S1.5). `e2e-platform` job post-deploy, `continue-on-error: true`.
- **S22 Docs + rollback** (claude-sonnet-4-5): update `ci-optimization-implementation.md`; verify every change is additive/conditional.
- **S23 Final DoD** (claude-sonnet-4-5): YAML parseable, job graph, all DoD items confirmed.

---

## 6. Proof-of-record workflow (update docs as you ship)

After each phase, edit these docs to reflect the **actually shipped** state (not the plan):
- `docs/frontend-revamp-guide.md` — mark which screens shipped, note token reconciliation (#005796).
- `docs/production-component-guide.md` — keep in sync with real `tokens.css` + component inventory.
- `docs/stitch-generation-prompts.md` — annotate which Stitch prompts became real components; fix the `#1D70B8` → `#005796` conflict.
- `docs/demo/demo-script.md` — record demo credentials (`test@test.com`/`test123`) and the seeded reference document + demo search query.

---

## 7. Cleanup — delete obsolete scaffolding (after #30 merges)

Per their own "delete after" notes, remove once the revamp ships:
`docs/design-reference-bootcamp.md`, `docs/revamp-status.md`, `docs/revamp-contract.md`, `docs/stitch-reference/README.md`, `docs/stitch-reference/project-context.md`, `docs/wireframes/backend-api-for-wireframes.md`, `docs/reference/emoji-conventions-reference.md`, `docs/reference/dead-lawyer-theory-reference.md`, `docs/stitch-reference/generated/*.png`. **Keep** `requirements.md`, `design-and-testing.md`, `adr/`, `testing/`, `demo/api-contracts.md`, `use-case.md`, `ci-optimization-implementation.md`, and this brief.

---

## 8. Model routing (pin per task)

| Task | Model |
|------|-------|
| S1 screen map, S2 tokens, S3–S9 (28 screens) | gemini-3-1-pro |
| S10 system screens, S17/S22/S23 validation+docs | claude-sonnet-4-5 |
| S11–S16 wiring+tests, S18–S21 CI/CD | claude-sonnet-4-6 |
| Inline autocomplete | Zeta (free, automatic) |

Switch via the Agent Panel model selector or `Alt+Tab`.

---

## 9. Definition of Done

**#30:** New Stitch-derived UI is the only UI (old deleted); anonymous **and** logged-in covered; landing has deliberate scroll narrative + reduced-motion fallback; unique brand from §2.2; all 8 flows wired; SSE streams/reconnects/errors per contract (with §1.5 copy); every screen 4 states; `validate.js`+Vitest+Playwright-a11y+`make lint` green; **no "demo/Sprint 3/mock/Connecting to backend/GitHub link/emoji" copy remains** (§1); demo account + seeded doc work on live deploy.
**#75:** doc-only commits skip heavy jobs; warm critical path ≤~115s; **platform E2E passes on live deploy** (demo account + seeded doc); R5 gains intact; accelerators marked dormant; full stack still auto-deploys on `main`.
