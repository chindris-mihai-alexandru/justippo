"use client";
// SPDX-License-Identifier: MIT

// SPDX-License-Identifier: MIT

/**
 * Viewer Page — Side-by-Side Multilingual Document Viewer (Sprint 3, Issue #18)
 *
 * Flow:
 *   Upload page → sessionStorage → /viewer (this page)
 *   OR direct load via ?doc_id=<uuid>&target=<lang>
 *
 * Layout:
 *   ┌─────────────────────────────────────────────────┐
 *   │  Language Selector (EN/DE/FR)                    │
 *   │  [Truncated banner if applicable]                │
 *   ├───────────────────────┬─────────────────────────┤
 *   │  Original (left)       │  Translated (right)     │
 *   │  DocumentPanel         │  DocumentPanel          │
 *   │  lang="en"             │  lang={target}          │
 *   └───────────────────────┴─────────────────────────┘
 *
 * Accessibility (WCAG 2.1 AA):
 * - Side-by-side panels with role="document" and lang attributes
 * - ARIA live regions for loading/error states
 * - Keyboard tab order: selector → original panel → translated panel
 * - Error states: 451 (GDPR), 429 (rate limit), network error
 */

import { Suspense, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { DocumentPanel } from "@/components/viewer/DocumentPanel";
import { LanguageSelector } from "@/components/viewer/LanguageSelector";
import { useAuthGuard } from "@/hooks/useAuthGuard";
import { translateDocument } from "@/lib/api";
import type { PageContent, SupportedLanguage } from "@/types";

interface ViewerData {
  documentId: string;
  filename: string;
  sourceLang: string;
  targetLang: SupportedLanguage;
  pageCount: number;
  sourcePages: PageContent[];
  translatedPages: PageContent[];
}

type ViewerStatus =
  | { phase: "loading" }
  | { phase: "ready"; data: ViewerData }
  | { phase: "translating"; data: ViewerData }
  | { phase: "error"; message: string; code: number | null };

function ViewerContent() {
  const searchParams = useSearchParams();
  const [status, setStatus] = useState<ViewerStatus>({ phase: "loading" });
  const [currentPage, setCurrentPage] = useState(1);
  const [truncated, setTruncated] = useState(false);

  // Load from sessionStorage (set by upload page) or URL params
  useEffect(() => {
    try {
      const stored = sessionStorage.getItem("evidence-eu-document-data");
      if (stored) {
        const data = JSON.parse(stored) as ViewerData;
        setStatus({ phase: "ready", data });
        return;
      }
    } catch {
      // sessionStorage might be blocked or data corrupt
    }

    // Fallback: check URL params for direct load
    const docId = searchParams.get("doc_id");
    const target = searchParams.get("target") as SupportedLanguage | null;
    if (docId && target) {
      setStatus({
        phase: "error",
        message:
          "Direct document loading requires a prior upload session. Please upload a document first.",
        code: null,
      });
    } else {
      setStatus({
        phase: "error",
        message: "No document loaded. Please upload a document first.",
        code: null,
      });
    }
  }, [searchParams]);

  // Re-translate when target language changes
  async function handleLanguageChange(newLang: SupportedLanguage) {
    if (status.phase !== "ready") return;
    const data = status.data;

    setStatus({ phase: "translating", data: { ...data, targetLang: newLang } });

    try {
      const job = await translateDocument(data.documentId, newLang, data.sourcePages);

      if (job.status === "failed") {
        throw new Error("Translation failed");
      }

      setStatus({
        phase: "ready",
        data: {
          ...data,
          targetLang: newLang,
          translatedPages: job.translatedPages ?? [],
        },
      });

      // Check if translation was truncated (heuristic: fewer pages than source)
      const translatedCount = job.translatedPages?.length ?? 0;
      setTruncated(translatedCount > 0 && translatedCount < data.sourcePages.length);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Translation failed";
      const isGdpr = message.includes("451");
      const isRateLimit = message.includes("429");
      setStatus({
        phase: "error",
        message: isGdpr
          ? "GDPR consent required. Please accept the consent banner and try again."
          : isRateLimit
            ? "Rate limit exceeded. Please wait a moment and try again."
            : message,
        code: isGdpr ? 451 : isRateLimit ? 429 : null,
      });
    }
  }

  // Loading state
  if (status.phase === "loading") {
    return (
      <main id="main-content" className="max-w-7xl mx-auto px-4 py-12">
        <h1 className="text-2xl font-semibold mb-6">Document Viewer</h1>
        <div className="flex gap-6" aria-live="polite" aria-label="Loading document">
          <div className="flex-1 border rounded-lg p-6 min-h-[400px] animate-pulse bg-gray-50" />
          <div className="flex-1 border rounded-lg p-6 min-h-[400px] animate-pulse bg-gray-50" />
        </div>
      </main>
    );
  }

  // Error state
  if (status.phase === "error") {
    return (
      <main id="main-content" className="max-w-3xl mx-auto px-4 py-12">
        <h1 className="text-2xl font-semibold mb-6">Document Viewer</h1>
        <div
          className="p-4 border rounded bg-red-50"
          role="alert"
          aria-live="assertive"
          data-testid="viewer-error"
        >
          <p className="font-medium text-red-800">
            {status.code === 451 ? "🛡️ GDPR Consent Required" : "Unable to load document"}
          </p>
          <p className="text-sm text-red-700 mt-1">{status.message}</p>
          <a href="/upload" className="mt-3 inline-block text-sm underline text-blue-600">
            Upload a document →
          </a>
        </div>
      </main>
    );
  }

  const data = status.phase === "translating" ? status.data : (status as { data: ViewerData }).data;
  const isTranslating = status.phase === "translating";
  const currentSource = data.sourcePages.find((p) => p.page === currentPage);
  const currentTranslated = data.translatedPages.find((p) => p.page === currentPage);

  return (
    <main id="main-content" className="max-w-7xl mx-auto px-4 py-8">
      <h1 className="text-2xl font-semibold mb-2" data-testid="viewer-title">
        Document Viewer
      </h1>
      <p className="text-gray-600 text-sm mb-6" data-testid="viewer-filename">
        {data.filename} · {data.pageCount} page(s) · {data.sourceLang.toUpperCase()} →{" "}
        {data.targetLang.toUpperCase()}
      </p>

      {/* Language Selector */}
      <LanguageSelector
        value={data.targetLang}
        onChange={handleLanguageChange}
        disabled={isTranslating}
        label="Translation language"
        testId="viewer-lang"
      />

      {/* Truncated banner */}
      {truncated && (
        <div
          className="mb-4 p-3 border rounded bg-yellow-50 border-yellow-300"
          role="status"
          aria-live="polite"
          data-testid="truncated-banner"
        >
          <p className="text-sm text-yellow-800">
            ⚠️ Translation truncated for performance.{" "}
            <span className="font-medium">Download the full version</span> for complete content.
          </p>
        </div>
      )}

      {/* Side-by-side panels */}
      <section
        className="flex gap-6"
        aria-label={`Bilingual document: ${data.sourceLang.toUpperCase()} original and ${data.targetLang.toUpperCase()} translation`}
        data-testid="viewer-panels"
      >
        <DocumentPanel
          content={currentSource?.text ?? ""}
          language={data.sourceLang as SupportedLanguage}
          isLoading={false}
          label={`Original document in ${data.sourceLang.toUpperCase()}`}
          testId="viewer-panel-original"
        />
        <DocumentPanel
          content={currentTranslated?.text ?? ""}
          language={data.targetLang}
          isLoading={isTranslating}
          label={`Translated document in ${data.targetLang.toUpperCase()}`}
          testId="viewer-panel-translated"
        />
      </section>

      {/* Pagination */}
      {data.pageCount > 1 && (
        <nav
          className="flex items-center justify-center gap-4 mt-6"
          aria-label="Document page navigation"
        >
          <button
            type="button"
            className="px-4 py-2 border rounded text-sm disabled:opacity-50 disabled:cursor-not-allowed"
            disabled={currentPage <= 1}
            onClick={() => setCurrentPage((p) => p - 1)}
            aria-label="Previous page"
          >
            ← Prev
          </button>
          <span aria-live="polite" className="text-sm text-gray-600">
            Page {currentPage} of {data.pageCount}
          </span>
          <button
            type="button"
            className="px-4 py-2 border rounded text-sm disabled:opacity-50 disabled:cursor-not-allowed"
            disabled={currentPage >= data.pageCount}
            onClick={() => setCurrentPage((p) => p + 1)}
            aria-label="Next page"
          >
            Next →
          </button>
        </nav>
      )}
    </main>
  );
}

export default function ViewerPage() {
  const { authGate } = useAuthGuard("/viewer");
  if (authGate) return authGate;

  return (
    <Suspense
      fallback={
        <main id="main-content" className="max-w-7xl mx-auto px-4 py-12">
          <h1 className="text-2xl font-semibold mb-6">Document Viewer</h1>
          <div className="flex gap-6" aria-live="polite" aria-label="Loading document">
            <div className="flex-1 border rounded-lg p-6 min-h-[400px] animate-pulse bg-gray-50" />
            <div className="flex-1 border rounded-lg p-6 min-h-[400px] animate-pulse bg-gray-50" />
          </div>
        </main>
      }
    >
      <ViewerContent />
    </Suspense>
  );
}
