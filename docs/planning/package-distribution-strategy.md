# EvidenceEU — Package Distribution Strategy (Future Reference)

> Created: 2026-06-26
> Context: Startup growth planning, post-capstone

## Current State (Capstone)

No packages are published. The monorepo has two deployable applications:
- `frontend/` — Next.js app deployed to Cloudflare Pages
- `worker/` — Cloudflare Worker deployed via wrangler

Both are applications, not libraries. There is no shared code between them
that would warrant a published package.

## When to Publish Packages (Startup Growth Scenarios)

### Scenario 1: Component Library / Design System

**Trigger:** EvidenceEU builds a second frontend (e.g., admin dashboard, mobile app)
and needs to share UI components.

**Structure:**
```
packages/
  ui-components/     # Shared component library
    src/
    package.json     # name: "@evidence-eu/ui-components"
```

**Add to root package.json workspaces:**
```json
"workspaces": ["frontend", "worker", "packages/*"]
```

**Publishing options:**
- **GitHub Packages (private):** Free, integrated with GitHub Actions, scoped as `@evidence-eu/`
- **npm (public):** If open-sourcing the design system as marketing
- **Private npm registry:** If the startup has paying customers and needs access control

**Steps:**
1. `cd packages/ui-components && bun build`
2. Configure `publishConfig` in package.json:
   ```json
   "publishConfig": {
     "registry": "https://npm.pkg.github.com"
   }
   ```
3. Add `publish` task to turbo.json:
   ```json
   "publish": {
     "dependsOn": ["build"],
     "outputs": [],
     "cache": false
   }
   ```
4. `cd packages/ui-components && bun publish`

### Scenario 2: JavaScript/TypeScript SDK

**Trigger:** EvidenceEU opens its API to third-party developers (e.g., "Document
Intelligence API" for integration into other platforms).

**Structure:**
```
packages/
  sdk/              # API client SDK
    src/
    package.json    # name: "@evidence-eu/sdk"
```

**Publishing:** Public npm (open-core model per ADR-008). MIT-licensed.
The SDK is a thin client — it doesn't expose proprietary logic.

### Scenario 3: Open-Core Distribution

**Trigger:** EvidenceEU distributes its MIT-licensed core as an installable
package for self-hosting (community tier).

**Structure:**
```
packages/
  core/             # MIT-licensed core (RAG client, glossary utils, etc.)
  enterprise/       # Proprietary features (SSO, audit logs, etc.) — private registry
```

**Key constraint (ADR-008):** AGPL components (BabelDOC adapter) stay isolated
behind HTTP boundary. Only MIT code goes into the published `core` package.

## Recommended Registry: GitHub Packages

For a startup, GitHub Packages is the best starting point:

| Factor | GitHub Packages | npm (public) | Private registry |
|--------|----------------|-------------|-----------------|
| Cost | Free | Free (public) | $7/user/month |
| Auth | GitHub token | npm token | Custom |
| CI integration | Native (GitHub Actions) | Manual | Manual |
| Private packages | Yes | $7/user/month | Yes |
| Public packages | Yes | Yes | No |

## Turborepo Integration

When ready, add publishing to the Turborepo pipeline:

```json
// turbo.json addition
{
  "publish": {
    "dependsOn": ["^build"],
    "outputs": [],
    "cache": false,
    "inputs": ["package.json", "src/**"]
  }
}
```

```bash
# Publish all workspace packages
bun run turbo run publish

# Or publish a specific package
cd packages/sdk && bun publish
```

## Bun-Specific Notes

- `bun publish` is the command (not `npm publish`)
- Bun handles workspace dependency resolution automatically
- The `linker = "hoisted"` setting in root `bunfig.toml` works fine for published packages
- For private packages, add to `.npmrc`:
  ```
  @evidence-eu:registry=https://npm.pkg.github.com
  ```

## Decision Framework

```
Do we have shared code between apps?
├── No → Don't publish packages. Keep monorepo as-is.
└── Yes → Is it a library or an SDK?
    ├── Library (internal) → GitHub Packages (private), scoped @evidence-eu/
    └── SDK (external) → npm (public), MIT licensed
        └── Are we distributing the core itself?
            └── Yes → Open-core: MIT core (public npm) + AGPL/propr. (private)
```

## References

- [Turborepo: Publishing Libraries](https://turborepo.dev/docs/guides/publishing-libraries)
- [Bun: Configuring Workspaces](https://bun.com/docs/guides/install/workspaces)
- [GitHub Packages Documentation](https://docs.github.com/en/packages)
- [ADR-008: Licensing Strategy](docs/adr/ADR-008-licensing-strategy.md)
