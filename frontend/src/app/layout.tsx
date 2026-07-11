import type { Metadata } from "next";
import Script from "next/script";
import "./globals.css";
import { DatadogInit } from "@/components/DatadogInit";
import { LaminarInit } from "@/components/LaminarInit";
import { NEW_RELIC_AGENT_URL, getNewRelicScript, isNewRelicEnabled } from "@/lib/newrelic-config";
import { TolgeeClientProvider } from "@/components/TolgeeClientProvider";
import { AuthProvider } from "@/context/AuthContext";
import { DemoProviderWrapper } from "@/components/DemoProviderWrapper";
import { AppShell } from "@/components/shell";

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

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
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
      <body className="min-h-screen bg-surface font-sans antialiased">
        <TolgeeClientProvider>
          <AuthProvider>
            <DemoProviderWrapper>
              <AppShell>{children}</AppShell>
            </DemoProviderWrapper>
          </AuthProvider>
          <DatadogInit />
          <LaminarInit />
        </TolgeeClientProvider>
      </body>
    </html>
  );
}
