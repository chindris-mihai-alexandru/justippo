/**
 * Sentry client-side (browser) configuration for Next.js App Router.
 *
 * This file is loaded in the browser runtime. It enables:
 *   - Error capture from React components
 *   - Session replays (10% sample rate, 100% on error)
 *   - Performance tracing via tracesSampleRate
 *
 * Do NOT import server-only modules here.
 */

import * as Sentry from "@sentry/nextjs";
import { getBaseSentryOptions, isSentryEnabled } from "@/lib/sentry-config";

if (isSentryEnabled()) {
  Sentry.init({
    ...getBaseSentryOptions(process.env.NODE_ENV),

    // Replay: capture 10% of sessions, 100% of sessions with errors
    replaysSessionSampleRate: 0.1,
    replaysOnErrorSampleRate: 1.0,

    integrations: [
      Sentry.replayIntegration({
        // Replays are privacy-sensitive — mask all text by default
        maskAllText: true,
        blockAllMedia: true,
      }),
    ],
  });
}
