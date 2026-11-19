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

// v2 reconstruction gate. While false, the root layout serves the project
// landing instead of the interactive app. This is the single source of truth
// shared with CI: the build reads repo variable INTERACTIVE_APP_ENABLED into
// NEXT_PUBLIC_INTERACTIVE_APP_ENABLED, and the post-deploy live E2E job gates on
// the same variable, so the suite skips while the app is hidden and resumes
// automatically once it is switched back on.
export const INTERACTIVE_APP_ENABLED =
  process.env.NEXT_PUBLIC_INTERACTIVE_APP_ENABLED === "true";
