/**
 * Sentry client-side (browser) configuration for Next.js App Router.
 *
 * This file replaces the deprecated `sentry.client.config.ts` — it is the
 * new convention for Turbopack compatibility (Next.js 15+).
 *
 * Loaded in the browser runtime. It enables:
 *   - Error capture from React components
 *   - Performance tracing via tracesSampleRate
 *
 * Do NOT import server-only modules here.
 */

import * as Sentry from "@sentry/nextjs";
import { getBaseSentryOptions, isSentryEnabled } from "@/lib/sentry-config";

if (isSentryEnabled()) {
  Sentry.init({
    ...getBaseSentryOptions(process.env.NODE_ENV),
  });
}
