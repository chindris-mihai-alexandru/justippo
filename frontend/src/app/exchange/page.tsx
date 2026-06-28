"use client";
// SPDX-License-Identifier: MIT

/**
 * Document Viewer Page — Page 2 (Sprint 2)
 *
 * Assembles DocumentViewer (left) + ExchangePanel (right) in a
 * two-column layout. Reads document data from sessionStorage
 * (populated by the upload page after OCR + translation).
 */

import "@/app/tokens.css";
import styles from "./DocumentViewerPage.module.css";
import { useState, useEffect } from "react";
import { DocumentViewer } from "@/components/document/DocumentViewer";
import { ExchangePanel } from "@/components/exchange/ExchangePanel";
import { useAuthGuard } from "@/hooks/useAuthGuard";
import type { PageContent } from "@/types";
import Link from "next/link";

interface StoredDocData {
  documentId: string;
  filename: string;
  targetLang: string;
  sourceLang: string;
  pageCount: number;
  sourcePages: PageContent[];
  translatedPages: PageContent[];
}

const STORAGE_KEY = "evidence-eu-document-data";

export default function DocumentViewerPage() {
  const [currentPage, setCurrentPage] = useState(1);
  const [showEnglish, setShowEnglish] = useState(true);
  const [showGerman, setShowGerman] = useState(true);
  const [docData, setDocData] = useState<StoredDocData | null>(null);

  useEffect(() => {
    try {
      const raw = sessionStorage.getItem(STORAGE_KEY);
      if (raw) {
        setDocData(JSON.parse(raw));
      }
    } catch {
      // sessionStorage unavailable or corrupt
    }
  }, []);

  const { authGate } = useAuthGuard("/exchange");
  if (authGate) return authGate;

  const filename = docData?.filename ?? "uploaded_document";
  const totalPages = docData?.pageCount ?? 1;
  const sourcePages = docData?.sourcePages ?? [];
  const translatedPages = docData?.translatedPages ?? [];
  const sourceLang = docData?.sourceLang ?? "en";
  const targetLang = docData?.targetLang ?? "de";

  return (
    <>
      <title>Document Viewer — EvidenceEU</title>
      <meta
        name="description"
        content="View and compare the original and translated versions of cross-border EU legal documents side by side."
      />

      <div className={styles["dvp-shell"]}>
        {/* ── Breadcrumb + Language Toggle ─────────────────────────── */}
        <header className={styles["dvp-topbar"]} role="banner">
          <nav className={styles["dvp-breadcrumb"]} aria-label="Breadcrumb">
            <Link href="/upload" className={styles["dvp-breadcrumb-link"]} id="btn-back">
              ← Upload
            </Link>
            <span className={styles["dvp-breadcrumb-sep"]} aria-hidden="true">
              /
            </span>
            <span className={styles["dvp-breadcrumb-current"]}>Document Viewer</span>
            <span className={styles["dvp-breadcrumb-sep"]} aria-hidden="true">
              /
            </span>
            <span
              className={styles["dvp-breadcrumb-filename"]}
              title={filename}
              aria-label={`Current file: ${filename}`}
            >
              {filename}
            </span>
          </nav>

          {/* Language Toggle */}
          <div
            className={styles["dvp-lang-toggle"]}
            role="group"
            aria-label="Select display language columns"
          >
            <button
              id="btn-lang-en"
              type="button"
              className={`${styles["dvp-lang-btn"]} ${showEnglish ? styles["dvp-lang-btn--active"] : ""}`}
              aria-pressed={showEnglish}
              aria-label="Show source language column"
              onClick={() => setShowEnglish((v) => !v)}
            >
              SRC
            </button>
            <span className={styles["dvp-lang-sep"]} aria-hidden="true">
              |
            </span>
            <button
              id="btn-lang-de"
              type="button"
              className={`${styles["dvp-lang-btn"]} ${showGerman ? styles["dvp-lang-btn--active"] : ""}`}
              aria-pressed={showGerman}
              aria-label="Show translated language column"
              onClick={() => setShowGerman((v) => !v)}
            >
              TGT
            </button>
          </div>
        </header>

        {/* ── Main Content: Viewer + Panel ─────────────────────────── */}
        <main className={styles["dvp-main"]} id="main-content">
          <a href="#main-content" className={styles["dvp-skip-link"]}>
            Skip to document viewer
          </a>

          <div className={styles["dvp-content-grid"]}>
            {/* Left: bilingual document viewer */}
            <div className={styles["dvp-viewer-col"]}>
              {!docData ? (
                <div className="p-8 text-center text-gray-500">
                  <p>No document loaded.</p>
                  <Link href="/upload" className="text-blue-600 underline mt-2 inline-block">
                    Upload a document
                  </Link>
                </div>
              ) : (
                <DocumentViewer
                  filename={filename}
                  currentPage={currentPage}
                  totalPages={totalPages}
                  onPageChange={setCurrentPage}
                  showEnglish={showEnglish}
                  showGerman={showGerman}
                  sourcePages={sourcePages}
                  translatedPages={translatedPages}
                  sourceLang={sourceLang}
                  targetLang={targetLang}
                />
              )}
            </div>

            {/* Right: exchange panel */}
            <div className={styles["dvp-panel-col"]}>
              <ExchangePanel />
            </div>
          </div>
        </main>
      </div>
    </>
  );
}
