/**
 * Sentry client-side (browser) configuration for Next.js App Router.
 *
 * Next.js 14 static export still loads `sentry.client.config.ts`.
 * The newer `instrumentation-client.ts` convention is for Next.js 15+/Turbopack.
 *
 * Loaded in the browser runtime. It enables:
 *   - Error capture from React components
 *   - Performance tracing via tracesSampleRate
 *
 * Do NOT import server-only modules here.
 */

import { replayIntegration } from "@sentry/browser";
import * as Sentry from "@sentry/nextjs";
import { getBaseSentryOptions, isSentryEnabled } from "@/lib/sentry-config";

if (isSentryEnabled()) {
  Sentry.init({
    ...getBaseSentryOptions(process.env.NODE_ENV),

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
