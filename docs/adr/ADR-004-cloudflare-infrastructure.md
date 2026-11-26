# ADR-004: Infrastructure — Cloudflare-Native Edge Stack

**Date:** 2026-05-14
**Status:** Accepted
**Author:** Mihai Chindriș

## Context

The capstone requires a deployed web application. The team needs zero-ops infrastructure that works within a student budget, supports EU data residency, and scales post-capstone without a full cloud migration.

## Decision

Use **Cloudflare's full edge stack** as the production infrastructure layer:

| Service | Purpose |
|---------|---------|
| Cloudflare Pages | Frontend hosting (Next.js static export + edge functions) |
| Cloudflare Workers | Edge API routing, lightweight serverless compute |
| Cloudflare AI Gateway | LLM proxy — caching, rate limiting, cost analytics (free on all plans) |
| Cloudflare Vectorize | Vector DB for production RAG (replaces ChromaDB) |
| Cloudflare D1 | SQLite-compatible metadata DB (replaces local SQLite) |

## Cloudflare for Students

Apply at `cloudflare.com/students` with `@quantic.edu`. Quantic is a US-accredited institution — the `.edu` eligibility check is institution-based, not location-based. Worst case: the always-free tier is sufficient for the entire capstone.

## Alternatives Considered

| Option | Rejected Because |
|--------|-----------------|
| AWS (EC2 + RDS + S3) | Cost, complexity, requires DevOps setup |
| Vercel + Supabase | Splits the stack; Supabase is US-hosted by default |
| Render / Railway | Good fallback but no AI Gateway or Vectorize equivalent |
| GCP Cloud Run | Overkill for capstone; no student credits path |

## Consequences

- Local dev uses Docker Compose with ChromaDB + SQLite (no CF credentials needed)
- Production deploy triggered by GitHub Actions on merge to `main`
- Cloudflare AI Gateway is the **permanent** LLM proxy — even post-capstone on AWS/Azure, CF sits in front
- D1 is SQLite-based; migrate to PlanetScale or Supabase if relational complexity grows post-capstone

## Amendment (2026-11-26): custom-domain DNS is part of the deployment contract

**Context.** A rename of the Pages project left `justippo.tech` / `www.justippo.tech`
CNAMEs pointing at a retired project. Cloudflare had no origin and returned **522**
while `*.pages.dev` stayed healthy. Cloudflare docs confirm the same symptom has
two other config causes: a hostname attached to no Pages custom domain, and zone
rules that terminate a proxied request before Pages. All are invisible to an
application-level health check that only polls the API worker.

**Decision.** Treat the custom-domain binding as an invariant of this ADR, not a
separate architecture decision — so it is recorded here rather than in a new ADR.
The invariant is: both hosts are **proxied CNAMEs to `justippo-frontend.pages.dev`**,
have **no shadowing A/AAAA record**, are **attached to the same Pages project**, and
**serve 2xx/3xx**. `scripts/verify-domain-dns.sh` is the single implementation,
called both in the deploy job and in the weekly `domain-health` job. It fails
closed: a token-permission change cannot silently disable the guard (explicit
opt-out via `CF_DNS_CHECK_ALLOW_SKIP=1` only).

**Consequence.** DNS configuration is no longer manually authoritative; drift is
a CI failure. This cannot make the site mathematically immune to 522 — Cloudflare
edge incidents and origin-side faults remain outside the contract — but it closes
the class of *self-inflicted configuration* 522s that caused this incident.
