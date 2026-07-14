// SPDX-License-Identifier: MIT
/**
 * Sentry client-side (browser) configuration for Next.js App Router.
 *
 * Replaces the deprecated `sentry.client.config.ts` convention (removed in
 * @sentry/nextjs v9+/v10, and required for Next.js 15+/Turbopack). Next.js
 * loads this file automatically in the browser runtime.
 *
 * Enables:
 *   - Error capture from React components
 *   - Performance tracing via tracesSampleRate
 *   - Session Replay (browser-only)
 *
 * Do NOT import server-only modules here.
 */

import { replayIntegration } from "@sentry/browser";
import * as Sentry from "@sentry/nextjs";
import { getBaseSentryOptions, isSentryEnabled } from "@/lib/sentry-config";
import { filterBrowserSentryEvent } from "@/lib/sentry-event-filter";

if (isSentryEnabled()) {
  Sentry.init({
    ...getBaseSentryOptions(process.env.NODE_ENV),
    beforeSend: filterBrowserSentryEvent,

    // Replay: capture 10% of sessions, 100% of sessions with errors
    replaysSessionSampleRate: 0.1,
    replaysOnErrorSampleRate: 1.0,

    integrations: [
      replayIntegration({
        // Replays are privacy-sensitive — mask all text by default
        maskAllText: true,
        blockAllMedia: true,
      }),
    ],
  });
}

// Track App Router navigations as spans (SDK >= 9.12)
export const onRouterTransitionStart = Sentry.captureRouterTransitionStart;
