# ADR-013: Release Tagging Strategy

**Date:** 2026-06-26
**Status:** Accepted
**Decision Maker:** Mihai Chindriș (PO/Dev)

## Context

EvidenceEU had no formal release tagging strategy. The only tags were SRS document versions (`v1.3-srs`, `v1.4-srs`). With 407 commits across 3 sprints and the capstone deadline approaching, we need a structured approach to mark sprint boundaries and communicate changes.

Research: [OpenCode (AnomalyCo)](https://github.com/anomalyco/opencode/releases) uses semantic versioning with categorized GitHub releases. [SemVer 2.0.0](https://semver.org/) recommends pre-1.0 versions (`0.x.y`) for initial development.

## Decision

### Two Tag Types (Coexisting)

| Tag Type | Format | Purpose | Example |
|----------|--------|---------|---------|
| **Software release** | `v{MAJOR}.{MINOR}.{PATCH}` | Marks sprint/delivery milestones — the actual deployed software | `v0.1.0`, `v0.2.0` |
| **SRS document** | `v{MAJOR}.{MINOR}-srs` | Marks SRS document revisions — independent of software releases | `v1.4-srs` |

### Software Versioning (Pre-1.0)

EvidenceEU is a capstone project in active development. We use **pre-1.0 semantic versioning**:

- **`v0.x.0`** — Sprint releases (MINOR bump per sprint)
- **`v0.x.y`** — Hotfix/patch releases within a sprint (PATCH bump)
- **`v1.0.0`** — Final capstone submission (Jul 12, 2026)

### Sprint → Release Mapping

| Tag | Sprint | Date Range | Description |
|-----|--------|------------|-------------|
| `v0.1.0` | Sprint 1 | May 14 – May 30 | Infra & RAG foundation |
| `v0.2.0` | Sprint 2 | Jun 2 – Jun 24 | Translation & UI |
| `v0.3.0` | Sprint 3 | Jun 25 – Jul 12 | Matrix, Polish & Demo |

### GitHub Releases

Each software tag gets a GitHub Release with categorized notes (OpenCode pattern):

```markdown
## Core
### Features
- ...
### Bug Fixes
- ...

## Frontend
### Features
- ...

## Infrastructure
### Features
- ...
```

### Conventional Commits

The project already uses conventional commit prefixes (`feat`, `fix`, `chore`, `docs`, `ci`, `refactor`, `test`, `style`, `perf`, `build`). These map to release note categories:
- `feat` → Features
- `fix` → Bug Fixes
- `docs` → Documentation
- `chore`/`ci` → Infrastructure
- `refactor`/`test`/`style`/`perf` → Improvements

### Tag Creation Process

```bash
# Sprint release (at sprint end)
git tag -a v0.3.0 -m "Sprint 3 — Matrix, Polish & Demo"
git push origin v0.3.0

# Create GitHub release with notes
gh release create v0.3.0 --title "v0.3.0 — Sprint 3" --notes-file release-notes.md

# SRS document tag (independent of software releases)
git tag -a v1.5-srs -m "SRS v1.5 — ..."
git push origin v1.5-srs
```

### Why Not Automated Release Tooling?

For a 4-person capstone with 3 sprints, manual tagging is simpler and more reliable than setting up release-please, semantic-release, or changesets. The overhead of automation tooling + CI integration isn't justified for ≤5 total releases.

## Consequences

- Retroactive tags created for Sprint 1 (`v0.1.0`) and Sprint 2 (`v0.2.0`)
- GitHub Releases created with generated changelogs from conventional commits
- SRS tags (`v*-srs`) continue independently — no collision with semver tags
- Final capstone submission will be tagged `v1.0.0`
