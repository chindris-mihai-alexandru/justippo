/**
 * Shared runtime configuration.
 * Single source of truth for API_BASE — consumed by api-generated client,
 * hooks, and any other module that needs the backend URL.
 */

export const API_BASE =
  process.env.NEXT_PUBLIC_API_URL || "https://evidence-eu-worker.mc146.workers.dev";

// ADR-019 preview gate. False unless explicitly enabled at build time; the
// existing login remains untouched while the Product Owner reviews the ADR.
export const MATRIX_AUTH_PREVIEW_ENABLED =
  process.env.NEXT_PUBLIC_MATRIX_AUTH_PREVIEW_ENABLED === "true";
