// SPDX-License-Identifier: MIT
/**
 * Laminar frontend configuration.
 *
 * All values are NEXT_PUBLIC_ prefixed — browser-safe by design. The
 * project API key is NOT a secret key (same security model as the
 * Datadog client token and NEXT_PUBLIC_DATADOG_CLIENT_TOKEN).
 *
 * No-op contract: if NEXT_PUBLIC_LMNR_ENABLED is not "true" OR the
 * project API key is empty, isLaminarEnabled() returns false and
 * LaminarInit.tsx returns null immediately.
 *
 * IMPORTANT: The @lmnr-ai/lmnr TS SDK is Node.js-only (depends on
 * @grpc/grpc-js + @opentelemetry/sdk-node — both require Node's net
 * module, non-functional in browser/Cloudflare Pages V8). Instead, we
 * use a custom browser-side OTLP/HTTP/json forwarder via fetch() — the
 * same protocol approach as the backend laminar.py forwarder. No npm
 * dependency needed.
 */

export function isLaminarEnabled(): boolean {
  return process.env.NEXT_PUBLIC_LMNR_ENABLED === "true";
}

export function getLaminarProjectApiKey(): string {
  return process.env.NEXT_PUBLIC_LMNR_PROJECT_API_KEY ?? "";
}

export function getLaminarEndpoint(): string {
  return process.env.NEXT_PUBLIC_LMNR_ENDPOINT ?? "https://api.lmnr.ai:443/v1/traces";
}

export function getLaminarConfig() {
  return {
    projectApiKey: getLaminarProjectApiKey(),
    endpoint: getLaminarEndpoint(),
  };
}
