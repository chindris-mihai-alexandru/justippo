# EvidenceEU Frontend Revamp Guide

**Companion to:** Issue #30 (backend↔frontend wiring + full UI/UX revamp) and `docs/production-component-guide.md` (component mechanics) + `docs/demo/api-contracts.md` (backend contract).
**Status:** Sprint 3 · **Owner:** Ahmed Hassan (Frontend) · **Execution:** AdaL Engineer mode (loop engineering)
**Status:** Capstone complete (v1.0.0). Phase 2 (healthcare/EHDS) on roadmap.

---

## 0. How to use this guide

This is the **authoritative design/execution brief** for retiring the old UI and shipping the new Stitch-derived
EvidenceEU frontend. It answers *what to build, where the design comes from, how it should feel, and how to
execute it*. Three sibling docs cover the mechanics:

- `docs/production-component-guide.md` — Atomic Design, `Readonly<T>` props, theme-mapped Tailwind, AST validation, per-flow prompt templates.
- `docs/demo/api-contracts.md` — the **backend contract** to wire against (GDPR consent, upload+OCR, translate, SSE search).
- `docs/stitch-reference/generated/` — canonical Stitch screenshots from project `16375579204261083556`; the legacy HTML and screenshots are retained only as historical visual references.

---

## 1. Execution model — AdaL Engineer (loop engineering)

The revamp is driven by **AdaL Engineer** (`--mode engineer`), not manual prompting. Engineer mode is a
loop-engineering layer: it spins up supervised **worker agents** (coder, browser-use/evaluator, researcher,
reviewer), sets up a shared **`contract.md`**, gives each worker a plan doc (`builder_plan.md`, `test_plan.md`),
and iterates through evaluator passes (`eval_iter_1.md`, `eval_iter_2.md`, …). State **persists across sessions**
on disk, so the loop can self-heal (fix its own bugs, test, open PR) without babysitting.

### Model routing (cost-aware, per AdaL CEO guidance)
- **Engineer + routine workers:** cheap models (e.g. GLM-5.2) for the orchestration loop.
- **Browser-use / visual evaluator:** MiniMax M3 (≈10× cheaper than Opus 4.8) — used for *both* builder and evaluator per the AdaL bootcamp clone pattern.
- **Hard sub-problems only:** consult expensive frontier models (GPT-5.5, Fable 5, Opus 4.8) **once**, on demand — never as the default.

### Reference material for the agent
- AdaL Engineer docs: `https://docs.sylph.ai/features/engineer-mode`
- AdaL Bootcamp clone-web guides (operational + deep reference): `clone_guide_v2.md` and `clone_landing_page_101.md` from `SylphAI-Inc/adal-bootcamp-2`.
- Bootcamp clone prompt pattern (adapted): *"Clone <reference>, pixel + video level fidelity; use MiniMax M3 Browser Use for builder and evaluator; follow `contract.md`."*

### Suggested worker topology for this revamp
| Worker | Mode | Job |
|--------|------|-----|
| Researcher | deep-research | §3 cloning study → brand persona + token proposal |
| Builder | coding + HolyStitch MCP | generate components from `16375579204261083556` per `production-component-guide.md` |
| Evaluator | browser-use (MiniMax M3) | visual QA vs screenshots + §6 UX states; screenshot diff |
| Reviewer | code-review | `Readonly<T>`, no-hex, logic-in-hooks, `scripts/validate.js` |

The Engineer loops until the success criteria in §7 are met.

---

## 2. Design source of truth — Stitch project `16375579204261083556`

- **Use Mihai's project `16375579204261083556` (105 screens).** Do **not** use Karen's legacy `14853395309297419919`.
- **Pick & choose, don't lift all 105.** The AI selects the screens the platform actually needs and adapts them.
- **Cover both user modes:**
  - **Anonymous / non-registered:** landing, search-empty, chat logged-out, matrix-login, public corpus badge.
  - **Logged-in:** dashboard, upload history, translation, compare, settings, exchange, chat-with-context.
- **Every chosen screen must be built in ALL states** (loading / success / error / empty — see §6).
- **HolyStitch MCP** (`stitch-to-react` / `@stitch-to-react/mcp-server`) gives a deterministic baseline Next.js app
  (zero AI tokens); refine it into EvidenceEU's Atomic Design per `production-component-guide.md`.
- Screen inventory & token map: see `production-component-guide.md` §Screen Inventory and §Design Token Mapping.

---

## 3. Design inspiration & brand persona (cloning study)

A **researcher worker** analyzes the reference sites, extracts colors / typography / layout / spacing / brand
persona, and proposes a **unique EvidenceEU brand — inspired, not copied**. The engineer decides the final blend.

### Tier 1 — Primary legal/professional inspirations (hard anchors)
- **Harvey** — `https://www.harvey.ai/` (premium legal-AI polish, restraint, trust)
- **Legora** — `https://legora.com/` (collaborative legal workspace clarity)

### Tier 2 — EU / institutional, second-level
- `https://europe2031.ai/`
- `https://curia.europa.eu/site/` (Court of Justice of the EU — institutional gravity)
- `https://law.stanford.edu/`
- `https://legali.ai/`

### Tier 3 — Broader legal-AI landscape (third inspiration, after Harvey + Legora)
- `https://www.deepjudge.ai/`, `https://juristic.io/`, `https://www.irys.ai/`, `https://trovato.ai/`,
  `https://judicialmind.ai/`, `https://www.laine.ai/`, `https://www.mowly.ai/`, `https://maiq.ai/en`,
  `https://www.forseti.is/en`, `https://www.gouv.mc/`, `https://www.forsakringskassan.se/`,
  `https://www.zh.ch/de.html`, `https://www.eduskunta.fi/`, `https://anycase.ai/`, `https://mikeoss.com/`
- **Safe Sign Technologies** — reference only (acquired by Thomson Reuters, 2024); note its legal-LLM lineage.

### Medtech inspirations (Phase 2 — platform will address medtech; design system must be extensible)
- **Hard requirement / top choice:** `https://www.openevidence.com/`
- Then (AI's discretion): `https://sunoh.ai/`, `https://alphafold.com/`, `https://www.abridge.com/`,
  `https://www.verahealth.ai/home`, `https://glass.health/`

### Material & typography direction (Apple-inspired — final call by the AI)
Two Apple-style directions to evaluate and tune for the brand (the Engineer/AI decides what fits best; this is Mihai's preference, not a hard rule):

- **Glass / "Liquid Glass" surfaces.** Apply Apple's translucent, refractive material (WWDC25 / iOS 26 / macOS 26) where it elevates hierarchy without hurting legibility — e.g. floating top nav, sticky headers, modal sheets, command palettes, hero overlays, and card stacks on the landing page. Web equivalent: `backdrop-filter: blur()` + a semi-transparent fill + subtle 1px border + inner top highlight. **Accessibility guardrails (non-negotiable):** glass must still meet WCAG 2.1 AA contrast (4.5:1 body / 3:1 large text) — add a solid/scrim fallback or sufficient underlying contrast behind blurred regions; honor `prefers-reduced-transparency` (and `prefers-reduced-motion`) by degrading to a solid surface. Don't put body text directly on busy imagery through glass.
- **Font: San Francisco–inspired.** Mihai's preference is an Apple-feel typeface with **San Francisco (SF Pro)** as the north star. SF Pro is Apple's licensed system font and is **not** freely embeddable on the web, so the practical stack is: `-apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", system-ui, sans-serif` — Apple devices render true SF, everyone else gets **Inter** (the closest open-source SF substitute). The AI may keep the existing **Public Sans** from the Stitch design system if the clone study shows it better fits the institutional/legal persona, or swap to the SF/Inter stack for the sharper Apple vibe. Either way: one consistent type scale (the Stitch scale — Headline XL 36/44 700 … Body MD 16/24 400), token-mapped in `tokens.css`, no hardcoded font families in components.

### Brand target
Institutional credibility (Harvey/Legora/Curia) **+** modern product polish — authoritative but not
bureaucratic, refined but not sterile. The design should feel as credible as a public institution and as
intentional as a flagship product launch. Professional, but unmistakably a sharp startup. Token values are
EvidenceEU's own blend (primary #005796, EU ECL-derived functional colors) — not copies of any single design
system. Keep theme-mapped Tailwind (no hardcoded hex).

---

## 4. Landing page — social scrubbing / scroll-driven animation

The **engineer mode decides the best scroll-driven animation plan from beginning to end** of the landing page:
a cinematic, Apple-style product-launch narrative that flows scene-to-scene as you scroll.

### Tech options (web-validated, 2026)
| Technique | When to use | Notes |
|-----------|-------------|-------|
| **CSS Scroll-Driven Animations** (`animation-timeline: scroll()/view()`, `animation-range`) | 80% of effects — parallax, reveals, reading-progress bar | Zero bundle; Chrome/Edge 115+, Safari 26; Firefox behind flag (use Bramus polyfill ~8KB). Guard with `prefers-reduced-motion`. |
| **GSAP ScrollTrigger** | Pinning, scrub mapping, multi-section sequence choreography | Gold standard; ~22KB core (+ScrollTrigger for pinned). Use when pinning/scrub needed. |
| **Framer Motion** (`useScroll` / `whileInView`) | React-component scroll reveals | Hardware-accelerated via native `ScrollTimeline`; best DX in Next.js; ~31KB. |
| **Motion** (vanilla) | Middle ground, no React-specific needs | ~12KB. |

### Decision rule to encode in `contract.md`
- No pinning → **CSS View Timeline**.
- Pinned / scrubbed sequence → **GSAP ScrollTrigger**.
- React-component reveals → **Framer Motion `whileInView`**.
- **Always** wrap in `prefers-reduced-motion` + provide a static fallback (accessibility + NFR-06 WCAG 2.1 AA).

### References
- WWDC25 "What's new in Safari and WebKit" (scroll-driven animation, cross-document view transitions, anchor positioning).
- WebKit blog: *A guide to Scroll-driven Animations with just CSS* (Saron Yitbarek, 2025).
- Josh W. Comeau *Scroll-Driven Animations* (2026); GSAP ScrollTrigger docs.

---

## 5. Backend wiring (unchanged contract)

Wire the new UI to the **live** backend per `docs/demo/api-contracts.md` (no backend changes needed):
GDPR `X-GDPR-Consent` (header for POST, `?gdpr_consent=` for SSE), upload+OCR, translate (truncation banner),
SSE search (keepalive, `onerror` retry, in-stream `error` events), health warm-up, demo fallback. Full checklist in issue #30.

---

## 6. UX quality bar — the four states (good-UX research)

Every screen ships in **all four states**; never the happy path only.

- **Loading:** skeleton for page/section loads; progress bar for known-duration (uploads/installs); inline spinner for small actions; optimistic UI where safe. Don't show a spinner <1s (feels slower); add changing text after ~5s; past ~10s use a progress/step indicator, never a looping spinner.
- **Error:** never dump backend/DB errors to the UI (security + confusion); message = *what happened + why + clear next action*; **no silent failures** (button must always respond). Placement: toast for transient ("retrying"), modal only when blocking (payment/permissions), inline next to the field for forms.
- **Forms:** disable submit until valid + show what's missing; inline validation on blur; show char counts; prefill known data; show password requirements live; be forgiving with formatting (phone/dashes).
- **Empty:** first-run dashboard needs a CTA ("Create your first project"); empty search → suggest the query; zero-inbox treated as an achievement.
- **Graceful degradation:** each section fetches / loads / fails **independently** (Instagram pattern) — partial loads show what's ready; one failure doesn't blank the page.
- **Success:** acknowledge every completed action; confetti only for big milestones; small intuitive confirmations otherwise.

Map to Storybook stories + a11y (WCAG 2.1 AA) + Playwright. Reference: the *Build with Good UX* series (loading/success/error/empty states, partial/graceful degradation, success states).

---

## 7. Success criteria / Definition of Done

- **S2 — Token reconciliation complete:** `#005796` canonical primary; `#1d70b8` repurposed as `primary-container`. Tokens live in `frontend/src/styles/tokens.css`; Tailwind maps via CSS variables only (zero hardcoded hex in components).
- **S3 — Landing, Login, Register, Onboarding shipped. Brand direction established.** `AnonymousLayout` wraps `/`, `/login`, `/register`, `/onboarding`. Five-scene landing narrative (Hero → Problem → Solution → Trust → CTA) with scroll-reveal + `prefers-reduced-motion` fallback. Email/password auth via `loginWithCredentials`; nav Sign in links to `/login` (Matrix modal deferred to S4 removal). Vitest 133/133 + `scripts/validate.js` clean.
- **S4 — Anonymous public screens + Matrix removal.** `AnonymousLayout` extended to `/search`, `/chat`, `/public`. Search and chat show public corpus badge; `PublicCorpusView` catalogues EUR-Lex sources. `RequireAuth` redirects to `/login?redirect=`; Matrix login modal and `useMatrixLoginState` deleted.
- **S5 — Authenticated workspace.** `AuthenticatedLayout` (sidebar + nav + footer) for logged-in and protected routes; `/search` and `/chat` switch layout by auth. `useDashboard` four-state dashboard without demo-mode copy; logged-in search/chat corpus badges and enabled chat input.
- **S6 — Upload + history.** `useUploadView` with visible GDPR consent, OCR confidence badges (≥0.9 success / ≥0.7 warning / &lt;0.7 error), recent uploads history, neutral preview truncation copy.
- **S7 — Viewer + translated.** `DocumentViewer` shell with split panels, `LanguagePairBadge` (e.g. DE → EN), `useTranslationView` four-state support via `forcedState`, neutral truncation banner, and sample translation data in `mockData.ts`.
- **S8 — Compare + Exchange.** `useCompareView` and `useExchangeView` with `forcedState`; compare diff blocks from `COMPARE_SAMPLE_*`; exchange room UI with create/leave flow, end-to-end encryption label, no sprint/mock copy.
- **S9 — Settings.** `SettingsLayout` with section navigation; GDPR eight-domain compliance panel; interface language switcher wired through `useT` / Tolgee on save; four-state `useSettingsView`.
- **S10 — System screens.** `not-found.tsx` and `error.tsx` with production copy; Sentry logging without raw errors; `ConnectingOverlay` silent health check; global `OfflineBanner` with neutral sample-data copy.
- **S11 — SSE Search wiring.** `useSearch.ts` composes live SSE with `demo-fallback.json` search results in sample-data mode; `SEARCH_ERROR_COPY` and `SEARCH_SEEDED_QUERY` in `mockData.ts`; `SEARCH_SAMPLE_RESULTS` aligned to `SearchSSEEvent` shape.
- **S12 — Upload + OCR wiring.** `useUpload.ts` composes live OCR API with `demo-fallback.json` upload result in sample-data mode; `UPLOAD_ERROR_COPY`, `formatUploadPreviewNotice`, and `UPLOAD_LOW_QUALITY_WARNING` centralized in `mockData.ts`.
- **S13 — Translation wiring.** `useTranslate.ts` composes live translation API with `demo-fallback.json` translate result in sample-data mode; `TRANSLATION_ERROR_COPY` and `TRANSLATION_TRUNCATION_NOTICE` centralized in `mockData.ts`.
- **S14 — Health + offline fallback.** `OfflineModeContext` replaces ad-hoc demo wiring; silent health check via `ConnectingOverlay`; `useHealth` loads `demo-fallback.json` on API failure (`status: offline`); `useSearch` / `useUpload` / `useTranslate` consume fallback data as normal success UI; global `OfflineBanner` when `isOfflineMode`.
- **S15 — Typed API client.** `@hey-api/openapi-ts` generates SDK + types from `docs/api/openapi.json` into `src/lib/api-generated/gen/`; `index.ts` facade preserves hook-facing exports (`uploadDocument`, `checkHealth`, GDPR headers, SSE helpers).
- **S16 — Playwright + a11y.** `fixtures/a11y.ts` enforces WCAG 2.1 AA tags with zero violations; `a11y.spec.ts` scans 14 routes (public + auth-injected protected); `reduced-motion.spec.ts` asserts landing sections visible without scroll; fixes: auth link underline, onboarding `role="group"`, sidebar `inert` when closed.

- New Stitch-derived UI is the **only** UI in `frontend/src`; old UI fully removed.
- Built from `16375579204261083556` (not Karen's legacy ID); screens picked to cover anonymous **and** logged-in modes.
- Landing page has a deliberate scroll-driven (social-scrubbing) narrative per §4, with reduced-motion fallback.
- Unique EvidenceEU brand derived from §3 references (legal Tier 1–3 + medtech), not a copycat.
- All 8 flows wired to the backend contract; SSE search streams/reconnects/errors correctly.
- Every screen implements the four states (§6); `scripts/validate.js`, Vitest, Playwright a11y, `make lint` green.
- Shipped via CI/CD (see issue #75 — validated by an end-to-end platform test).
