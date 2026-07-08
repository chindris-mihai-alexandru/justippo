// SPDX-License-Identifier: MIT
/**
 * Root Layout — App Shell (Sprint 1)
 *
 * Purpose: Provides the persistent navigation header and base HTML structure
 * across all pages. Uses Next.js App Router layout convention.
 *
 * Sprint 1: NavigationBar with Search / Upload / Exchange links + lang switcher
 * Sprint 2: GDPR consent banner
 */

import type { Metadata } from "next";
import Script from "next/script";
import "./globals.css";
import "./tokens.css";
import { NavigationBar } from "@/components/ui/NavigationBar";
import { DatadogInit } from "@/components/DatadogInit";
// ADD: Laminar tracing initialization (client-only, no-op if disabled)
import { LaminarInit } from "@/components/LaminarInit";
// END ADD
import { NEW_RELIC_AGENT_URL, getNewRelicScript, isNewRelicEnabled } from "@/lib/newrelic-config";
import { TolgeeClientProvider } from "@/components/TolgeeClientProvider";

export const metadata: Metadata = {
  title: "EvidenceEU — Multilingual Document Intelligence",
  description:
    "Search, translate, and exchange cross-border documents across EU languages with formatting preserved.",
  icons: {
    icon: [
      { url: "/favicon.ico", sizes: "32x32" },
      { url: "/favicon.png", type: "image/png", sizes: "64x64" },
    ],
    apple: [{ url: "/apple-touch-icon.png", sizes: "180x180", type: "image/png" }],
  },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <head>
        {isNewRelicEnabled() && (
          <>
            <Script
              id="newrelic-inline"
              strategy="beforeInteractive"
              dangerouslySetInnerHTML={{ __html: getNewRelicScript() }}
            />
            <Script id="newrelic-agent" strategy="beforeInteractive" src={NEW_RELIC_AGENT_URL} />
          </>
        )}
      </head>
      <body className="min-h-screen bg-gray-50 font-sans antialiased">
        <TolgeeClientProvider>
          <NavigationBar />
          <div className="max-w-6xl mx-auto">{children}</div>
          <DatadogInit />
          {/* ADD: Laminar — placed after DatadogInit, before main content */}
          <LaminarInit />
          {/* END ADD */}
          {/* TODO: Sprint 2 — GDPR consent banner component */}
        </TolgeeClientProvider>
      </body>
    </html>
  );
}
