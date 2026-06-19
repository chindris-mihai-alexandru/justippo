# ADR-008: Licensing Strategy — Open Core with AGPL Shield

**Date:** 2026-06-03
**Status:** Proposed — pending team discussion (Sprint 3)
**Deciders:** Mihai Chindriș, Karen Mariano, Ahmed Hassan, Akira Dheena
**Context source:** MikeOSS launch (May 2026), BabelDOC AGPL findings (ADR-006), market analysis

---

## Context

### The Market Signal: MikeOSS

In May 2026, Will Chen (ex-Latham & Watkins) launched [MikeOSS](https://github.com/willchen96/mike) — an open-source AGPL-3.0 alternative to Harvey ($5B valuation) and Legora. Results:
- 3,600+ GitHub stars, 1,100+ forks within weeks
- Feature parity with Harvey/Legora's core application layer
- Proved that closed-source legal AI chat wrappers are **not defensible technology**

Key quote from [Artificial Lawyer interview](https://www.artificiallawyer.com/2026/05/04/mike-the-open-source-legal-ai-platform-will-chen-interview/):
> "I think thin wrappers that do not provide sufficient value are under the threat of being replaced by equivalent services from MS, Anthropic, OpenAI etc who have an immense distribution advantage. Thick wrappers with a unique value proposition and high firm-wide utilisation will survive."

### EvidenceEU's Position

EvidenceEU is **not** a thin wrapper. It is a **vertical** document intelligence platform for a specific, underserved market (cross-border EU document users — migrants, legal professionals, HR departments). Our value resides in:

1. **Domain expertise** — multilingual OCR → layout-preserving translation → RAG across 27 EU legal systems
2. **Pipeline complexity** — OCR + translation + vector search + secure messaging is a thick stack, not a chat wrapper
3. **Network effects** — EU document format support across 27 countries requires community contributions at scale

### The BabelDOC Factor

Per ADR-006, BabelDOC (our translation engine) is AGPL-3.0. This was framed as a **blocker** for commercialization. However, if EvidenceEU itself adopts AGPL for its community edition, BabelDOC's license becomes **compatible** — no conflict. The blocker only applies to the commercial tier.

---

## Decision (Proposed)

Adopt an **Open Core** model with **AGPL-3.0 dual licensing**:

### Community Edition (AGPL-3.0, free)

| Included | Not Included |
|----------|-------------|
| Full document processing pipeline (OCR, extraction) | Multi-tenant hosted SaaS |
| pypdfium2 PDF helpers | Enterprise SSO / SAML |
| Basic RAG search | Advanced analytics dashboard |
| Translation engine integration (BabelDOC) | Priority EU document format packs |
| Matrix protocol secure messaging | SLA + priority support |
| Single-user self-hosted deployment | White-label / OEM embedding |
| CLI tools | Compliance certifications (ISO 27001) |

**AGPL protects against:** Competitors forking the code and offering it as SaaS without open-sourcing their modifications (Section 13 network-use clause).

**AGPL allows:** Law firms, HR departments, and individuals to self-host internally without any obligation (no "distribution" or "network interaction with third parties" trigger for internal use).

### Commercial Edition (proprietary license, paid)

| Tier | Target | Price Point | Includes |
|------|--------|-------------|----------|
| **Individual** | Migrants, freelancers | €9-29/month | Hosted SaaS, 3 languages |
| **Professional** | Small legal practices, HR consultants | €49-99/month | Hosted SaaS, all languages, priority support |
| **Enterprise** | Large firms, government agencies | €500-2000/month | Self-hosted commercial license, SSO, SLA, compliance |
| **White-label** | Legal tech platforms, HR SaaS | Revenue share / per-call | OEM embedding, custom branding |

---

## Why AGPL (Not MIT, Not Apache, Not Proprietary-Only)

| License | Pros | Cons | Verdict |
|---------|------|------|---------|
| **MIT / Apache-2.0** | Maximum adoption; no friction | Amazon/Google can take it and out-compete you with distribution | ❌ Too permissive for a startup |
| **Proprietary only** | Full control; no free-riders | No community contributions; limited adoption; Harvey/Legora model is under attack | ❌ Proven vulnerable (MikeOSS) |
| **AGPL-3.0 + commercial** | Community adoption; copyleft prevents SaaS free-riders; dual-license revenue | Some enterprises avoid AGPL on principle; requires CLA for contributors | ✅ **Best fit** |
| **BSL (Business Source License)** | Source-available; time-delayed open source | Confusing; not OSI-approved; community distrust | 🟡 Fallback if AGPL community is insufficient |

### Precedents for AGPL Open Core Success

- **MongoDB** (before SSPL): AGPL community + commercial license for embedding
- **Grafana**: AGPL-3.0 core + Grafana Enterprise (commercial)
- **Nextcloud**: AGPL-3.0 + enterprise subscriptions
- **Mattermost**: Open-source core + enterprise features (similar to our Matrix use case)
- **MikeOSS**: AGPL-3.0 (Will Chen is "considering switching to more permissive" — indicates AGPL may be too strict for *his* horizontal model, but is ideal for our vertical model)

---

## Impact on Existing Decisions

### ADR-006 (PDF extraction — BLOCKER section)

**Reframing:** The BabelDOC AGPL "blocker" is now scoped to the **commercial tier only**:
- Community edition: BabelDOC AGPL is compatible with our AGPL. No conflict. ✅
- Commercial edition: Needs either (a) BabelDOC commercial license (per issue #595), or (b) permissive alternative (Doclingo/BelinDoc eval in Sprint 2). ⚠️

### ADR-002 (Translation engine — BabelDOC)

**Update:** BabelDOC remains the correct choice for the community edition. The Sprint 2 evaluation of alternatives is now specifically for the *commercial tier*, reducing urgency from "blocker" to "important but not blocking capstone."

### GitHub Issue BabelDOC#595

**Status:** Keep open. A positive response gives us a commercial license path (cheapest option). A negative response means we need a different engine for the commercial tier only. Either way, the capstone and community edition are unaffected.

### ClickUp Task 869dj9x2u (Evaluate BabelDOC alternatives)

**Rename/update:** "Evaluate translation engines for commercial tier licensing + quality"
**Priority:** Medium (was High — downgraded because community edition is unblocked)

---

## Consequences

### Positive

- **Community contributions** for EU document formats across 27 countries — impossible for a 4-person team alone
- **Adoption flywheel** — free tier drives awareness → enterprise conversions
- **BabelDOC compatibility** — community edition has zero license friction
- **Competitive moat** — AGPL prevents SaaS free-riders; domain expertise prevents shallow forks
- **Investor-friendly** — dual-license model is well-understood by VCs (MongoDB, Grafana, GitLab precedents)

### Negative / Risks

- **Contributor License Agreement (CLA) required** — contributors must sign CLA granting us commercial relicensing rights. Adds friction.
- **Enterprise AGPL aversion** — some legal departments refuse any AGPL code on principle. Commercial license addresses this.
- **Code visibility** — competitors can see our algorithms. Mitigation: our moat is execution + domain expertise + community, not secret algorithms.
- **Forking risk** — someone could fork and compete. Mitigation: AGPL means they must also be AGPL (can't close-source it); we maintain the brand, community, and hosted service.

### Neutral

- **Capstone grading:** License choice has zero impact on rubric (confirmed with program requirements).
- **Sprint timeline:** No code changes needed. Decision can be finalized in Sprint 3 polish phase.

---

## Open Questions (For Team Discussion)

1. Are all team members comfortable with the codebase being publicly visible?
2. Should the frontend (Next.js/Flutter) be under the same AGPL, or a separate permissive license?
3. Do we want a CLA from day one, or defer until first external contributor?
4. Should we announce the open-source strategy in the Sprint 3 demo video?
5. Does Ahmed's Flutter frontend need any architectural changes to support self-hosted deployment?

---

## Timeline

| When | Action |
|------|--------|
| Sprint 2 | Evaluate translation engines for commercial tier (ClickUp 869dj9x2u) |
| Sprint 3 | Team discussion on this ADR (ClickUp 869dja24c) |
| Sprint 3 | If approved: add AGPL-3.0 LICENSE, draft CLA, update README |
| Post-capstone | Launch hosted SaaS (commercial tier) |
| Post-capstone | Open GitHub repo to public contributions |

---

## Addendum — 2026-06-04 (Post-Sprint 1 Research Findings)

### BabelDOC#595: Confirmed Closed — No Commercial License Possible

The BabelDOC maintainer (`@awwaawwa`) closed issue [funstory-ai/BabelDOC#595](https://github.com/funstory-ai/BabelDOC/issues/595) with:

> "BabelDOC cannot provide a commercial license. It can only be based on AGPL. Brief reason: BabelDOC was developed based on a large amount of existing AGPL-licensed code, such as pdf2zh and pdfminer."

**Impact:** The commercial tier cannot use BabelDOC regardless of willingness to pay. The community edition path (AGPL-compatible) is unaffected.

### DeepL API: Blocked for EvidenceEU's Core Use Case

DeepL Pro Terms §8.1.1(f) explicitly prohibits using the API in:

> "a similar product, service or API whose **primary purpose** is to provide services based on machine learning, **including but not limited to translations**"

EvidenceEU's primary purpose is document translation. DeepL API is legally unavailable for our commercial tier. This eliminates DeepL from both the capstone and post-graduation stacks.

**Note:** Cloudflare Workers AI (`m2m100-1.2b`) has no such restriction — it is a compute service, not a translation product ToS.

### BabelDOC Cannot Run in Pyodide (Cloudflare Python Worker)

BabelDOC requires PyTorch, DocLayout-YOLO (ONNX/CUDA), and disk I/O — none of which are available in the Pyodide WebAssembly sandbox used by Cloudflare Python Workers.

**Consequence for Sprint 2:** "BabelDOC wiring" is re-scoped:
- **Sprint 2 (capstone demo):** Use **Cloudflare Workers AI `@cf/meta/m2m100-1.2b`** for text-block translation. Free, Pyodide-compatible (HTTP call via `httpx`), supports EN/DE/FR. Translation quality is lower than BabelDOC but sufficient for an end-to-end demo.
- **Sprint 3 / Post-capstone:** BabelDOC as an external Docker sidecar called via HTTP from the Worker. This restores layout-preserving translation for the community edition.

### Updated Translation Engine Decision Matrix

| Tier | Engine | Reason |
|------|--------|--------|
| **Capstone demo (Sprint 2)** | CF Workers AI `m2m100-1.2b` | Free, in-stack, Pyodide-safe, EN/DE/FR |
| **Community edition (post-graduation)** | BabelDOC (external sidecar, AGPL) | Layout-preserving; AGPL compatible with our AGPL |
| **Commercial tier (post-graduation)** | Doclingo API or Argos Translate (MIT, self-hosted) | No AGPL/ToS restriction; Doclingo preserves layout via API |

### ADR-002 and ClickUp Task Update

- **ADR-002** ("BabelDOC is the translation engine"): Still valid for the community edition. The capstone uses m2m100 as a demo-tier bridge.
- **ClickUp 869dj9x2u** ("Evaluate BabelDOC alternatives"): Rename to "Evaluate translation engines for commercial tier" — **DONE** (this addendum is the deliverable). Close or move to Sprint 3 planning.

---

---

## Addendum — 2026-06-19: HTTP Boundary as AGPL Isolation Layer

### The BabelDOC Case

BabelDOC (AGPL-3.0) is called exclusively over HTTP from the EvidenceEU backend. It runs as a separate Docker container (sidecar) with its own process, memory space, and filesystem. The FastAPI application never imports BabelDOC as a Python module.

**Legal analysis:**
- The AGPL's copyleft applies to "derivative works" and "modified versions" — i.e., code that is linked, compiled, or imported together
- An HTTP API call between two independent programs does NOT create a derivative work under any interpretation of the AGPL (confirmed by FSF FAQ, SFLC guidance, and industry precedent: MongoDB, Grafana, Nextcloud all use this pattern)
- The key test: could the sidecar be replaced by any other HTTP service implementing the same contract? Yes → no coupling → no license propagation

**Enforcement in codebase:**
1. `backend/tests/unit/test_babeldoc_adapter.py` includes an AST check that verifies `babeldoc` is never imported in `app/services/` or `app/api/`
2. CI license check (`.github/workflows/license-check.yml`) flags copyleft licenses as warnings (not failures) with explicit documentation of why they're acceptable
3. ADR-012 documents the sidecar architecture and HTTP-only communication contract

### Unblock Conditions for Task 869dpa9u6

1. **#42 resolved**: Team confirms AGPL Open Core strategy
2. **Distribution answer**: Is BabelDOC distributed as part of EvidenceEU (bundled in Docker Compose) or sidecar-only (user pulls separately)? This determines whether we need AGPL notice in our LICENSE file.
3. **Karen's validation**: License CI check passes on the production dependency set

---

## Related

- [ADR-006](ADR-006-pdf-extraction-license.md) — PDF extraction license (BLOCKER reframed)
- [ADR-002](ADR-002-translation-babeldoc.md) — BabelDOC translation engine
- [ADR-012](ADR-012-babeldoc-sidecar-runtime.md) — BabelDOC sidecar runtime architecture
- ClickUp: [Team licensing discussion](https://app.clickup.com/t/869dja24c)
- ClickUp: [BabelDOC alternatives eval](https://app.clickup.com/t/869dj9x2u)
- ClickUp: [BabelDOC sidecar](https://app.clickup.com/t/869dpa9u5)
- ClickUp: [Licensing task](https://app.clickup.com/t/869dpa9u6)
- MikeOSS: [github.com/willchen96/mike](https://github.com/willchen96/mike) (AGPL-3.0 reference)
- BabelDOC upstream: [funstory-ai/BabelDOC#595](https://github.com/funstory-ai/BabelDOC/issues/595)
