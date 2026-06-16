# Use Case: Multilingual Document Intelligence for Cross-Border Europe

**Date:** 2026-05-10
**Team:** Mihai Chindriș, Karen Mariano, Ahmed Hassan, Akira Dheena
**Status:** DRAFT v3.0 — Strategic reframe: cross-border document intelligence first; healthcare as Phase 2 vertical
**Capstone Program:** Master of Science in Software Engineering, Quantic School of Business and Technology

---

## TL;DR

An AI-powered platform that helps cross-border document users — migrants, legal professionals, compliance officers, and HR departments — search, understand, and translate bureaucratic, legal, and administrative documents across EU languages with formatting preserved. Think "DeepL that doesn't break your tables" combined with a multilingual research assistant for public-sector and regulatory paperwork. The same core architecture (RAG + OCR + layout-preserving translation + secure exchange) naturally extends into healthcare as a Phase 2 vertical.

---

## 1. Problem Statement

### The Gap

Europe has 24 official languages and one of the world's most mobile populations — yet cross-border document handling remains a manual, error-prone, expensive nightmare. No existing tool solves the full stack:

1. **Bureaucratic paperwork overload:** Migrants, expats, and cross-border workers constantly face foreign-language forms — residency permits, tax declarations, social-security registrations, university applications. DeepL translates the words but destroys the layout, making filled forms unusable by authorities.

2. **Legal and compliance fragmentation:** EU regulations (GDPR, AI Act, MiCA, DORA) are published in 24 languages but not consistently synchronized. Compliance officers in multinational companies must compare versions across languages to detect divergence. Law firms handling cross-border contracts manually reconcile clauses in German, French, and English.

3. **HR documentation chaos:** Multinational HR departments receive CVs, certificates, contracts, and reference letters in languages their recruiters don't read. Current tools translate content but lose formatting — tables, signatures, and official stamps become garbled.

4. **Document translation destroys structure:** DeepL, Google Translate, and Smartcat handle text well but annihilate document layout. Tables break, columns overflow, signatures disappear, and official stamps lose positioning. For bureaucratic and legal documents where structure carries legal meaning, this is a critical failure. Karen experienced this firsthand with German administrative documents.

5. **No unified cross-border document intelligence:** The market is split between generic translators (DeepL, Google), legal-specific tools (Legora — English-first), and healthcare-specific tools (OpenEvidence — US-only). No platform combines multilingual search, layout-preserving translation, and secure cross-border exchange for the *general* cross-border document user.

### Who Feels This Pain

- **Primary:** Cross-border migrants and expats navigating foreign-language bureaucracy (residency, tax, healthcare registration, education)
- **Secondary:** Legal professionals and compliance officers reviewing EU regulations and cross-border contracts across languages
- **Tertiary:** HR departments at multinational companies processing foreign-language employee documentation
- **Phase 2 (post-capstone):** Healthcare professionals handling cross-border patient documents and EHDS compliance

---

## 2. Proposed Solution

### Core Product: "EvidenceEU" (working name)

An AI-powered platform with three pillars:

#### Pillar 1: Multilingual Document Search & Intelligence (RAG-powered)
- Search across EU public-sector documents, regulatory filings, and administrative guidelines in any EU language
- AI-generated answers with source citations from official EU publications and national registers
- Query in your language, get results from documents written in others
- Powered by Vectorize Hindsight for agent memory and learning across sessions (4-way hybrid search: semantic + BM25 + graph + temporal)

#### Pillar 2: Document Translation with Formatting Preservation
- Upload bureaucratic, legal, or HR documents (PDFs, scans, forms) in any EU language
- Get translated documents that preserve the original layout, tables, columns, signatures, and formatting
- OCR support for scanned documents (Mistral OCR + Tesseract fallback)
- Starting with BabelDOC (current best open-source document translator), with evaluation of emerging alternatives (Doclingo, BelinDoc, Delos Trad) for long-term production use

#### Pillar 3: Cross-Border Document Exchange & Intelligence
- Securely share and review translated documents across borders
- Structured data extraction from standardized forms (e.g., EU tax forms, social-security documents)
- Compliance tooling for cross-border regulatory alignment
- Matrix protocol for end-to-end encrypted, federated document exchange (TI-Messenger compatible for future healthcare integration)

### Phase 2 Expansion: Healthcare Vertical
- Extend the same multilingual document intelligence to European healthcare professionals
- Cross-border patient summary translation, clinical guideline search, EHDS document viewer
- Target: physicians handling foreign-language patient transfers, hospital IT departments preparing for EHDS
- The architecture already supports this — FHIR parsing and clinical guideline indexing move from "future" to "activated" with no structural changes

### Phase 3 Expansion: Legal & African Markets
- Legal: Cross-border contract analysis, regulatory filing translation, court document processing
- Africa: Adapt multilingual capabilities for French ↔ English ↔ Arabic ↔ Swahili medical and administrative documents

---

## 3. Market Validation

### Comparable Companies

| Company | Vertical | Valuation | Geography | Our Advantage |
|---------|----------|-----------|-----------|---------------|
| DeepL | Translation | ~$2B | Global | We preserve document formatting + domain expertise + RAG intelligence |
| Smartcat | Translation/LSP | ~$200M | Global | We combine translation + search + secure exchange in one platform |
| Legora | Legal AI | $5.5B | Global (English-first) | We handle cross-border multilingual legal docs with layout preservation |
| Harvey | Legal AI | $11B | Global (English-first) | We preserve document formatting across 24 EU languages |
| OpenEvidence | Medical AI | $12B | US only | Our architecture extends to healthcare (Phase 2) with no rebuild |
| Luminance | Legal AI | ~$500M | Global | We combine legal + administrative + translation in one platform |

### Regulatory Tailwinds

- **EU Digital Strategy:** The EU is pushing for cross-border digital public services (Single Digital Gateway) — creates forced demand for multilingual document handling
- **EHDS:** European Health Data Space (2027/2029 deadlines) — creates a future healthcare vertical for the same architecture
- **EU AI Act:** Classifies certain AI as "high-risk" — but general document translation and search are lower-risk categories, reducing compliance burden for Phase 1
- **GDPR:** European data sovereignty requirements mean US tools can't easily serve this market. Our local deployment option and Matrix protocol address this from day one.

### Market Size

- EU cross-border migrant population: ~40M people (residency, tax, healthcare paperwork)
- Document translation services market: $50B+ globally, $28.86B in 2026 growing to $36.35B by 2030
- Legal AI market in Europe: rapidly growing, driven by EU AI Act compliance needs
- EU healthcare market: ~€1.5T/year (Phase 2 vertical)

---

## 4. Technical Architecture (MVP)

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (Web App)                     │
│  - Document search interface                             │
│  - Document upload & translated document viewer          │
│  - Cross-border document exchange viewer                 │
│                                                          │
├─────────────────────────────────────────────────────────┤
│                    API Gateway (FastAPI)                  │
│  - SSE streaming for real-time results                   │
│  - Authentication & GDPR compliance layer                │
│                                                          │
├──────────────┬──────────────┬───────────────────────────┤
│  RAG Engine  │  Translation │  Document Processing      │
│  + Hindsight │  Engine      │  Pipeline                  │
│  Memory      │              │                            │
│  - European  │  - LLM-based │  - OCR (Mistral/Tesseract)│
│    public    │    document  │  - Layout analysis         │
│    document  │    translation│  - Format reconstruction  │
│    indexing  │  - Terminology│  - Structured data        │
│  - Semantic  │    management│    extraction (Phase 2:   │
│    search    │  - EU        │    FHIR parsing)          │
│  - 4-way     │    languages │                            │
│    hybrid    │              │                            │
│    retrieval │              │                            │
├──────────────┴──────────────┴───────────────────────────┤
│        Matrix Protocol (Secure Communication Layer)      │
│  - End-to-end encrypted messaging between services       │
│  - TI-Messenger compatible (gematik-approved for DE)     │
│  - Federated architecture for cross-border data exchange │
│  - Audit trail & compliance logging                      │
├─────────────────────────────────────────────────────────┤
│              Vector DB + Document Store                   │
│  - European public document corpus                       │
│  - Translation memory & terminology databases            │
│  - Phase 2: FHIR-compliant patient data structures       │
└─────────────────────────────────────────────────────────┘
```

### Tech Stack (Proposed)

- **Backend:** Python (FastAPI) with SSE streaming
- **Frontend:** React/Next.js (or Flutter for cross-platform — leveraging Ahmed's expertise)
- **RAG:** Vectorize Hindsight for agent memory + vector DB (hybrid search)
- **LLMs:** Local models preferred for GDPR (Llama via on-premise deployment), with commercial APIs as fallback; proxied through Cloudflare AI Gateway for caching, rate-limiting, and cost control
- **OCR:** Mistral OCR + Tesseract as fallback
- **Translation:** LLM-based translation with domain terminology management
- **Document Processing:** BabelDOC as starting point, with evaluation path to custom or alternative solutions
- **Secure Communication:** Matrix protocol (TI-Messenger compatible) — E2EE messaging between services; gematik-approved for German healthcare (Telematikinfrastruktur); federated architecture enables cross-border data exchange without central data broker
- **Infrastructure (Cloudflare-native):**
  - **Cloudflare Pages** — frontend hosting with global CDN
  - **Cloudflare Workers** — edge API routing, serverless compute for lightweight transformations
  - **Cloudflare AI Gateway** — LLM proxy, caching, and cost optimization layer
  - **Cloudflare Vectorize** — vector database for semantic search
  - **Cloudflare D1** — metadata and user data storage
  - **Cloudflare for Students** — free Workers Paid tier for 12 months (cloudflare.com/students)
- **CI/CD:** GitHub Actions (required by capstone rubric)
- **Task Board:** Trello or GitHub Projects (required by capstone rubric)

---

## 5. Capstone Scope & Requirements Alignment

### Capstone Handbook Requirements Checklist

| Requirement | How We Address It |
|-------------|-------------------|
| GitHub repository with documented code | Main project repo, shared with `quantic-grader` |
| Deployed web application | Cloudflare Pages (frontend) + Workers (API) — free tier via Students program |
| Agile task board (Trello/Scrum Board) | Trello board with product backlog, sprint backlogs |
| Design and testing document | Architecture decisions, patterns, deployment options, all testing documented |
| CI/CD tools | GitHub Actions for automated testing and deployment |
| At least 3 sprints | Planned: 3 formal sprints (see below) |
| 15-20 min recorded demo | All 4 members present on camera with government ID, screen share of deployed app |
| Sprint review recordings | Demo recording at end of each sprint for Product Owner |

### What We Will Deliver (MVP)

1. **Working RAG search engine** over a curated set of EU public documents and regulatory guidelines (at least 3 languages: English, German, French)
2. **Document translation with formatting preservation** for bureaucratic and legal documents (PDF → translated PDF with preserved layout)
3. **Basic cross-border document viewer** demonstrating secure document exchange and review
4. **Web interface** with SSE streaming for real-time search results
5. **Design and testing document** (architecture decisions, patterns used, testing methodology)
6. **Deployed application** on Cloudflare Pages + Workers (free via Students program)
7. **Comprehensive automated test suite**

### What We Will NOT Build in Capstone

- Full 24-language support (start with 3, prove the architecture works)
- Healthcare vertical features (Phase 2 — architecture supports it, but out of capstone scope)
- Production EHDS certification
- Mobile apps (unless time permits — Ahmed's Flutter expertise could accelerate this)
- Full records migration/interoperability layer

### Sprint Plan (3 Sprints — Aligned with Capstone Requirements)

| Sprint | Period | Focus | Demo Deliverable |
|--------|--------|-------|------------------|
| **Sprint 1** | May 18 – Jun 14 | Cloudflare infrastructure setup, RAG pipeline, data collection, EU public document indexing | Working RAG search with 1 language |
| **Sprint 2** | Jun 15 – Jun 28 | Document translation pipeline, formatting preservation, web frontend, SSE streaming, Cloudflare integration | End-to-end demo: search + translate + deploy |
| **Sprint 3** | Jun 29 – Jul 12 | Cross-border document viewer, Matrix protocol integration, testing, documentation, final polish | Complete deployed application |

### Roles & Responsibilities

| Role | Member | Responsibilities |
|------|--------|-----------------|
| **Product Owner** | Mihai | Product vision, user stories, sprint priorities, stakeholder communication |
| **Scrum Master** | Akira | Sprint facilitation, blocker removal, process improvement, QA coordination |
| **Developer** | Mihai | RAG engine, backend architecture, Cloudflare infrastructure, CI/CD, Vectorize integration |
| **Developer** | Karen | Document translation pipeline, OCR/formatting preservation, UX design, German language testing |
| **Developer** | Ahmed | Frontend development (React or Flutter), Cloudflare Pages/Workers, API integration, deployment |
| **Developer** | Akira | Testing framework, documentation, design & testing document, research support |

---

## 6. Competitive Advantages

1. **Europe-native:** Built for European multilingual fragmentation from day one — not a translation layer bolted onto an English product
2. **Document intelligence-first:** Translation + formatting preservation + search = unique capability no competitor combines
3. **Immediate addressable market:** Cross-border migrants, legal professionals, and HR departments exist now and feel the pain now — no 12-18 month enterprise sales cycles
4. **Open regulatory window:** EU Digital Strategy and Single Digital Gateway create forced demand for cross-border document handling
5. **No incumbent in general cross-border docs:** DeepL does translation but no search or exchange; Legora/Harvey are English-first legal tools; no one serves the general cross-border document user
6. **Local deployment option:** Addresses GDPR-sensitive markets (especially Germany) with on-premise LLM support
7. **Agent memory:** Vectorize Hindsight enables the system to learn and improve from interactions over time
8. **Healthcare-ready comms:** Matrix protocol (TI-Messenger) is already certified by gematik for the German Telematikinfrastruktur — healthcare vertical becomes a configuration change, not a rebuild
9. **Expansion-ready:** Same core tech applies to healthcare (Phase 2), legal (Phase 3), and African markets (Phase 3)
10. **Cloudflare-native infrastructure:** Edge deployment via Cloudflare Pages + Workers means global latency, automatic scaling, and zero server management — plus free tier for students

---

## 7. Risks & Mitigations

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Scope creep (too many features) | High | High | Ruthless MVP scoping — 3 languages, document intelligence only, no healthcare features in capstone |
| Translation quality for domain-specific terms | Medium | Medium | Start with general bureaucratic/legal language (lower bar than clinical); iterate with user feedback; terminology management via Hindsight memory |
| GDPR compliance complexity | Medium | Medium | Use synthetic/public data for capstone, local LLM deployment option, Cloudflare's GDPR-compliant edge infrastructure |
| Limited access to European public documents | Low | Medium | EU publications are openly available; start with EUR-Lex, national registers, and openly published guidelines |
| Team coordination across time zones | Low | Medium | Weekly sync + async collaboration tools (tldraw, Slack) |
| BabelDOC limitations long-term | Medium | Low | Evaluate alternatives during Sprint 2; modular architecture allows swapping |
| Cloudflare Students eligibility (non-US) | Medium | Low | Cloudflare free tier still generous; fallback to Render/Railway if Students program unavailable |

---

## 8. Advisory Network & External Resources

| Contact | Organization | How They Can Help | Relationship |
|---------|-------------|-------------------|-------------|
| **Chris Latimer** | Vectorize (Hindsight) | RAG pipeline architecture, agent memory setup, hybrid search implementation | Mihai's 1st-degree LinkedIn connection; previously invited Mihai to contribute to Hindsight repo |
| **Maria Sukhareva** | AI Realist (independent researcher) | Applied AI research guidance, no-hype technical assessment, NLP expertise, German market insights | Mihai's 1st-degree LinkedIn connection; AI researcher based in Nuremberg, Germany |
| **Legora team** | Legora ($5.5B legal AI) | Phase 2/3 legal vertical guidance; Legal AI Scholars Program for academic institutions | Potential outreach via their academic program (legora.com/academic) |
| **Dr. Robert Steele** | Quantic Faculty | Capstone guidance, academic requirements, project scoping | Faculty advisor |

### Research Component

This project has a genuine research dimension:
- **Multilingual document RAG:** How to build retrieval systems that work across languages with domain-specific terminology
- **Document layout preservation in translation:** An unsolved problem at the intersection of OCR, NLP, and layout analysis
- **Cross-border secure document exchange:** Practical implementation of federated, E2EE document sharing via Matrix protocol
- **EHDS interoperability (Phase 2):** Practical implementation challenges of the new EU regulation for healthcare data
- Maria Sukhareva's applied AI expertise and research network can provide iterative guidance on these aspects

---

## 9. Post-Capstone Vision

**Year 1:** Launch MVP for cross-border document users and EU public-sector applications. Apply for startup grants (Cloudflare for Startups, Microsoft Founders Hub, AWS Activate). Target 5,000 active users (migrants, legal professionals, HR departments). Build healthcare partnerships for Phase 2.

**Year 2:** Expand into healthcare as a vertical (Phase 2) — activate FHIR parsing, clinical guideline indexing, and EHDS compliance features already built into the architecture. Apply for EHDS compliance certification. Raise seed round. Target 15,000 users across document intelligence + healthcare.

**Year 3:** Enter legal vertical (full Legora-style cross-border legal AI) and African market leveraging multilingual infrastructure. Partner with health ministries, legal publishers, and international organizations.

---

## 10. Previously Discussed Alternative: Odoo AI Integration

During the team meeting on May 6, 2026, Ahmed proposed an AI-powered business intelligence module for Odoo as an alternative direction. The team evaluated both options and selected the EvidenceEU direction (cross-border document intelligence) for the following reasons:

- **Faster time-to-validation:** Cross-border document users feel pain today and can be reached without enterprise sales cycles
- **Research depth:** Multilingual RAG + layout preservation + secure exchange offer stronger academic research dimensions for the capstone
- **Technical ambition:** The architecture (FastAPI, Hindsight, BabelDOC, Matrix, Cloudflare) demonstrates a broader range of AI engineering techniques
- **Future optionality:** The same architecture extends to healthcare, legal, and African markets without rebuilding

The Odoo concept was evaluated and rejected during Sprint 1 planning — the team confirmed the cross-border document use case is stronger for the capstone.

---

## 11. Domain & Branding (To Be Decided)

- **Working name:** EvidenceEU
- **Domain status:** `evidence.eu` is **taken** (confirmed via .eu registrar lookup)
- **Top contenders:**
  - `docuflow.eu` — evokes document processing and cross-border flow
  - `crosslingo.eu` — emphasizes multilingual crossing
  - `paperbridge.eu` — bureaucratic paperwork + cross-border bridge
- **Other alternatives:** `evidenceai.eu`, `euevidence.eu`, `healthbridge.eu` (reserved for Phase 2 healthcare branding)
- **Note:** A company website is not required for the capstone, but would strengthen any post-capstone startup grant applications. Domain decision deferred.

---

## 12. Video & Presentation

For the capstone, a **15-20 minute recorded demo** is required with:
- All team members present and visible on camera
- Government-issued ID shown to camera
- Screen share of the deployed, working application
- Demonstration of all functional capabilities

Additionally, a NotebookLM-generated video overview of this use case document can be created to share with the team asynchronously. For the team decision meeting, the **Explainer** format with **Whiteboard** visual style is recommended.

---

## 13. Resources & References

- [OpenEvidence](https://www.openevidence.com/) — US clinical AI benchmark ($12B valuation)
- [Harvey AI](https://www.harvey.ai/) — Legal AI benchmark ($11B valuation)
- [Legora](https://legora.com/) — Legal AI platform ($5.5B valuation, Swedish/YC-backed)
- [DeepL](https://www.deepl.com/) — Translation benchmark (~$2B valuation)
- [Smartcat](https://www.smartcat.com/) — Translation management platform
- [EHDS Regulation](https://health.ec.europa.eu/ehealth-digital-health-and-care/european-health-data-space-regulation-ehds_en) — EU cross-border health data mandate
- [BabelDOC](https://github.com/funstory-ai/BabelDOC) — Open source document translator
- [Vectorize Hindsight](https://github.com/vectorize-io/hindsight) — Agent memory system (open source)
- [BAML / AI That Works](https://boundaryml.com/podcast/2026-04-07-sse-streaming) — SSE streaming architecture reference
- [Cloudflare for Students](https://www.cloudflare.com/students/) — Free developer platform for students
- [Capstone Handbook](https://quantic.edu) — MSSE Capstone requirements and rubric
- [AI Realist (Maria Sukhareva)](https://msukhareva.substack.com/) — Applied AI research newsletter

---

*This document is a living draft. Version 3.0 reflects the strategic reframe to cross-border document intelligence as the primary market, with healthcare as a Phase 2 vertical.*
