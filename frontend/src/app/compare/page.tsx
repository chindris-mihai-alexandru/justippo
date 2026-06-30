"use client";
// SPDX-License-Identifier: MIT

/**
 * Compare Page — Cross-Border Document Comparison View (Issue #24)
 *
 * Route: /compare?doc1=UUID&doc2=UUID
 * Uses query params (not dynamic route) for Next.js static export compatibility.
 *
 * Reuses DocumentComparison component from #18 (DRY).
 * Diff engine: frontend/src/lib/diff.ts (pure TypeScript, Myers-based).
 *
 * Accessibility (WCAG 2.1 AA):
 * - Skip navigation link
 * - Two landmark regions with aria-label
 * - ARIA live regions for loading/error
 * - Keyboard: Tab cycles through changed blocks
 */

import { Suspense, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { DocumentComparison, type DiffBlock } from "@/components/compare/DocumentComparison";
import { useAuthGuard } from "@/hooks/useAuthGuard";
import { computeDiff } from "@/lib/diff";
import type { PageContent, SupportedLanguage } from "@/types";

interface CompareDoc {
  title: string;
  language: SupportedLanguage;
  pages: PageContent[];
}

interface CompareData {
  doc1: CompareDoc;
  doc2: CompareDoc;
}

type CompareStatus =
  | { phase: "loading" }
  | { phase: "ready"; data: CompareData; blocks: DiffBlock[] }
  | { phase: "error"; message: string };

function CompareContent() {
  const searchParams = useSearchParams();
  const [status, setStatus] = useState<CompareStatus>({ phase: "loading" });

  useEffect(() => {
    // Load documents from sessionStorage (set by upload/viewer pages)
    try {
      const stored = sessionStorage.getItem("evidence-eu-compare-data");
      if (stored) {
        const data = JSON.parse(stored) as CompareData;
        const sourceText = data.doc1.pages.map((p) => p.text).join("\n\n");
        const targetText = data.doc2.pages.map((p) => p.text).join("\n\n");
        const blocks = computeDiff(sourceText, targetText);
        setStatus({ phase: "ready", data, blocks });
        return;
      }
    } catch {
      // sessionStorage blocked or corrupted
    }

    // Check URL params for doc IDs (informational — actual docs come from session)
    const doc1 = searchParams.get("doc1");
    const doc2 = searchParams.get("doc2");
    if (doc1 && doc2) {
      setStatus({
        phase: "error",
        message:
          "Document comparison requires documents to be loaded from a prior session. Please upload or view documents first, then use the Compare feature.",
      });
    } else {
      setStatus({
        phase: "error",
        message:
          "Multi-document selection is scheduled for Phase 2. The core comparison engine is implemented, but the UI to select multiple documents is excluded from the MVP scope.",
      });
    }
  }, [searchParams]);

  // Loading state
  if (status.phase === "loading") {
    return (
      <main id="main-content" className="max-w-7xl mx-auto px-4 py-12">
        <h1 className="text-2xl font-semibold mb-6">Document Comparison</h1>
        <div className="flex gap-6" aria-live="polite" aria-label="Loading comparison">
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
        <h1 className="text-2xl font-semibold mb-6">Document Comparison</h1>
        <div
          className="p-4 border rounded bg-red-50"
          role="alert"
          aria-live="assertive"
          data-testid="compare-error"
        >
          <p className="font-medium text-red-800">Unable to load comparison</p>
          <p className="text-sm text-red-700 mt-1">{status.message}</p>
          <a href="/upload" className="mt-3 inline-block text-sm underline text-blue-600">
            Upload documents →
          </a>
        </div>
      </main>
    );
  }

  // Ready state
  const { data, blocks } = status;
  return (
    <main id="main-content" className="max-w-7xl mx-auto px-4 py-8">
      {/* Skip navigation */}
      <a
        href="#comparison-content"
        className="sr-only focus:not-sr-only focus:absolute focus:top-2 focus:left-2 focus:z-50 focus:px-4 focus:py-2 focus:bg-white focus:rounded focus:shadow"
      >
        Skip to comparison
      </a>

      <h1 className="text-2xl font-semibold mb-6" data-testid="compare-title">
        Document Comparison
      </h1>

      <div id="comparison-content" data-testid="compare-content">
        <DocumentComparison
          sourceTitle={data.doc1.title}
          targetTitle={data.doc2.title}
          sourceLanguage={data.doc1.language}
          targetLanguage={data.doc2.language}
          blocks={blocks}
          defaultMode="side-by-side"
        />
      </div>
    </main>
  );
}

export default function ComparePage() {
  const { authGate } = useAuthGuard("/compare");
  if (authGate) return authGate;

  return (
    <Suspense
      fallback={
        <main id="main-content" className="max-w-7xl mx-auto px-4 py-12">
          <h1 className="text-2xl font-semibold mb-6">Document Comparison</h1>
          <div className="flex gap-6" aria-live="polite" aria-label="Loading comparison">
            <div className="flex-1 border rounded-lg p-6 min-h-[400px] animate-pulse bg-gray-50" />
            <div className="flex-1 border rounded-lg p-6 min-h-[400px] animate-pulse bg-gray-50" />
          </div>
        </main>
      }
    >
      <CompareContent />
    </Suspense>
  );
}
