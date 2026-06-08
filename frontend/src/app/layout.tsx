/**
 * Root Layout — App Shell (Sprint 1)
 *
 * Purpose: Provides the persistent navigation header, language selector,
 * and footer across all pages. Uses Next.js App Router layout convention.
 *
 * TODO: Sprint 1 — navigation bar with Search / Upload / Exchange links
 * TODO: Sprint 1 — language switcher (EN / DE / FR)
 * TODO: Sprint 2 — GDPR consent banner
 */

import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "EvidenceEU — Multilingual Document Intelligence",
  description:
    "Search, translate, and exchange cross-border documents across EU languages with formatting preserved.",
  icons: {
    icon: [
      { url: '/favicon.ico', sizes: '32x32' },
      { url: '/favicon.png', type: 'image/png', sizes: '64x64' },
    ],
    apple: [
      { url: '/apple-touch-icon.png', sizes: '180x180', type: 'image/png' },
    ],
  },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-gray-50 font-sans antialiased">
        {/* TODO: Sprint 1 — replace with NavigationBar component */}
        <header className="border-b border-gray-200 bg-white px-6 py-4">
          <div className="max-w-6xl mx-auto flex items-center justify-between">
            <span className="font-bold text-gray-900">EvidenceEU</span>
            <span className="text-xs text-gray-400">Navigation — Sprint 1</span>
          </div>
        </header>
        <div className="max-w-6xl mx-auto">{children}</div>
        {/* TODO: Sprint 2 — GDPR consent banner component */}
      </body>
    </html>
  );
}
