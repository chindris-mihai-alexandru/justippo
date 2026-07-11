# EvidenceEU Skill

## Project Overview
- **EvidenceEU** — Multilingual document intelligence platform for cross-border migrants, legal professionals, HR in Europe
- Deadline: Jul 12, 2026
- Stack: Next.js (frontend) + FastAPI on Cloudflare Workers (Pyodide) + Cloudflare AI Gateway

## Architecture
```
Browser → Cloudflare Pages (Next.js) → Proxy Worker → API Worker (Pyodide/FastAPI) → Cloudflare AI Gateway
```

## Key Conventions

### CSS/Styling
- **ZERO hardcoded values in `frontend/src/`** — every value via `tokens.css` var()
- If a token doesn't exist: add it to `tokens.css` first, then reference from component
- Design system tokens: colors, spacing, typography, radius, blur, transitions, glass effects
- Border radius: `--stitch-radius-sm` (0.5rem), `--stitch-radius-md` (0.75rem), etc.
- Animation: animate-by-default + `@media (prefers-reduced-motion: reduce) { animation: none }`
- Scroll-driven `animation-timeline: view()` removed — causes invisible cards in Playwright

### Animation Pattern (MDN Standard)
```css
/* Default: animate */
.card { animation: fadeUp 0.6s ease both; }
/* Override: respect user preference */
@media (prefers-reduced-motion: reduce) {
  .card { animation: none; }
}
```

### DRY Principles
- `HealthStatus` type: defined once in `useHealth.ts`, imported by all consumers
- Skeleton component: reusable atom at `components/atoms/Skeleton.tsx`
- Global test mocks: in `test-setup.ts`, not per-file
- Manifest is single source of truth for audits

### Type Safety
- No unsafe `as` casts — use runtime validation
- `mountedRef` pattern for async unmount guards (not `isMounted` boolean)
- `useCallback` for memoized functions

### Testing
- Unit: `bun run test` (Vitest)
- E2E: `bun run test:e2e` (Playwright, Chromium-only on CI)
- Type check: `bun run typecheck`
- Lint: `bun run lint`

### Backend Constraints (Pyodide/WASM)
- No disk I/O, no threading, no subprocess
- No `sentry-sdk`, `ddtrace`, `langfuse`, `lmnr` — use custom HTTP forwarders
- Route all LLM calls through `app/integrations/cloudflare/gateway.py`

### Key Files
| File | Purpose |
|------|---------|
| `frontend/src/styles/tokens.css` | Design system tokens |
| `frontend/src/hooks/useHealth.ts` | HealthStatus type + health check |
| `frontend/src/components/atoms/Skeleton.tsx` | Reusable loading skeletons |
| `docs/unified-audit-manifest.json` | Visual audit source of truth |
| `AGENTS.md` | Project rules and constraints |
| `.zed/settings.json` | Zed IDE + stitch-mcp config |

### Live URLs
- Frontend: `https://evidence-eu-frontend.pages.dev`
- API: `https://evidence-eu-api.mc146.workers.dev`

### Stitch Integration
- Project ID: `16375579204261083556`
- MCP: `npx -y stitch-mcp-server@latest` via `.zed/settings.json`
- Verify: Green dot in Agent Panel → Settings → MCP Servers