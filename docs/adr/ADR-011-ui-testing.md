# ADR-011: UI Component Testing with Storybook, Vitest Portable Stories, and Chromatic

| Status | Date       | Author        |
|--------|------------|---------------|
| Accepted | 2026-06-12 | AdaL (SylphAI) |

## Context

The EvidenceEU frontend (Next.js 14, TypeScript, Tailwind CSS) needs a robust UI testing strategy that covers:

1. **Component isolation** — develop and test components independently of pages
2. **Accessibility (a11y)** — continuous WCAG 2.1 AA compliance as CI gate
3. **Interaction testing** — simulate user flows (drag-drop, keyboard, tab switching)
4. **Visual regression** — catch unintended visual changes across PRs
5. **No duplication** — stories should serve as both documentation and test source

## Decision

We adopt a **three-layer testing pyramid** for the frontend:

```
        ┌─────────────┐
        │  Playwright │  E2E — full user journeys (separate CI job)
        │   (Sprint 3)│
        ├─────────────┤
        │  Storybook  │  Component isolation + interaction + a11y
        │   + Vitest  │  (portable stories, single source of truth)
        ├─────────────┤
        │   Chromatic │  Visual regression + design review
        │   (TurboSnap)│
        └─────────────┘
```

### 1. Storybook 8 with Next.js framework

- **Framework**: `@storybook/nextjs` (Webpack-based, supports App Router)
- **Addons**:
  - `@storybook/addon-essentials` — docs, controls, actions, viewport
  - `@storybook/addon-interactions` — `play` functions for interaction tests
  - `@storybook/addon-a11y` — axe-core powered accessibility audits
- **a11y as CI gate**: `parameters.a11y.test = 'error'` in `.storybook/preview.ts` — violations fail the build

### 2. Vitest Portable Stories (DRY principle)

- **No duplicate tests**: Stories are the single source of truth for component rendering and behavior
- **Test runner**: `@storybook/test-runner` (based on Playwright) runs `play` functions in a real browser
- **CI integration**: `npm run test-storybook` runs all interaction + a11y tests headlessly
- **Alignment with existing Vitest**: The existing `vitest.config.ts` handles unit tests for utilities and API clients. Storybook tests run via the test-runner, not through Vitest directly, to avoid framework version conflicts (Vitest 1.x vs Storybook's Vitest addon requirements)

### 3. Chromatic with TurboSnap

- **Tool**: `chromaui/action@v1` in GitHub Actions
- **TurboSnap**: `onlyChanged: true` — only snapshots stories for changed components, reducing CI time and cost
- **exitZeroOnChanges**: `true` — visual diffs do not block PR merges (design review happens in Chromatic UI)
- **Token**: `secrets.CHROMATIC_PROJECT_TOKEN` (must be configured in GitHub)

## Components with Stories

| Component | Stories | Interactions Tested |
|-----------|---------|---------------------|
| DocumentUploader | idle, dragover, selected, error-size, error-type, dismiss | File upload, keyboard, error dismissal |
| DocumentViewer | default, glossary-open, last-page, first-page, navigation | Page nav, glossary toggle |
| GlossaryOverridePanel | default, revert | Revert button click |
| NavigationBar | default, active-upload, language-switch, mobile-menu | Lang switch, mobile toggle |
| SearchBar | idle, with-query, loading, submit, change-language, disabled | Submit, language select |
| SearchResults | with-sources, empty, retry | Retry button |
| DocumentComparison | side-by-side, inline, source-only, tab-switch, expand | Tab switch, expand modified |

## Sprint 3 a11y Task Satisfaction

The ClickUp task **"Accessibility audit (a11y) for frontend"** is satisfied continuously:
- Every story runs axe-core checks on every PR
- Violations fail CI (`test: 'error'`)
- No separate audit sprint needed — accessibility is tested on every component change

## Playwright E2E Remains Separate

End-to-end tests (ClickUp: "Write Playwright E2E tests") remain in their own CI job and test:
- Full page navigation flows
- Cross-page state (search → results → document viewer)
- Real API integration
- Matrix exchange flows (Sprint 3)

No overlap with Storybook — Playwright tests pages, Storybook tests components.

## Consequences

### Positive
- **Single source of truth**: Stories = docs + tests + a11y checks
- **Fast feedback**: Component issues caught before E2E
- **Design collaboration**: Chromatic enables async design review
- **Accessibility by default**: WCAG 2.1 AA checks on every PR

### Negative
- **Initial setup cost**: Storybook + Chromatic configuration time
- **Chromatic cost**: Visual testing consumes snapshot quota (mitigated by TurboSnap)
- **Test-runner dependency**: Requires a running Storybook instance in CI (slower than pure Vitest)

## Related ADRs
- ADR-005: Glossary terminology (GlossaryOverridePanel component)
- ADR-010: BAML LLM interface (search results component)

---

Co-Authored-By: AdaL <adal@sylph.ai>
