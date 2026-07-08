# Laminar Instrumentation Research Plan

**Date:** 2026-07-09
**TL;DR:** Deep research to determine the best Laminar tracing strategy for EvidenceEU's three-surface architecture (FastAPI/Pyodide backend, Next.js frontend, Cloudflare Worker proxy).

## Research Questions

1. **Pyodide compatibility** — Does the `lmnr` Python SDK actually break in Pyodide/WASM? What exact dependencies (grpcio, opentelemetry-sdk, protobuf, threading) are non-functional? Can OTLP/HTTP/json work with only httpx?
2. **OTLP/HTTP/json feasibility** — Can we build a custom Laminar forwarder using only httpx + JSON, following the existing `sentry.py`/`datadog.py` pattern? What's the exact payload schema?
3. **Frontend integration** — Does `@lmnr-ai/lmnr` TS SDK work in Next.js on Cloudflare Pages? Browser-side tracing implications?
4. **Proxy Worker** — Can the TS SDK run inside a Cloudflare Worker (V8 isolate)? gRPC vs HTTP exporter?
5. **AI Gateway visibility** — Can Laminar capture LLM calls routed through Cloudflare AI Gateway? Or do we trace at the gateway.py level?
6. **Overlap with existing observability** — How does Laminar complement Sentry (errors), Datadog (metrics/RUM)? Is there redundancy or synergy?
7. **Span structure best practices** — How should we structure traces for a document intelligence pipeline (upload → OCR → translate → RAG search)?
8. **Cost/quota considerations** — Laminar cloud pricing, trace volume limits, sampling strategy for a capstone project?

## Key Dimensions

- Pyodide/WASM constraints (same catalog as sentry-sdk, ddtrace, newrelic)
- OTLP protocol variants (gRPC vs HTTP/proto vs HTTP/json)
- Auto-instrumentation vs manual spans (can't monkey-patch in Pyodide)
- GDPR compliance (trace payloads may contain document content — PII risk)
- Existing DRY patterns (http_forwarder.py, no-op contract)
- License compatibility (lmnr is Apache-2.0)

## Known Unknowns

- Does Laminar's OTLP/HTTP/json endpoint accept raw hand-crafted JSON, or does it require protobuf-encoded spans?
- Can we construct valid OTLP JSON spans without importing opentelemetry-sdk?
- Does the TS SDK use gRPC (grpc-js) or HTTP in browser/Workers?
- Will `lmnr-cli setup` work non-interactively in this shell?

## Search Strategy

1. Laminar SDK source code (GitHub) — dependency tree, exporter implementation
2. OpenTelemetry OTLP/HTTP/json spec — payload format, required fields
3. Cloudflare Workers + OpenTelemetry compatibility
4. Laminar pricing/quota docs
5. Existing codebase patterns (sentry.py, datadog.py, http_forwarder.py)

## Report Structure

1. Executive Summary
2. Pyodide Compatibility Analysis
3. OTLP/HTTP/json Custom Forwarder Feasibility
4. Frontend (Next.js) Integration
5. Proxy Worker Integration
6. AI Gateway & LLM Call Visibility
7. Observability Stack Overlap Analysis
8. GDPR & PII Considerations
9. Recommended Implementation Plan
10. Risks & Mitigations

**Estimated word count:** ~3000-4000 words
