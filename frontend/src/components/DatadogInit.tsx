"use client";
// SPDX-License-Identifier: MIT

/**
 * Datadog RUM + Logs initialization — client-only component.
 *
 * This component is imported by RootLayout (a server component) to ensure
 * Datadog SDKs are initialized in the browser only, not during SSR/SSG.
 * Uses dynamic import to avoid loading the SDK on the server.
 */

import { useEffect } from "react";
import { getLogsConfig, getRumConfig, isDatadogEnabled } from "@/lib/datadog-config";

export function DatadogInit() {
  useEffect(() => {
    if (!isDatadogEnabled()) return;

    // Dynamic import — only loads in the browser, avoids SSR crash
    import("@datadog/browser-rum")
      .then(({ datadogRum }) => {
        datadogRum.init(getRumConfig(process.env.NODE_ENV));
        datadogRum.startSessionReplayRecording();
      })
      .catch(() => {
        // SDK not installed or failed to load — silent no-op
      });

    import("@datadog/browser-logs")
      .then(({ datadogLogs }) => {
        datadogLogs.init(getLogsConfig(process.env.NODE_ENV));
      })
      .catch(() => {
        // SDK not installed or failed to load — silent no-op
      });
  }, []);

  return null;
}
