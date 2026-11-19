import type { Metadata } from "next";
import localFont from "next/font/local";
import { ProjectLanding } from "@/components/marketing/ProjectLanding";
import { INTERACTIVE_APP_ENABLED } from "@/lib/config";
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
  // landing until INTERACTIVE_APP_ENABLED is switched on. That flag is the
  // single source of truth shared with the post-deploy live E2E gate in CI.
  return (
    <html lang="en" className={`${inter.variable} ${jetbrainsMono.variable}`}>
      <body className="min-h-screen antialiased">
        {INTERACTIVE_APP_ENABLED ? children : <ProjectLanding />}
      </body>
    </html>
  );
}
