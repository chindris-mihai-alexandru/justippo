# Frontend Conventions

Next.js / React / TypeScript / Tailwind CSS / Storybook

---

## Key Patterns

- **App Router** — `src/app/` with `page.tsx` and `layout.tsx` files
- **Components** in `src/components/{domain}/` — one directory per domain (document, search, exchange, compare, ui)
- **Stories co-located** with components — `*.stories.tsx` next to the component file
- **Tests in `__tests__/`** — per-component test directories
- **Types** in `src/types/index.ts`
- **Mocks** in `src/mocks/` — shared between tests and Storybook
- **CSS Modules** — `.module.css` files, not inline styles or styled-components

## Component Organization

```
src/components/{domain}/
├── ComponentName.tsx
├── ComponentName.module.css
├── ComponentName.stories.tsx
└── __tests__/
    └── ComponentName.test.tsx
```

## Testing

```bash
bun run test         # Vitest (unit)
npx playwright test  # Playwright (E2E) — npx required, Playwright doesn't support Bun
bun run storybook    # Storybook dev server
```

## Storybook

- Config in `.storybook/main.ts`
- Stories auto-discovered by `../src/**/*.stories.@(ts|tsx)`
- Addons: essentials, interactions, a11y
- Chromatic visual regression runs in CI
- No MDX configured — use pure TSX story files

## CSS Conventions

- **Design tokens** in `src/app/tokens.css` — CSS custom properties for colors, spacing, typography
- **Globals** in `src/app/globals.css` — reset, base styles
- **Component styles** in CSS Modules — scoped by default
- Tailwind is available but prefer CSS Modules for component-specific styles

## E2E Tests

- Specs in `tests/e2e/specs/`
- Page objects in `tests/e2e/pages/`
- Fixtures in `tests/e2e/fixtures/`
- Config in `playwright.config.ts`
