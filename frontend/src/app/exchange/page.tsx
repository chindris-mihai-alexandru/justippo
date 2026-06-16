/**
 * Document Viewer Page — Page 2 (Sprint 2)
 *
 * Assembles DocumentViewer (left) + ExchangePanel (right) in a
 * two-column layout. Breadcrumb navigation at the top links back
 * to Search Results as shown in the wireframe.
 */

"use client";

import "@/app/tokens.css";
import styles from "./DocumentViewerPage.module.css";
import { useState } from "react";
import { DocumentViewer } from "@/components/document/DocumentViewer";
import { ExchangePanel } from "@/components/exchange/ExchangePanel";
import Link from "next/link";

const FILENAME = "directive_2011_24_eu_patients_rights.pdf";
const TOTAL_PAGES = 24;

export default function DocumentViewerPage() {
  const [currentPage, setCurrentPage] = useState(1);

  return (
    <>
      {/* ── Page Title (SEO) ──────────────────────────────────────── */}
      <title>Document Viewer — EvidenceEU</title>
      <meta
        name="description"
        content="View and compare the original and translated versions of cross-border EU legal documents side by side."
      />

      <div className={styles["dvp-shell"]}>
        {/* ── Breadcrumb + Language Toggle ─────────────────────────── */}
        <header className={styles["dvp-topbar"]} role="banner">
          <nav className={styles["dvp-breadcrumb"]} aria-label="Breadcrumb">
            <Link href="/search" className={styles["dvp-breadcrumb-link"]} id="btn-back">
              ← Search Results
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
              title={FILENAME}
              aria-label={`Current file: ${FILENAME}`}
            >
              {FILENAME}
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
              className={`${styles["dvp-lang-btn"]} ${styles["dvp-lang-btn--active"]}`}
              aria-pressed="true"
              aria-label="Show English column (currently active)"
            >
              EN
            </button>
            <span className={styles["dvp-lang-sep"]} aria-hidden="true">
              |
            </span>
            <button
              id="btn-lang-de"
              type="button"
              className={`${styles["dvp-lang-btn"]} ${styles["dvp-lang-btn--active"]}`}
              aria-pressed="true"
              aria-label="Show German column (currently active)"
            >
              DE
            </button>
          </div>
        </header>

        {/* ── Main Content: Viewer + Panel ─────────────────────────── */}
        <main className={styles["dvp-main"]} id="main-content">
          {/* Skip to main content link for keyboard/AT users */}
          <a href="#main-content" className={styles["dvp-skip-link"]}>
            Skip to document viewer
          </a>

          <div className={styles["dvp-content-grid"]}>
            {/* Left: bilingual document viewer */}
            <div className={styles["dvp-viewer-col"]}>
              <DocumentViewer
                filename={FILENAME}
                currentPage={currentPage}
                totalPages={TOTAL_PAGES}
                onPageChange={setCurrentPage}
              />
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
