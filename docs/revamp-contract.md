# EvidenceEU — Frontend Revamp Contract (Issue #30)

**Branch:** `feat/ui-revamp` (scoped worktree; merge to `main` only after all gates green)
**Stitch source of truth:** project `16375579204261083556` (Mihai's, 105 screens)
**Forbidden Stitch project:** `14853395309297419919` (Karen's legacy — NEVER reference)
**Scope:** `frontend/` ONLY. Do not touch `backend/`, `worker/`, root `AGENTS.md`.

---

## §User-Goal (verbatim intent)

Full UI/UX revamp of the EvidenceEU frontend: retire the old UI, implement a
Stitch-derived design system with Atomic Design architecture, wire all 8 user
flows to the live backend (upload+OCR → translate → SSE search), enforce four
states per screen (loading/success/error/empty), WCAG 2.1 AA compliance, and
mobile responsiveness — delivered behind 8 evaluator gates that must all exit
green before merge.

Fidelity words (each maps to a measurable criterion below):
- "pixel level" fidelity to Stitch → GATE 6 (4 states) + reviewer brand coherence
- "exactly the same" design language → GATE 2 (no hex, tokens only)
- "WCAG 2.1 AA" → GATE 4
- "every screen, every state" → GATE 6

---

## §Screens (10 canonical — chosen from Stitch project 16375579204261083556)

### Anonymous / Public (4)
| # | Screen | Stitch screen IDs (4-state mapping) | Route |
|---|--------|--------------------------------------|-------|
| 1 | Landing (scroll narrative) | **No dedicated Stitch screens** — composite custom build (hero/brand narrative). Mobile: none. | `/` |
| 2 | Search | screen-16 (empty), screen-18 (loading), screen-17 (success), screen-20 (error) | `/search` |
| 3 | Chat Logged-out | screen-55 (empty/logged-out), screen-57 (loading), screen-56 (success/conversation), screen-58 (error) | `/chat` |
| 4 | Matrix Login | screen-72 (empty/default), screen-74 (loading), screen-72 (success → dismiss), screen-73 (error). Mobile: screen-81 | modal over `/` |

### Authenticated / Logged-in (6)
| # | Screen | Stitch screen IDs (4-state mapping) | Route |
|---|--------|--------------------------------------|-------|
| 5 | Dashboard | **Composite — no single Stitch screen.** Aggregates `/health` status + mock recent-activity list. States derived from health endpoint response. | `/dashboard` |
| 6 | Upload | screen-01 (empty/idle), screen-04 (loading/processing), screen-05 (success), screen-06 (error). Supplementary: screen-02 (dragover), screen-03 (file selected), screen-11 (network error), screen-12 (OCR confidence) | `/upload` |
| 7 | Translation | screen-27 (empty/ready), screen-28 (loading/progress), screen-29 (success/complete), screen-30 (error). Supplementary: screen-37 (diff view) | `/translation` |
| 8 | Compare | screen-42 (empty/document selector), screen-53 (loading), screen-40 (success/side-by-side), screen-54 (error). Supplementary: screen-41 (inline diff) | `/compare` |
| 9 | Settings | screen-82 (empty/profile default), implicit loading (save in progress), screen-91 (success/saved toast), screen-82 error variant. Tabs: screens 82–90 | `/settings` |
| 10 | Exchange | screen-70 (empty/create room), implicit loading (room joining), screen-71 (success/active room), error variant (mock). Mobile: screen-104, screen-105 | `/exchange` |

---

## §Flows → API Endpoints (8 flows; source: docs/demo/api-contracts.md + docs/wireframes/backend-api-for-wireframes.md)

| Flow | Endpoint | Method | GDPR header | Notes |
|------|----------|--------|-------------|-------|
| Health warm-up | `/api/v1/health/` | GET | none | fire on app load; "Connecting…" spinner until 200 |
| 1. Landing | (none — static narrative) | — | — | warm-up only |
| 2. Upload + OCR | `/api/v1/documents/` | POST | `X-GDPR-Consent: demo` | multipart `file` + `target_lang`; returns `pages[]` + `confidence` |
| 3. Translation | `/api/v1/translate/` | POST | `X-GDPR-Consent: demo` | send `pages[]` from upload; returns `translated_pages[]`; detect `[truncated for demo]` suffix → banner |
| 4. SSE Search | `/api/v1/search/?q=&gdpr_consent=demo&top_k=5` | GET (EventSource) | `?gdpr_consent=demo` (query — EventSource can't send headers) | events: `result` / `done` (`[DONE]`) / `error`; tolerate `: ping`; exp backoff 2/4/8s max 3 |
| 5. Compare | (client-side — uses upload+translate results) | — | — | diff via `src/lib/diff.ts` (exists) |
| 6. Chat (logged-out) | (mock — no chat backend in MVP) | — | — | static/mock data in `src/data/mockData.ts` |
| 7. Matrix Login | (mock — Matrix is NFR-10, Sprint 3) | — | — | mock auth context; no real Matrix call |
| 8. Exchange | (mock — Matrix-based, Sprint 3) | — | — | mock room state |
| 9. Settings | (local — preferences in localStorage) | — | — | no backend call |
| 10. Dashboard | aggregates `/health` + mock recent activity | GET | none | composite |

### Demo fallback
If `GET /api/v1/health/` fails after 3 retries → load `frontend/public/demo-fallback.json`
(EXISTS) and render through the same success-state components. Show
"Demo mode — backend offline" banner.

### Typed client
Generate from FastAPI OpenAPI spec:
`bunx @hey-api/openapi-ts --input http://localhost:8000/openapi.json --output frontend/src/lib/api-generated/`
All API calls go through this typed client — no raw `fetch()` with hardcoded shapes.
(Existing `src/lib/api.ts` may be kept as a thin adapter or replaced — researcher decides.)

---

## §Four-State Requirement (per screen)

Every one of the 10 screens MUST implement and render all 4 states, each backed
by a Storybook story:
| State | Trigger | Visual |
|-------|---------|--------|
| loading | request in flight | spinner / skeleton |
| success | 2xx response | data rendered |
| error | 4xx/5xx or stream error | banner + retry CTA |
| empty | no data / no query | illustration + CTA |

Logic for state transitions lives in `src/hooks/use{Screen}State.ts` — NEVER in JSX.

---

## §Atomic Design Layers (source: docs/production-component-guide.md)

```
frontend/src/components/{domain}/
├── atoms/       # Button, Input, Badge, Spinner, Icon, Tag — Readonly<T> props
├── molecules/   # FileCard, SearchBar, TranslationPanel, DiffLine
├── organisms/   # UploadForm, SearchResults, CompareView (the 4-state owners)
├── templates/   # UploadTemplate, SearchTemplate — page layouts
├── index.ts     # barrel
└── __tests__/   # co-located .test.tsx
```

Domains: `atoms` (shared barrel), `upload`, `search`, `translation`, `compare`,
`exchange`, `settings`, `chat`, `matrix-login`, `dashboard`, `mobile`, `shell`.

Every component:
- `Readonly<T>` props interface (AST-enforced by validate.js)
- co-located `.module.css` + `.stories.tsx` + `.test.tsx`
- barrel `index.ts` at every Atomic level

---

## §Component-Map

(Verified by researcher 2026-07-09 against Stitch inventory + codebase audit.)

| Screen | Atoms | Molecules | Organism (4-state owner) | Template | Hook(s) | Page route |
|--------|-------|-----------|--------------------------|----------|---------|------------|
| **Landing** | HeroBadge, FeatureIcon, TrustBadge | ScrollSection, HeroBlock, FeatureCard | LandingNarrative (loading/success/error/empty) | LandingTemplate | `useScrollReveal.ts`, `useHealthWarmup.ts` | `app/page.tsx` |
| **Search** | ResultCard, CitationBadge, StreamDot | SearchBar, StreamingIndicator, ResultItem | SearchResults (loading/success/error/empty) | SearchTemplate | `useSearchSSE.ts` | `app/search/page.tsx` |
| **Chat** | MessageBubble, CitationLink, TypingDot | ChatInput, MessageList, CitationPanel | ChatConversation (loading/success/error/empty) | ChatTemplate | `useChatState.ts` | `app/chat/page.tsx` |
| **Matrix Login** | SocialButton, ConsentCheckbox, ErrorCode | LoginForm, RegisterForm, TwoFactorForm | MatrixLoginModal (loading/success/error/empty) | _(modal — no template)_ | `useMatrixAuth.ts` | modal component (rendered over any route) |
| **Dashboard** | StatCard, ActivityItem, HealthDot | RecentActivity, PipelineStatus, QuickActions | DashboardGrid (loading/success/error/empty) | DashboardTemplate | `useDashboardState.ts`, `useHealthWarmup.ts` | `app/dashboard/page.tsx` |
| **Upload** | ConfidenceBadge, FileIcon, ProgressRing | DragDropZone, FileCard, UploadProgressBar | UploadForm (loading/success/error/empty) | UploadTemplate | `useUploadState.ts`, `useDragAndDrop.ts` | `app/upload/page.tsx` |
| **Translation** | LanguageBadge, QualityScore, TruncationTag | TranslationPanel, LanguageSelector, GlossaryChip | TranslationView (loading/success/error/empty) | TranslationTemplate | `useTranslationState.ts` | `app/translation/page.tsx` |
| **Compare** | DiffHighlight, LineNumber, ChangeBadge | DiffLine, SideBySidePanel, InlineDiffView | CompareView (loading/success/error/empty) | CompareTemplate | `useCompareState.ts` | `app/compare/page.tsx` |
| **Settings** | ToggleSwitch, SuccessToast, SettingLabel | SettingsForm, ProfileSection, NotificationPrefs | SettingsPanel (loading/success/error/empty) | SettingsTemplate | `useSettingsState.ts` | `app/settings/page.tsx` |
| **Exchange** | ParticipantAvatar, RoomStatus, SendButton | RoomForm, ParticipantList, DocumentAttach | ExchangeRoom (loading/success/error/empty) | ExchangeTemplate | `useExchangeState.ts` | `app/exchange/page.tsx` |

**Shared atoms** (barrel at `src/components/atoms/index.ts`):
Button, Input, Badge, Spinner, Icon, Tag — used across all domains.

**Shared hooks:**
- `useHealthWarmup.ts` — fires `GET /api/v1/health/` on app mount; shared by Landing + Dashboard
- `useDemoFallback.ts` — loads `public/demo-fallback.json` after 3 health failures; injects "Demo mode" banner

**Key reuse:**
- `src/lib/diff.ts` (existing) — used by `useCompareState.ts` for client-side diffing
- Mock data from `src/mocks/{documents,exchange,glossary}.ts` will be migrated to `src/data/mockData.ts` before legacy deletion

---

## §Legacy-Purge

### DELETE manifest (37 files — verified against filesystem 2026-07-09)

**Pages / routes (6):**
- `frontend/src/app/viewer/page.tsx` — old viewer route (replaced by Upload+Translation flow)
- `frontend/src/app/page.tsx` — old home page (replaced by Landing scroll narrative)
- `frontend/src/app/compare/page.tsx` — old compare page (rebuild as Atomic)
- `frontend/src/app/search/page.tsx` — old search page (rebuild as Atomic)
- `frontend/src/app/upload/page.tsx` — old upload page (rebuild as Atomic)
- `frontend/src/app/exchange/page.tsx` — old exchange page (rebuild as Atomic)

**CSS files (6):**
- `frontend/src/app/document-viewer.css` — flat CSS (replaced by CSS Modules)
- `frontend/src/app/exchange/DocumentViewerPage.module.css` — orphaned module CSS
- `frontend/src/app/HomePage.module.css` — old home styling (replaced by LandingTemplate)
- `frontend/src/app/search/SearchPage.module.css` — old search styling
- `frontend/src/components/compare/DocumentComparison.module.css`
- `frontend/src/components/document/DocumentUploader.module.css`

**Components — compare (3):**
- `frontend/src/components/compare/CompareView.stories.tsx`
- `frontend/src/components/compare/DocumentComparison.stories.tsx`
- `frontend/src/components/compare/DocumentComparison.tsx`

**Components — document (7):**
- `frontend/src/components/document/__tests__/DocumentUploader.test.tsx`
- `frontend/src/components/document/DocumentUploader.stories.tsx`
- `frontend/src/components/document/DocumentUploader.tsx`
- `frontend/src/components/document/DocumentViewer.module.css`
- `frontend/src/components/document/DocumentViewer.stories.tsx`
- `frontend/src/components/document/DocumentViewer.tsx`
- `frontend/src/components/document/GlossaryOverridePanel.module.css`
- `frontend/src/components/document/GlossaryOverridePanel.stories.tsx`
- `frontend/src/components/document/GlossaryOverridePanel.tsx`

**Components — viewer (2):**
- `frontend/src/components/viewer/DocumentPanel.stories.tsx`
- `frontend/src/components/viewer/DocumentPanel.tsx`
- `frontend/src/components/viewer/LanguageSelector.tsx`

**Components — exchange (3):**
- `frontend/src/components/exchange/ExchangePanel.module.css`
- `frontend/src/components/exchange/ExchangePanel.stories.tsx`
- `frontend/src/components/exchange/ExchangePanel.tsx`

**Components — search (5):**
- `frontend/src/components/search/__tests__/SearchResults.test.tsx`
- `frontend/src/components/search/SearchBar.stories.tsx`
- `frontend/src/components/search/SearchBar.tsx`
- `frontend/src/components/search/SearchResults.stories.tsx`
- `frontend/src/components/search/SearchResults.tsx`

**Components — ui (4):**
- `frontend/src/components/ui/MatrixLoginModal.module.css`
- `frontend/src/components/ui/MatrixLoginModal.tsx`
- `frontend/src/components/ui/NavigationBar.module.css`
- `frontend/src/components/ui/NavigationBar.stories.tsx`
- `frontend/src/components/ui/NavigationBar.tsx`

**Components — mobile (11 — rebuild with Atomic structure):**
- `frontend/src/components/mobile/ExchangePanelMobile.tsx`
- `frontend/src/components/mobile/ExchangeSendDocumentMobile.tsx`
- `frontend/src/components/mobile/index.ts`
- `frontend/src/components/mobile/SearchEmptyMobile.tsx`
- `frontend/src/components/mobile/SearchErrorMobile.tsx`
- `frontend/src/components/mobile/SearchLoadingMobile.tsx`
- `frontend/src/components/mobile/SearchNoResultsMobile.tsx`
- `frontend/src/components/mobile/UploadDragoverMobile.tsx`
- `frontend/src/components/mobile/UploadErrorMobile.tsx`
- `frontend/src/components/mobile/UploadFileSelectedMobile.tsx`
- `frontend/src/components/mobile/UploadProcessingMobile.tsx`

**Mocks (3 — migrate content to `src/data/mockData.ts` before deletion):**
- `frontend/src/mocks/documents.ts`
- `frontend/src/mocks/exchange.ts`
- `frontend/src/mocks/glossary.ts`

**Hooks (3 — rebuild as `use{Screen}State.ts` pattern):**
- `frontend/src/hooks/useAuth.ts`
- `frontend/src/hooks/useAuthGuard.tsx`
- `frontend/src/hooks/useT.ts`

**Lib (2 — replaced by typed client + new API layer):**
- `frontend/src/lib/api.ts`
- `frontend/src/lib/__tests__/api.test.ts`

**Total: 55 files to delete.**

### FLAGGED: `tokens.css` wrong project reference
`frontend/src/app/tokens.css` line 5 cites Karen's project `14853395309297419919` — MUST be corrected to `16375579204261083556`. TRACK A will fix during token relocation to `frontend/src/styles/tokens.css`.

### KEEP (infra — do NOT delete)
- `frontend/src/components/DatadogInit.tsx`
- `frontend/src/components/LaminarInit.tsx`
- `frontend/src/components/TolgeeClientProvider.tsx`
- `frontend/src/lib/datadog-config.ts`
- `frontend/src/lib/laminar-config.ts`
- `frontend/src/lib/newrelic-config.ts`
- `frontend/src/lib/sentry-config.ts`
- `frontend/src/lib/tolgee.ts`
- `frontend/src/lib/diff.ts` (reused by Compare flow)
- `frontend/src/lib/__tests__/diff.test.ts` (tests for diff — keep)
- `frontend/src/middleware.ts`
- `frontend/src/test-setup.ts`
- `frontend/src/types/index.ts`
- `frontend/src/app/layout.tsx` (root layout — adapt, don't delete)
- `frontend/src/app/globals.css` (merge into tokens.css or keep as reset)
- `frontend/src/app/tokens.css` (relocate to `src/styles/tokens.css`, fix comment)
- `frontend/src/app/global-error.tsx` (Next.js error boundary — keep)

TRACK A must `git rm` every file in the DELETE manifest and confirm
`find frontend/src -name "*.tsx" | wc -l` drops to ≤5 (infra files only) before rebuilding.

---

## §Hard-Problems (candidates for one-shot frontier consult)

1. **SSE reconnect logic** (Risk: HIGH — data loss + zombie connections)
   - **Problem:** `EventSource` auto-reconnects opaquely on network drop, but our SSE endpoint (`GET /api/v1/search/`) emits `event: error` as an APPLICATION-level event (not a transport error). The browser's native `onerror` fires for BOTH transport failures AND server-sent `error` events. We must distinguish:
     - Transport drop (no `done` received) → retry with backoff (2s / 4s / 8s, max 3 attempts)
     - Server `error` event → close connection, show error banner, offer manual retry
   - **Sprint 2 constraint:** No `sequence` field — cannot dedup on reconnect. Must close + re-query from scratch on each retry.
   - **Cleanup risk:** `EventSource` not closed on React unmount → zombie connections accumulate. Must track active connection in ref and call `.close()` in cleanup.
   - **Keepalive:** Server sends `: ping` comment lines every 10s during RAG wait. EventSource ignores these natively — no client handling needed, but a 30s first-event timeout must be implemented manually (EventSource has no native timeout).
   - **Recommended approach:** Custom `useSearchSSE` hook wrapping manual `EventSource` lifecycle: open → listen `result`/`done`/`error` → track retry count in ref → cleanup on unmount/new query. Do NOT use `fetch()` + `ReadableStream` (loses auto-reconnect baseline). Consider `@microsoft/fetch-event-source` if native EventSource proves too limited for header injection in future sprints.
   - **Source:** `docs/demo/api-contracts.md` §3, lines 196–201.

2. **Glass-material WCAG-AA fallback** (Risk: MEDIUM — contrast failure on dynamic backgrounds)
   - **Problem:** "Liquid Glass" (backdrop-filter: blur + low-opacity background) on nav + hero looks premium but fails WCAG 4.5:1 contrast when content scrolls behind it. The glass material's effective contrast depends on what's underneath — impossible to guarantee statically.
   - **Two-variant requirement:**
     - Default: `backdrop-filter: blur(20px)` + `background: rgba(255,255,255,0.72)` (glass)
     - Fallback: `@media (prefers-reduced-transparency: reduce)` → solid `background: var(--surface)` (guaranteed 4.5:1)
   - **Additional constraint:** Safari < 17.4 doesn't support `prefers-reduced-transparency`. Must provide JS-based detection or always ship the solid variant as a graceful degradation base, then ENHANCE to glass when supported.
   - **Contrast audit:** Text on glass must use `--on-surface` (#1a1c1c) which achieves 14.7:1 on white but only ~4.2:1 on some hero images. Solution: add a semi-opaque scrim layer under text that guarantees minimum contrast regardless of background.
   - **Recommended approach:** CSS custom property `--nav-bg` toggled by a `[data-glass-supported]` attribute on `<html>`. Default = solid. JS feature-detects `backdrop-filter` support + `prefers-reduced-transparency` → adds attribute. GATE 4 (axe-core) validates contrast on all 10 screens.

3. **Scroll-driven animation performance** (Risk: MEDIUM — Lighthouse regression below 85)
   - **Problem:** Landing page needs ≥3 pinned/scrub sections with scroll-linked animation. Naive JS scroll listeners cause layout thrashing and drop Lighthouse performance score. GSAP ScrollTrigger adds ~45KB gzipped; CSS `animation-timeline: view()` is zero-JS but only supports simple reveals (no pinning/scrubbing) and has no Firefox support (as of 2026-07).
   - **Decision matrix:**
     - Simple fade/slide reveals → CSS `animation-timeline: view()` with `@supports` guard
     - Pinned sections with scrub → GSAP ScrollTrigger (lazy-loaded, code-split via `next/dynamic`)
     - Fallback for no-JS / `prefers-reduced-motion` → static layout, all content visible, zero animation
   - **Performance budget:** Total JS for landing page ≤ 150KB gzipped. GSAP must be tree-shaken (import only `gsap` + `ScrollTrigger`, not the full package).
   - **`prefers-reduced-motion` contract:** When active, ALL scroll animations are disabled — content renders in final position immediately. This is not optional; GATE 7 checks for it.
   - **Recommended approach:** `useScrollReveal` hook that checks `window.matchMedia('(prefers-reduced-motion: reduce)')` on mount. If reduced → no-op (return static refs). If full-motion → dynamically import GSAP, register ScrollTrigger, attach to section refs. Cleanup kills all ScrollTrigger instances on unmount.
   - **Source:** Contract §Evaluator-Gate-Exit-Conditions GATE 7.

---

## §Design-Tokens (from docs/stitch-generation-prompts.md + production-component-guide.md)

Single source: `frontend/src/styles/tokens.css` (NEW location — move from `app/tokens.css`).
All values are CSS custom properties. ZERO hardcoded hex in any `.tsx`/`.ts`.
Tailwind `theme.extend` references `var(--stitch-*)` only (already partially wired).

Colors (Material roles): primary `#005796`, error `#D4351C`, warning `#F47738`,
success `#00703C`, surface `#faf9f8`, focus `#FFDD00` (+ full role set in guide).
Type scale: headline-xl 36/44 700, headline-lg 24/32 700, body-md 16/24 400,
label-sm 14/20 400.
Spacing: unit 4, xs 8, sm 12, md 16, lg 24, xl 32, container-max 1280.
Typography stack: `-apple-system, BlinkMacSystemFont, "Inter", system-ui, sans-serif`
(SF Pro feel; engineer confirms vs Public Sans after reading type scale).

---

## §Validator (scripts/validate.js — DOES NOT EXIST YET)

**Critical:** `scripts/validate.js` is referenced as a gate but is missing.
TRACK A's FIRST deliverable is to CREATE it (spec in production-component-guide.md
§AST Validation Rules). Checks:
| Rule | Detection |
|------|-----------|
| No hardcoded hex/rgb/hsl in `.tsx`/`.ts` | AST string-literal scan |
| All component props use `Readonly<T>` | AST declaration check |
| No logic (useState/handlers >N lines) in component bodies | AST function scan |
| No placeholder names (foo/bar/TODO) | AST identifier scan |
| `dark:` variants present on color classes | Tailwind class scan |

Must `exit 0` on clean, `exit 1` with a violation list on failure.

---

## §Evaluator-Gate-Exit-Conditions (binary — source: PHASE 4)

| Gate | Binary exit condition |
|------|----------------------|
| G1 Legacy purge | `grep -rl "legacy\|old-ui\|deprecated" frontend/src` empty AND §Legacy-Purge all deleted |
| G2 Design system | `node scripts/validate.js` exit 0 AND `bun run lint` exit 0 AND `bun run typecheck` exit 0 AND no hex in `frontend/src/**/*.{ts,tsx}` |
| G3 Tests | `bun run test` all pass, ≥80% cov on `hooks/`, every component has `.test.tsx` + `.stories.tsx` |
| G4 A11y | axe-core zero violations on all 10 screens; keyboard nav no traps; `bun run test:e2e` exit 0 |
| G5 Backend wiring | upload renders `pages[]`; translate renders `translated_pages[]`; SSE streams + `done` closes; retry on drop; GDPR headers present; demo-fallback on backend down |
| G6 Four states | each of 10 screens renders loading/success/error/empty (Storybook) |
| G7 Scroll narrative | ≥3 pinned/scrub sections animate; reduced-motion → static; Lighthouse ≥85 |
| G8 Mobile | 375×812 no overflow; 768×1024 nav collapses |

Max 8 evaluator iterations. Evidence = command output copied to
`docs/revamp-status.md §Gate-Evidence`.

---

## §Backend-Liveness (for GATE 5)

Local backend target: `http://localhost:8000` (FastAPI dev). If unavailable,
GATE 5 backend-wiring sub-checks fall back to the live Worker
`https://evidence-eu-worker.mc146.workers.dev` (per api-contracts.md).
Demo-fallback path is always tested regardless.

---

## §Out-of-Scope
- Backend changes (any file under `backend/` or `worker/`)
- Real Matrix integration (NFR-10, Sprint 3) — mock auth/rooms only
- Real chat backend — mock only
- Enriched Sprint-3 SSE schema — implement Sprint-2 flat schema (actual)
- `truncated: bool` field — detect via `[truncated for demo]` suffix heuristic
- Committing — leave all changes staged (`git add -A`), do NOT commit

## §In-Scope (implicit existing behavior preserved)
- All observability init (Datadog/Laminar/Sentry/NewRelic/Tolgee) must keep working
- GDPR consent flow unchanged
- Existing passing tests must not regress (update mechanically where APIs change)
