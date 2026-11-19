/**
 * Shared runtime configuration.
 * Single source of truth for API_BASE — consumed by api-generated client,
 * hooks, and any other module that needs the backend URL.
 */

export const API_BASE =
  process.env.NEXT_PUBLIC_API_URL || "https://evidence-eu-worker.mc146.workers.dev";

// ADR-019 deployment gate. Production builds enable the Matrix OAuth/PKCE flow.
export const MATRIX_AUTH_PREVIEW_ENABLED =
  process.env.NEXT_PUBLIC_MATRIX_AUTH_PREVIEW_ENABLED === "true";

// v2 reconstruction gate. While SITE_WIP is true the root layout serves the
// project landing instead of the interactive app, and CI skips the E2E suites
// (regular and live). Single source of truth: the repo variable SITE_WIP, fed
// into the build as NEXT_PUBLIC_SITE_WIP. Flip it to false to ship the app and
// resume the E2E suites automatically — no separate toggle to forget.
export const SITE_WIP = process.env.NEXT_PUBLIC_SITE_WIP === "true";
