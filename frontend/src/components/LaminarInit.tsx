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
 * custom browser-side OTLP/HTTP/json forwarder, sending
 * traces to Laminar's OTLP endpoint. Same protocol as the backend
 * laminar.py forwarder — no npm dependency needed.
 *
 * No-op contract: if NEXT_PUBLIC_LMNR_ENABLED is not "true" or the
 * project API key is empty, this component returns null immediately
 * — zero overhead, zero network calls.
 */

import { useLaminarInit } from "@/hooks/useLaminarInit";

export function LaminarInit() {
  useLaminarInit();

  return null;
}
