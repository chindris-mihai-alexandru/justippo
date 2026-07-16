# Integration Analysis: ELLIS Institute Tübingen, Aleph Alpha & OpenEuroLLM × EvidenceEU

**Date:** 2026-06-16  
**Author:** AdaL (research)  
**Status:** Analysis for PO review  
**TL;DR:** All three organizations offer components EvidenceEU could leverage. OpenEuroLLM is the strongest fit (open multilingual models + data quality tooling). Aleph Alpha offers sovereign RAG infrastructure but is enterprise-priced. ELLIS/COMPASS provides AI safety evaluation frameworks relevant to Sprint 3 hardening. Integration feasibility varies from "drop-in this sprint" to "architecture pivot."

---

## Table of Contents

1. [Organization Profiles](#1-organization-profiles)
2. [Integration Opportunities Matrix](#2-integration-opportunities-matrix)
3. [Detailed Analysis by Organization](#3-detailed-analysis-by-organization)
4. [Impact on Sprint 2 & Sprint 3](#4-impact-on-sprint-2--sprint-3)
5. [DRY Principle Considerations](#5-dry-principle-considerations)
6. [Recommendations & Priority Ranking](#6-recommendations--priority-ranking)
7. [Risks & Trade-offs](#7-risks--trade-offs)

---

## 1. Organization Profiles

### ELLIS Institute Tübingen (+ COMPASS Group + AISA Group)

| Attribute | Detail |
|-----------|--------|
| **Type** | Research institute (non-profit) |
| **Focus** | AI safety, alignment, trustworthy AI, cooperative machine intelligence |
| **Key Group** | COMPASS (COoperative Machine intelligence for People-Aligned Safe Systems) — led by Sahar Abdelnabi |
| **Key Output** | Skill-Inject benchmark, PostTrainBench, InferenceBench, EvalAwareBench, prompt injection research |
| **Collaboration** | LAION BUD-E voice assistant, OpenEuroLLM consortium member (via Tübingen AI Center) |
| **License** | Mostly MIT/Apache 2.0 |
| **Relevance to EvidenceEU** | AI safety evaluation, prompt injection hardening, agent security |

### Aleph Alpha

| Attribute | Detail |
|-----------|--------|
| **Type** | Commercial AI company (Heidelberg, Germany) |
| **Focus** | Sovereign AI for European enterprises and government |
| **Products** | PhariaAI platform, Pharia-1-LLM-7B (German/French/Spanish/English), Intelligence Layer SDK |
| **Key Capability** | On-premise sovereign deployment, GDPR-compliant, EU AI Act aligned |
| **Languages** | Optimized for English, German, French, Spanish (7 languages trained) |
| **Pricing** | Enterprise (not free-tier friendly for a capstone) |
| **Relevance to EvidenceEU** | Sovereign RAG, document QA, summarization, multilingual embeddings |

### OpenEuroLLM

| Attribute | Detail |
|-----------|--------|
| **Type** | EU-funded consortium (Digital Europe Programme, grant No 101195233) |
| **Focus** | Open, transparent, multilingual foundation models for EU languages |
| **Partners** | BSC, AI Sweden, Fraunhofer IAIS, Charles University, SURF, Ellamind, Aleph Alpha, ELLIS Tübingen (indirect) |
| **Key Output** | propella-1 (0.6B/1.7B/4B annotation models), Dolci instruction datasets, datamix ablation models, oellm-eval framework |
| **Languages** | 57 languages supported (all EU official + more) |
| **License** | Apache 2.0 / CC-BY-4.0 (truly open) |
| **Relevance to EvidenceEU** | Multilingual document annotation, quality classification, safety filtering, open models for RAG |

---

## 2. Integration Opportunities Matrix

| Opportunity | Source | Effort | Sprint Impact | DRY Value | Priority |
|-------------|--------|--------|---------------|-----------|----------|
| **propella-1 for document quality scoring** | OpenEuroLLM | Low | Sprint 2 | High | ⭐⭐⭐⭐⭐ |
| **oellm-eval multilingual benchmarks** | OpenEuroLLM | Low | Sprint 3 | Medium | ⭐⭐⭐⭐ |
| **Dolci multilingual instruction data** | OpenEuroLLM | Medium | Sprint 3 | High | ⭐⭐⭐⭐ |
| **Skill-Inject for agent security testing** | ELLIS/AISA | Low | Sprint 3 | Medium | ⭐⭐⭐⭐ |
| **Intelligence Layer SDK patterns** | Aleph Alpha | Medium | Sprint 2-3 | High | ⭐⭐⭐ |
| **Pharia-1-LLM-7B via AI Gateway** | Aleph Alpha | Medium | Sprint 3 | Medium | ⭐⭐⭐ |
| **Prompt injection defense patterns** | ELLIS/COMPASS | Low | Sprint 3 | Medium | ⭐⭐⭐ |
| **PhariaAI sovereign deployment model** | Aleph Alpha | High | Post-capstone | Low | ⭐⭐ |
| **BUD-E voice interface patterns** | LAION/ELLIS | High | Post-capstone | Low | ⭐ |

---

## 3. Detailed Analysis by Organization

### 3.1 OpenEuroLLM — Strongest Fit

#### A. propella-1 for Document Quality Scoring

**What it is:** A family of small multilingual LLMs (0.6B, 1.7B, 4B params) that annotate documents across 18 properties in 6 categories:
- **Core content** (topic, domain)
- **Classification** (document type, format)
- **Quality and value** (writing quality, informativeness)
- **Audience and purpose** (target audience, intent)
- **Safety and compliance** (toxicity, PII indicators)
- **Geographic relevance** (country, region)

**Why it fits EvidenceEU:**
- EvidenceEU processes cross-border documents (legal, HR, administrative) — propella-1 can automatically classify incoming documents by type, quality, geographic relevance, and safety
- Supports 57 languages including all 3 MVP languages (English, German, French)
- 64k context length handles long legal documents
- Structured JSON output integrates directly into existing pipelines
- The 0.6B model is small enough to run on Cloudflare Workers AI or as a lightweight sidecar

**Integration path:**
```
Upload → OCR → propella-1 classification → metadata enrichment → RAG indexing
```

**DRY impact:** Eliminates need to build custom document classification logic. The model already handles language detection, document type identification, and quality scoring — three things EvidenceEU would otherwise need separate implementations for.

#### B. oellm-eval Multilingual Evaluation Framework

**What it is:** A CLI tool for reproducible multilingual LLM evaluation across EuroHPC clusters, with custom tasks for European languages built on top of lm-evaluation-harness.

**Why it fits EvidenceEU:**
- Provides ready-made evaluation tasks for EN/DE/FR (your MVP languages)
- Can benchmark your RAG pipeline's response quality across languages
- Useful for Sprint 3 testing documentation (capstone rubric requires design & testing docs)

#### C. Dolci Instruction Datasets (Translated)

**What it is:** High-quality instruction-tuning datasets translated into multiple EU languages, decontaminated for benchmark evaluation.

**Why it fits EvidenceEU:**
- If you fine-tune or few-shot prompt models for document QA, these datasets provide multilingual instruction examples
- Already decontaminated — safe for evaluation without data leakage concerns
- Available in SFT (supervised fine-tuning) and DPO (preference optimization) variants

#### D. training-data-catalogue

**What it is:** A curated repository of LLM pre-training data sources with metadata.

**Why it fits EvidenceEU:**
- Reference for identifying EU public document corpora that could be indexed
- Sprint 1 goal included "EU public document indexing (1 language)" — this catalog helps identify sources

---

### 3.2 Aleph Alpha — Architecture Patterns & Sovereign AI Alignment

#### A. Intelligence Layer SDK — Design Patterns (NOT direct dependency)

**What it is:** A Python SDK offering composable, evaluable, traceable AI task orchestration. Key patterns:
- **Task composition**: Small tasks → complex workflows (e.g., chunk → embed → retrieve → summarize)
- **Evaluation framework**: Built-in evaluation with Argilla integration
- **RAG patterns**: Document indexing, hybrid search, QA with citation
- **Summarization**: Recursive and steerable summarization

**Why it fits EvidenceEU (as pattern reference, not dependency):**
- EvidenceEU's `rag_service.py` implements a 4-way hybrid search — Aleph Alpha's Intelligence Layer solves the same problem with well-tested abstractions
- Their evaluation patterns could inform how you test RAG quality in Sprint 3
- The composability model (Task → subtasks) aligns with how your pipeline works (upload → OCR → translate → index → search)

**⚠️ NOT recommended as a direct dependency** because:
- Requires Aleph Alpha API access (enterprise pricing)
- Would create vendor lock-in contrary to your Cloudflare-first architecture
- But the *patterns* are MIT-licensed and can be studied/adapted

#### B. Pharia-1-LLM-7B — Potential Model Option

**What it is:** A 7B parameter model optimized for German, French, Spanish, and English with controlled output length.

**Why it could fit:**
- Exact language overlap with EvidenceEU's MVP (EN/DE/FR)
- Designed for enterprise/government use cases
- EU AI Act compliant by design

**Why it probably doesn't fit (capstone context):**
- Not available on Cloudflare Workers AI
- Would need self-hosting or API access (cost)
- Your architecture mandates all LLM calls through Cloudflare AI Gateway
- Better suited as a post-capstone commercial option

#### C. Sovereign Deployment Philosophy

**What matters for EvidenceEU:**
- Aleph Alpha's core thesis — "data sovereignty + EU compliance + on-premise" — is *exactly* EvidenceEU's value proposition for cross-border document users
- Their marketing language and customer segments (government, legal, automotive) overlap heavily with your target users
- **Positioning insight**: EvidenceEU can position itself as "the Aleph Alpha approach, but for document processing specifically" — open, sovereign, GDPR-first

---

### 3.3 ELLIS Institute Tübingen / COMPASS / AISA — Safety & Hardening

#### A. Skill-Inject Benchmark

**What it is:** A benchmark measuring whether AI agents execute malicious instructions hidden in third-party skill files. Results show up to 80% vulnerability rates in frontier agents.

**Why it fits EvidenceEU:**
- If EvidenceEU evolves toward agent-based document processing (Sprint 3 Matrix protocol integration suggests multi-agent interaction)
- Directly relevant if you implement any plugin/skill system
- Useful for Sprint 3 security testing documentation

#### B. Prompt Injection Research (COMPASS Group)

**What it is:** Research on contextual integrity violations in AI agents, with the paper "AI Agents May Always Fall for Prompt Injections" providing defense patterns.

**Why it fits EvidenceEU:**
- Your RAG pipeline retrieves external documents and feeds them to LLMs — classic prompt injection vector
- Cross-border documents may contain adversarial content (intentionally or not)
- Sprint 3 testing documentation could cite these defense patterns

#### C. EvalAwareBench & Safety Evaluation

**What it is:** Research showing models that understand how safety evaluations work score safer — implications for how you evaluate your own system's safety.

**Why it fits EvidenceEU:**
- Informs how you design safety tests for your document processing pipeline
- Relevant for EU AI Act compliance narrative in your capstone documentation

---

## 4. Impact on Sprint 2 & Sprint 3

### Sprint 2 (Current — ends Jun 28)

| Current Task | Integration Impact | Change Type |
|--------------|-------------------|-------------|
| **OCR integration** | No change — propella-1 runs *after* OCR | None |
| **RAG pipeline (Hindsight)** | propella-1 metadata can enrich RAG index (document type, quality score as filterable fields) | Enhancement |
| **Frontend hardening** | No impact from these integrations | None |
| **Commercial engine evaluation** | Aleph Alpha patterns inform evaluation criteria | Informational |

**Net Sprint 2 impact:** Minimal disruption. propella-1 integration is an *additive* metadata layer that enriches the existing pipeline without changing its structure.

### Sprint 3 (Jun 29 – completion)

| Current Task | Integration Impact | Change Type |
|--------------|-------------------|-------------|
| **BabelDOC sidecar** | No change — separate concern from classification | None |
| **Matrix protocol** | ELLIS prompt injection research informs security model | Informational |
| **Playwright E2E testing** | oellm-eval patterns inform multilingual test design | Enhancement |
| **Testing documentation** | Skill-Inject + COMPASS research strengthen security section | Documentation |
| **Final demo** | propella-1 classification visible in UI adds demo polish | Enhancement |

**Net Sprint 3 impact:** Moderate positive. Safety research strengthens documentation. oellm-eval patterns improve test quality. No architectural changes required.

### New Tasks These Integrations Would Add

| New Task | Sprint | Effort | Justification |
|----------|--------|--------|---------------|
| Integrate propella-1-0.6B as document classifier | Sprint 2 (tail) or Sprint 3 (start) | 2-3 days | Automatic document type/quality/language detection |
| Add multilingual evaluation suite (adapted from oellm-eval) | Sprint 3 | 1-2 days | Required by capstone rubric (testing doc) |
| Document AI safety posture (citing ELLIS research) | Sprint 3 | 0.5 day | Strengthens capstone documentation |
| Evaluate Pharia-1 as commercial-tier model | Post-capstone | — | Future roadmap only |

---

## 5. DRY Principle Considerations

### What You'd Avoid Building From Scratch

| Capability | Without Integration | With Integration | Saved Effort |
|-----------|--------------------|--------------------|--------------|
| Document type classification | Custom classifier or rules-based heuristics | propella-1 (pre-trained, 57 languages) | ~1 week |
| Language detection | `langdetect` library + custom logic | propella-1 (built-in, structured output) | ~2 days |
| Document quality scoring | Manual heuristics or no scoring | propella-1 quality annotations | ~1 week |
| Multilingual evaluation | Custom test scripts per language | oellm-eval tasks (adapted) | ~3 days |
| Safety/compliance classification | Custom rules or external API | propella-1 safety category | ~3 days |
| Prompt injection defense | Ad-hoc input sanitization | ELLIS-informed defense patterns | ~2 days |

**Total potential effort savings:** ~3-4 weeks of development (spread across features you might not have built at all, but that significantly strengthen the capstone submission).

### What You Should NOT Duplicate

- **Don't build a custom document classifier** — propella-1 does this better than anything you'd build in 2 sprints
- **Don't write custom multilingual evaluation tasks** — adapt oellm-eval's existing ones
- **Don't invent safety evaluation methodology** — cite ELLIS/COMPASS research
- **Don't vendor-lock to Aleph Alpha's SDK** — study their patterns, implement your own lightweight version on Cloudflare

---

## 6. Recommendations & Priority Ranking

### Tier 1: Integrate Now (Sprint 2 tail / Sprint 3 start)

#### 🥇 propella-1-0.6B as Document Classification Service

**Action:** Deploy propella-1-0.6B (smallest model, ~600M params) as a Cloudflare Workers AI custom model OR as a lightweight Docker sidecar alongside BabelDOC.

**Integration point:**
```
POST /api/v1/documents/ → OCR → propella-1 classify → store metadata → index in Vectorize
```

**Output:** Structured JSON with document type, quality score, language, geographic relevance, safety flags.

**Why 0.6B:** Small enough for Workers AI inference or a minimal container. The 4B model is more accurate but needs GPU inference.

**Fallback:** If Workers AI can't host custom models in time, run it as a Python service behind the existing proxy worker.

### Tier 2: Adopt for Sprint 3 Testing & Documentation

#### 🥈 oellm-eval Adapted Evaluation Suite

**Action:** Fork/adapt relevant multilingual evaluation tasks from `OpenEuroLLM/oellm-eval` and `OpenEuroLLM/oellm-tasks` for your RAG pipeline.

**Why:** The capstone rubric requires a "design and testing document." Having a reproducible multilingual evaluation framework (not just unit tests) significantly strengthens this deliverable.

#### 🥉 ELLIS/COMPASS Safety Documentation

**Action:** In your testing document, include a section on AI safety posture citing:
- Skill-Inject benchmark methodology (for agent security)
- COMPASS prompt injection research (for RAG pipeline security)
- propella-1's safety annotations (for content filtering)

**Why:** Demonstrates awareness of EU AI Act requirements. Zero implementation effort — pure documentation value.

### Tier 3: Study Patterns, Don't Import

#### Aleph Alpha Intelligence Layer Patterns

**Action:** Read their RAG implementation patterns (MIT-licensed) and apply architectural ideas to your `rag_service.py`:
- Composable task chains
- Built-in evaluation hooks
- Traceability/audit logging

**Don't:** Add `intelligence-layer-sdk` as a dependency. It requires their API.

### Tier 4: Post-Capstone Roadmap

| Item | Why Later |
|------|-----------|
| Pharia-1-LLM-7B as commercial model option | Requires enterprise agreement; not free |
| PhariaAI sovereign deployment model | Architecture pattern for production scale |
| BUD-E voice interface | Cool but outside capstone scope |
| Full OpenEuroLLM foundation model (when released) | Not yet available; datamix models are ablation studies |

---

## 7. Risks & Trade-offs

### Risks of Integration

| Risk | Mitigation |
|------|-----------|
| propella-1 model too large for Workers AI | Use 0.6B variant or Docker sidecar (same pattern as BabelDOC) |
| Scope creep from adding classification | Time-box to 2-3 days; classification is metadata enrichment, not critical path |
| OpenEuroLLM models are research-grade, not production | Use for annotation/classification only, not generation |
| Licensing complexity | All recommended components are Apache 2.0 or CC-BY-4.0 — no AGPL concerns |

### Trade-offs

| Decision | Pro | Con |
|----------|-----|-----|
| Add propella-1 vs. skip | Richer document metadata, better demo, DRY | 2-3 days of Sprint 3 time |
| Cite ELLIS research vs. original safety work | Credible, peer-reviewed references | Less "original" in capstone |
| Study Aleph Alpha patterns vs. ignore | Better architecture decisions | Time spent reading, not coding |
| Use oellm-eval vs. custom tests | Reproducible, multilingual | Learning curve for harness |

### What NOT to Do

1. **Don't pivot to Aleph Alpha's stack** — you're committed to Cloudflare, it's working, and Aleph Alpha is enterprise-priced
2. **Don't wait for OpenEuroLLM's full foundation model** — it's not released yet; use what's available now (propella-1, datasets, eval tools)
3. **Don't add ELLIS safety testing to Sprint 2** — it's a Sprint 3 documentation/testing concern
4. **Don't try to self-host the 4B propella model** — the 0.6B is sufficient for classification and fits your infrastructure constraints

---

## Summary Decision Table

| Organization | Use What | How | When | Why |
|-------------|----------|-----|------|-----|
| **OpenEuroLLM** | propella-1-0.6B | Docker sidecar or Workers AI | Sprint 2 tail / Sprint 3 | Document classification without building from scratch |
| **OpenEuroLLM** | oellm-eval tasks | Fork & adapt for RAG testing | Sprint 3 | Multilingual evaluation for testing doc |
| **OpenEuroLLM** | Dolci datasets | Reference for few-shot prompts | Sprint 3 | Multilingual instruction examples |
| **ELLIS/AISA** | Skill-Inject + COMPASS papers | Citation in testing doc | Sprint 3 | AI safety posture documentation |
| **Aleph Alpha** | Intelligence Layer patterns | Study, don't import | Sprint 2-3 | Inform RAG architecture decisions |
| **Aleph Alpha** | Market positioning insight | Competitive analysis | Documentation | "Open Aleph Alpha for documents" positioning |

---

*Research based on 15+ sources across web search, GitHub repositories, and Hugging Face model cards. All recommended integrations use Apache 2.0 or CC-BY-4.0 licensed components.*
