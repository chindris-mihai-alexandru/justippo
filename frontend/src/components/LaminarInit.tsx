"use client";
// SPDX-License-Identifier: MIT

/**
 * Laminar tracing initialization — client-only component.
 *
 * Mirrors DatadogInit.tsx structure. Imported by RootLayout (a server
 * component) to ensure Laminar tracing is initialized in the browser
 * only, not during SSR/SSG.
 *
 * Implementation note: The @lmnr-ai/lmnr TS SDK is Node.js-only
 * (depends on @grpc/grpc-js which needs Node's net module —
 * non-functional in browser/Cloudflare Pages V8). Instead, we use a
 * custom browser-side OTLP/HTTP/json forwarder via fetch(), sending
 * traces to Laminar's OTLP endpoint. Same protocol as the backend
 * laminar.py forwarder — no npm dependency needed.
 *
 * No-op contract: if NEXT_PUBLIC_LMNR_ENABLED is not "true" or the
 * project API key is empty, this component returns null immediately
 * — zero overhead, zero network calls.
 */

import { useEffect } from "react";
import { getLaminarConfig, isLaminarEnabled } from "@/lib/laminar-config";

export function LaminarInit() {
  useEffect(() => {
    if (!isLaminarEnabled()) return;

    const config = getLaminarConfig();
    if (!config.projectApiKey) return;

    // Generate a trace ID + root span for the page load, then ship it
    // via OTLP/HTTP/json. This gives us a page-load trace in Laminar
    // correlated with backend traces via the W3C traceparent header
    // (if the backend LaminarMiddleware is also enabled).
    const traceId = generateTraceId();
    const spanId = generateSpanId();
    const startNs = Date.now() * 1_000_000;

    // Use sendBeacon for fire-and-forget — never blocks the page.
    // Falls back to fetch if sendBeacon is unavailable.
    const payload = buildOtlpPayload({
      traceId,
      spanId,
      name: window.location.pathname,
      kind: 2, // SPAN_KIND_SERVER
      startNs: startNs.toString(),
      endNs: (Date.now() * 1_000_000).toString(),
      attributes: [
        { key: "http.method", value: { stringValue: "GET" } },
        { key: "http.url", value: { stringValue: window.location.href } },
        { key: "lmnr.span.type", value: { stringValue: "DEFAULT" } },
        { key: "service.name", value: { stringValue: "evidence-eu-frontend" } },
      ],
      status: { code: 1 },
    });

    shipTraces(config.endpoint, config.projectApiKey, payload).catch(() => {
      // Silent no-op — tracing is best-effort, never blocks the page
    });
  }, []);

  return null;
}

// ── OTLP/HTTP/json helpers (browser-safe, no Node.js deps) ──────────────────

function generateTraceId(): string {
  const bytes = new Uint8Array(16);
  crypto.getRandomValues(bytes);
  return Array.from(bytes)
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

function generateSpanId(): string {
  const bytes = new Uint8Array(8);
  crypto.getRandomValues(bytes);
  return Array.from(bytes)
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

function buildOtlpPayload(span: {
  traceId: string;
  spanId: string;
  name: string;
  kind: number;
  startNs: string;
  endNs: string;
  attributes: Array<{ key: string; value: { stringValue: string } }>;
  status: { code: number };
}) {
  return {
    resourceSpans: [
      {
        resource: {
          attributes: span.attributes.filter(
            (a) => a.key === "service.name",
          ),
        },
        scopeSpans: [
          {
            scope: { name: "evidence-eu.laminar-frontend" },
            spans: [
              {
                traceId: span.traceId,
                spanId: span.spanId,
                name: span.name,
                kind: span.kind,
                startTimeUnixNano: span.startNs,
                endTimeUnixNano: span.endNs,
                attributes: span.attributes.filter(
                  (a) => a.key !== "service.name",
                ),
                status: span.status,
              },
            ],
          },
        ],
      },
    ],
  };
}

async function shipTraces(
  endpoint: string,
  apiKey: string,
  payload: unknown,
): Promise<void> {
  const body = JSON.stringify(payload);
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    Authorization: `Bearer ${apiKey}`,
  };

  // Prefer sendBeacon (non-blocking, survives page unload)
  if (typeof navigator !== "undefined" && navigator.sendBeacon) {
    const blob = new Blob([body], { type: "application/json" });
    navigator.sendBeacon(endpoint, blob);
    return;
  }

  // Fallback: fetch with keepalive (also non-blocking)
  await fetch(endpoint, {
    method: "POST",
    headers,
    body,
    keepalive: true,
  });
}
