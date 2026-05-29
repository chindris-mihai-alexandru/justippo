# ADR-006: PDF Extraction Library — License-Driven Choice

**Date:** 2026-05-29
**Status:** Proposed (pending BabelDOC transitive-dependency investigation — GitHub #41)
**Deciders:** Mihai Chindriș, team
**Context source:** Surfaced during collaboration talks with [Dan Browne](https://github.com/dbrowneup) (KnowledgeBase / Linus), who independently hit the same AGPL friction.

---

## Context

EvidenceEU currently depends on **PyMuPDF** (`pymupdf>=1.24.0`, in the `ocr` optional-dependency group) for PDF text extraction.

PyMuPDF is licensed under **AGPL-3.0-or-later**. The AGPL's network-use clause (Section 13) means that for a **network-served web application** — exactly what EvidenceEU is — the source-disclosure obligation extends to the *entire combined work*, not just modifications to PyMuPDF itself.

This was a non-issue while EvidenceEU was framed purely as a graded capstone. **It becomes a blocker now that the team intends to pursue EvidenceEU as a startup after submission** (commercial / potentially closed-source product, EU launch). Continuing to build on PyMuPDF accrues technical debt that is expensive to unwind later, because PDF extraction sits at the bottom of the document pipeline.

---

## Decision

Migrate away from PyMuPDF to a **permissively licensed** PDF extraction library, **pending one critical investigation** (GitHub #41):

1. **Investigate first:** Determine whether **BabelDOC** (our translation engine, ADR-002) *transitively* depends on PyMuPDF. If it does, swapping our direct dependency is necessary but insufficient — AGPL would still reach the product through BabelDOC.

2. **Primary target:** **`pypdfium2`** (Apache-2.0 / BSD-3-Clause) — an ABI-level binding to Google's PDFium. Fast, high-quality text extraction, liberally licensed. This is the path most license-conscious RAG stacks have adopted.

3. **Fallback for tables/layout:** `pdfplumber` (MIT) if richer table extraction is needed.

4. **Poppler / `pdf2image` posture:** `pdf2image` shells out to the Poppler CLI (GPLv2) as a *separate process* (arm's-length invocation, not linked). This is materially lower risk than a linked AGPL library, but should be documented and, ideally, made optional.

---

## Alternatives Considered

| Option | License | Verdict |
|--------|---------|---------|
| **Keep PyMuPDF** | AGPL-3.0 | ❌ Incompatible with a future commercial/closed product served over a network |
| **PyMuPDF commercial license** | Paid | ❌ Unjustifiable cost for a student team; only revisit if pypdfium2 quality proves inadequate |
| **`pypdfium2`** | Apache-2.0 / BSD-3 | ✅ **Chosen** — permissive, fast, strong extraction quality |
| **`pdfplumber`** | MIT | ✅ Fallback for table-heavy documents; pure-Python, slower at scale |
| **`pypdf`** | BSD | 🟡 Viable, permissive, but extraction quality below pypdfium2 for complex layouts |

---

## Consequences

- **Positive:** Clears the largest licensing obstacle to commercializing EvidenceEU. Keeps the future grant / closed-source path open.
- **Positive:** Aligns EvidenceEU with Dan's KnowledgeBase if he migrates too — a concrete, mutual contribution-back opportunity.
- **Negative / Risk:** If BabelDOC hard-depends on PyMuPDF, the translation-engine decision (ADR-002) must be revisited — a larger blast radius. The #41 investigation resolves this.
- **Neutral:** Minor API differences between PyMuPDF (`fitz`) and pypdfium2; isolated to `app/services/ocr_service.py`.

---

## Related

- [ADR-002](ADR-002-translation-babeldoc.md) — BabelDOC translation engine (potential transitive PyMuPDF source)
- GitHub Issue: #41 — Migration + BabelDOC investigation
- Backend dependency: `backend/pyproject.toml` (`ocr` group)
