import type { Metadata } from "next";
import localFont from "next/font/local";
import { ProjectLanding } from "@/components/marketing/ProjectLanding";
import { SITE_WIP } from "@/lib/config";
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
  return (
    <html lang="en" className={`${inter.variable} ${jetbrainsMono.variable}`}>
      <body className="min-h-screen antialiased">{SITE_WIP ? <ProjectLanding /> : children}</body>
    </html>
  );
}
