import type { Metadata } from "next";
import Script from "next/script";
import localFont from "next/font/local";
import { DatadogInit } from "@/components/DatadogInit";
import { DemoProviderWrapper } from "@/components/DemoProviderWrapper";
import { ProjectLanding } from "@/components/marketing/ProjectLanding";
import { AppShell } from "@/components/shell";
import { TolgeeClientProvider } from "@/components/TolgeeClientProvider";
import { AuthProvider } from "@/context/AuthContext";
import { GDPRConsentProvider } from "@/context/GDPRConsentContext";
import { SITE_WIP } from "@/lib/config";
import { NEW_RELIC_AGENT_URL, getNewRelicScript, isNewRelicEnabled } from "@/lib/newrelic-config";
import "./globals.css";

const inter = localFont({
  src: "../assets/fonts/InterVariable.woff2",
  variable: "--font-inter",
  display: "swap",
  preload: false,
  weight: "100 900",
  style: "normal",
});

const jetbrainsMono = localFont({
  src: "../assets/fonts/JetBrainsMonoVariable.woff2",
  variable: "--font-jetbrains-mono",
  display: "swap",
  preload: false,
  weight: "100 800",
  style: "normal",
});

export const metadata: Metadata = {
  metadataBase: new URL("https://justippo.tech"),
  title: "Justippo · Multilingual document intelligence",
  description:
    "Source-cited, multilingual document search for cross-border Europe. GDPR-first, built on Cloudflare Workers with FastAPI and Next.js.",
  robots: { index: true, follow: true },
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  // v2 reconstruction: the interactive app stays hidden behind the project
  // landing while SITE_WIP is true. That flag is the single source of truth
  // shared with the regular and live E2E gates in CI.
  if (SITE_WIP) {
    return (
      <html lang="en" className={`${inter.variable} ${jetbrainsMono.variable}`}>
        <body className="min-h-screen antialiased">
          <ProjectLanding />
        </body>
      </html>
    );
  }

  // Pages call i18n, auth and consent hooks during static prerender, so the
  // interactive app cannot build without this provider tree.
  return (
    <html
      lang="en"
      className={`${inter.variable} ${jetbrainsMono.variable}`}
      suppressHydrationWarning
    >
      <head>
        <script
          dangerouslySetInnerHTML={{
            __html: `try{var s=JSON.parse(localStorage.getItem("evidenceeu_settings")||"{}");var t=s.theme||"system";var d=t==="dark"||(t==="system"&&matchMedia("(prefers-color-scheme:dark)").matches);if(d)document.documentElement.classList.add("dark")}catch(e){}`,
          }}
        />
      </head>
      <body className="min-h-screen bg-surface font-sans antialiased">
        <TolgeeClientProvider>
          <AuthProvider>
            <GDPRConsentProvider>
              <DemoProviderWrapper>
                <AppShell>{children}</AppShell>
              </DemoProviderWrapper>
            </GDPRConsentProvider>
          </AuthProvider>
          <DatadogInit />
        </TolgeeClientProvider>
        {isNewRelicEnabled() && (
          <>
            <Script
              id="newrelic-inline"
              strategy="afterInteractive"
              dangerouslySetInnerHTML={{ __html: getNewRelicScript() }}
            />
            <Script id="newrelic-agent" strategy="afterInteractive" src={NEW_RELIC_AGENT_URL} />
          </>
        )}
      </body>
    </html>
  );
}
