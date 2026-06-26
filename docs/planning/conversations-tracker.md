# Conversations Tracker — EvidenceEU Capstone

**Last updated:** 2026-05-04 (v2 — finalized outreach templates with follow-up steps)
**Purpose:** Track all external conversations, meeting notes, and follow-ups for the capstone project.

---

## How to Use This File

After each meeting/call, paste the Granola transcript summary below the relevant person's section. Update the status and next steps accordingly.

---

## 1. Chris Latimer — Vectorize (Hindsight)

**LinkedIn:** [Chris Latimer](https://www.linkedin.com/in/chrislatimer/)
**Organization:** Vectorize.io (Founder)
**Relationship:** 1st-degree LinkedIn connection; previously invited Mihai to contribute to Hindsight repo
**Relevance:** RAG pipeline architecture, agent memory, hybrid search for multilingual medical retrieval

### Status: 🟡 Ready to send — outreach Wednesday May 7 (after team confirms direction)

### Outreach Message (LinkedIn DM — Step 1: Initial Contact)

> Hi Chris! Hope you're doing well. I wanted to reach out because I'm working on something where Hindsight could be a perfect fit.
>
> My team and I are building our capstone project for our Master's in Software Engineering at Quantic — it's a multilingual clinical decision support platform for European healthcare (think "OpenEvidence for Europe"). We're building a RAG engine that searches European medical guidelines across multiple languages (English, German, French) with proper citation tracking.
>
> We plan to self-host Hindsight via Docker as our agent memory layer. The 4-way hybrid retrieval (semantic + BM25 + graph + temporal) is exactly what we need for cross-lingual medical search. I had a couple of questions:
>
> 1. Any architecture recommendations for multilingual RAG with Hindsight? We need the system to handle queries in one language and retrieve relevant guidelines written in others.
> 2. How do you recommend handling contradictions in medical guidelines that get updated across different EU countries?
>
> Would you be open to a short call or video chat to discuss? I'd love to walk you through what we're building and get your perspective — even 15-20 minutes would be incredibly valuable. Happy to work around your schedule.
>
> Best,
> Mihai

### Follow-Up (if he responds positively — Step 2: Schedule)

> Thanks Chris! Really appreciate it.
>
> I put together a short video overview of the project if you want context before we chat: [NotebookLM link]
>
> For scheduling — would any of these work?
> - [Suggest 3 time slots across different days, mornings PT since he's likely US-based]
>
> Or if easier, here's my Calendly: [link]
>
> Looking forward to it!

### Key Questions to Discuss
- [ ] Architecture for multilingual RAG with Hindsight
- [ ] Contradiction handling across medical guidelines from different EU countries
- [ ] Best practices for hybrid search in domain-specific (medical) contexts
- [ ] Any recommendations for embedding models that handle multilingual medical terminology
- [ ] Whether Hindsight's episodic memory could track physician query patterns for personalization
- [ ] Hindsight roadmap — any upcoming features relevant to multilingual use cases?

### Meeting Notes
_No meetings yet. Paste Granola transcripts here after each call._

---

## 2. Maria Sukhareva — AI Realist

**LinkedIn:** [Maria Sukhareva](https://www.linkedin.com/in/mariasukhareva/)
**Organization:** AI Realist (independent researcher / educator), based in Nuremberg, Germany
**Relationship:** 1st-degree LinkedIn connection
**Relevance:** Applied AI research, NLP expertise, German market insights, no-hype technical assessment

### Status: 🟡 Ready to send — outreach Wednesday May 7 (after team confirms direction)

### Outreach Message (LinkedIn DM — Step 1: Initial Contact)

> Hi Maria! I've been following your content on AI Realist and really appreciate your no-hype perspective — it's exactly the lens I try to apply to my own work.
>
> I'm reaching out because I'm working on a capstone project for my Master's in Software Engineering that has a research component you might find interesting. We're building a multilingual clinical decision support platform for European physicians — essentially an "OpenEvidence for Europe" that handles cross-border medical documents across EU languages with proper formatting preservation.
>
> The research challenges we're tackling:
> - Multilingual medical RAG (retrieving across languages with domain-specific terminology)
> - Document layout preservation in translation (the OCR + NLP + layout analysis intersection)
> - Practical EHDS interoperability for the 2027 deadline
>
> Given your NLP background and experience in the German market, I'd really value your perspective on:
> 1. Whether this is a technically tractable problem for a 3-month capstone
> 2. Any pitfalls you see in the multilingual NLP approach
> 3. Any connections in the German healthcare/NLP space who might be interested in being early testers
>
> Would you be up for a quick video call to chat about this? I'd love to show you what we've planned and hear your honest take. Even 15 minutes would be super helpful — happy to work around your schedule.
>
> Best regards,
> Mihai

### Follow-Up (if she responds positively — Step 2: Schedule)

> Thanks Maria! That means a lot coming from someone with your background.
>
> I put together a short video overview of the project — might be easier than reading the full doc: [NotebookLM link]
>
> For scheduling — I'm flexible and happy to work around your calendar. Would any of these work?
> - [Suggest 3 time slots, afternoons CET since she's in Nuremberg]
>
> Or here's my Calendly if that's easier: [link]
>
> Looking forward to your honest take — even the "this won't work because…" feedback is exactly what we need at this stage!

### Key Questions to Discuss
- [ ] Technical feasibility of multilingual medical RAG in 3-month timeframe
- [ ] Pitfalls in multilingual NLP approach for medical domain
- [ ] German healthcare NLP landscape — who are the players, what's been tried
- [ ] Embedding model recommendations for German medical terminology
- [ ] EHDS implementation challenges from a research perspective
- [ ] Any relevant academic papers or research groups to follow
- [ ] Connections for early testing / user feedback in Germany

### Meeting Notes
_No meetings yet. Paste Granola transcripts here after each call._

---

## 3. Legora — Legal AI Scholars Program

**Website:** [legora.com/academic](https://legora.com/academic)
**Contact:** Academic partnerships team (email outreach)
**Relevance:** Phase 2 legal vertical — platform architecture study, potential academic access

### Status: 🔵 Phase 2 — outreach after MVP demo (Sprint 2+)

### Outreach Email (Draft)

**To:** [academic partnerships — find email on legora.com/academic or use general contact]
**Subject:** Academic Access Inquiry — MSSE Capstone: Multilingual Legal AI for Europe

> Dear Legora Academic Partnerships Team,
>
> I'm writing on behalf of my capstone project team at Quantic School of Business and Technology, where we're pursuing our Master of Science in Software Engineering.
>
> We're currently building a multilingual clinical decision support platform for European healthcare professionals — essentially an "OpenEvidence for Europe" that handles cross-border medical documents across EU languages with proper formatting preservation. Our architecture is designed from the ground up for multilingual retrieval, document translation with layout fidelity, and compliance with the European Health Data Space (EHDS) regulation.
>
> As a natural Phase 2 expansion, we plan to extend this same multilingual document intelligence capability to the legal vertical — enabling cross-border contract analysis, regulatory filing translation, and court document processing across EU jurisdictions.
>
> We've been following Legora's work closely, particularly your partnership with Verlag Dr. Otto Schmidt and the approach to full attribution and source traceability. This is exactly the model we'd like to follow for our legal content integration.
>
> We have two requests:
>
> 1. **Academic access:** Could our team get access to Legora's platform through the Legal AI Scholars Program (or a similar academic arrangement) to study the architecture and UX patterns that make legal AI trustworthy for practitioners?
>
> 2. **Architecture guidance:** We'd welcome any published resources, case studies, or technical blog posts about how Legora handles multilingual legal content, cross-jurisdictional citation, and document formatting — these are the exact challenges we face in the medical domain and plan to extend to legal.
>
> We understand the Scholars Program is currently focused on law schools, but we believe our software engineering capstone — building production-quality AI for a regulated domain — aligns well with your mission of preparing the next generation of legal professionals for AI-driven practice.
>
> We'd be happy to share our progress and findings as we build. Our project is open-source and we plan to publish our architecture decisions and evaluation results.
>
> Thank you for your time, and congratulations on the incredible momentum at Legora.
>
> Best regards,
> Mihai-Alexandru Chindriș
> Master's Student, Software Engineering
> Quantic School of Business and Technology
> LinkedIn: https://www.linkedin.com/in/mihai-chindris/
> Website: https://mihai.codes/
> GitHub: https://github.com/Mihai-Codes

### Key Topics for Discussion (if they respond)
- [ ] Can non-law-school academic teams access the Scholars Program?
- [ ] Published architecture resources for multilingual legal AI
- [ ] How they handle cross-jurisdictional citation and content attribution
- [ ] Any open-source components or research papers from Legora
- [ ] Advice on entering the European legal AI space

### Meeting Notes
_No meetings yet. Paste Granola transcripts here after each call._

