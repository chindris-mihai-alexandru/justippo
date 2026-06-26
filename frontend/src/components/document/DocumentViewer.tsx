"use client";
// SPDX-License-Identifier: MIT

/**
 * DocumentViewer — Side-by-Side Bilingual Layout (Sprint 2)
 *
 * Accessibility: WCAG 2.1 AA
 * - Each language column uses correct lang attributes for screen readers.
 * - Glossary Override: exposes a disclosure panel with change log.
 */

import { useState } from "react";
import { GlossaryOverridePanel } from "@/components/document/GlossaryOverridePanel";
import type { PageContent } from "@/types";
import styles from "./DocumentViewer.module.css";

interface DocumentViewerProps {
  filename: string;
  currentPage: number;
  totalPages: number;
  onPageChange: (page: number) => void;
  showEnglish?: boolean;
  showGerman?: boolean;
  sourcePages?: PageContent[];
  translatedPages?: PageContent[];
  sourceLang?: string;
  targetLang?: string;
}

export function DocumentViewer({
  filename,
  currentPage,
  totalPages,
  onPageChange,
  showEnglish = true,
  showGerman = true,
  sourcePages = [],
  translatedPages = [],
  sourceLang = "en",
  targetLang = "de",
}: DocumentViewerProps) {
  const [showGlossaryPanel, setShowGlossaryPanel] = useState(false);

  const currentSource = sourcePages.find((p) => p.page === currentPage);
  const currentTranslated = translatedPages.find((p) => p.page === currentPage);

  const sourceLabel = sourceLang.toUpperCase();
  const targetLabel = targetLang.toUpperCase();

  return (
    <article className={styles["dv-article"]} aria-label={`Document viewer: ${filename}`}>
      {/* ── Toolbar ─────────────────────────────────────────────────── */}
      <div className={styles["dv-toolbar"]} role="toolbar" aria-label="Document controls">
        <span className={styles["dv-page-indicator"]} aria-live="polite">
          Page {currentPage} / {totalPages}
        </span>
        <div className={styles["dv-toolbar-actions"]}>
          <button id="btn-highlight" className={styles["dv-tool-btn"]} type="button">
            Highlight
          </button>
          <button id="btn-annotate" className={styles["dv-tool-btn"]} type="button">
            Annotate
          </button>
          <button id="btn-zoom" className={styles["dv-tool-btn"]} type="button">
            Zoom 100%
          </button>
          <button id="btn-share" className={styles["dv-tool-btn"]} type="button">
            Share
          </button>
          <button
            id="btn-download"
            className={`${styles["dv-tool-btn"]} ${styles["dv-tool-btn--primary"]}`}
            type="button"
          >
            Download
          </button>
        </div>
      </div>

      {/* ── Language Column Headers ─────────────────────────────────── */}
      <section
        className={styles["dv-columns-region"]}
        role="region"
        aria-label={`Bilingual document: ${sourceLabel} original and ${targetLabel} translation side by side`}
      >
        <div className={styles["dv-col-headers"]} aria-hidden="true">
          <div className={`${styles["dv-col-header"]} ${styles["dv-col-header--original"]}`}>
            <span className={`${styles["dv-badge"]} ${styles["dv-badge--original"]}`}>
              Original
            </span>
            <span>{sourceLabel}</span>
          </div>
          <div className={`${styles["dv-col-header"]} ${styles["dv-col-header--translated"]}`}>
            <span className={`${styles["dv-badge"]} ${styles["dv-badge--translated"]}`}>
              Translated
            </span>
            <span>{targetLabel}</span>
          </div>
        </div>

        {/* ── Dual-column content ──────────────────────────────────── */}
        <div className={styles["dv-columns"]}>
          {/* Source language column */}
          <div
            className={`${styles["dv-col"]} ${styles["dv-col--en"]}`}
            lang={sourceLang}
            role="document"
            aria-label={`Original document in ${sourceLabel}`}
            hidden={!showEnglish}
            data-testid="viewer-column-en"
          >
            {currentSource ? (
              <p className={styles["dv-doc-body"]}>{currentSource.text}</p>
            ) : (
              <p className={styles["dv-doc-body"]}>No content available for this page.</p>
            )}
          </div>

          {/* Target language column */}
          <div
            className={`${styles["dv-col"]} ${styles["dv-col--de"]}`}
            lang={targetLang}
            role="document"
            aria-label={`Translation in ${targetLabel}`}
            hidden={!showGerman}
            data-testid="viewer-column-de"
          >
            {currentTranslated ? (
              <p className={styles["dv-doc-body"]}>{currentTranslated.text}</p>
            ) : (
              <p className={styles["dv-doc-body"]}>No translation available for this page.</p>
            )}

            {/* ── Glossary Override Notice ────────────────────────── */}
            <div
              className={styles["dv-glossary-notice"]}
              role="status"
              aria-live="polite"
              aria-label="Glossary override applied to this column"
            >
              <div className={styles["dv-glossary-header"]}>
                <span className={`${styles["dv-badge"]} ${styles["dv-badge--glossary"]}`} lang="en">
                  ✦ Glossary Override Active
                </span>
                <span
                  className={styles["dv-glossary-adr"]}
                  aria-label="See Architecture Decision Record 005"
                >
                  ADR-005
                </span>
              </div>
              <p className={styles["dv-glossary-summary"]} lang="en">
                1 term substituted automatically per your glossary settings.
              </p>
              <div className={styles["dv-glossary-actions"]}>
                <button
                  id="btn-view-glossary-history"
                  type="button"
                  className={`${styles["dv-glossary-btn"]} ${styles["dv-glossary-btn--secondary"]}`}
                  aria-expanded={showGlossaryPanel}
                  aria-controls="glossary-panel"
                  onClick={() => setShowGlossaryPanel((v) => !v)}
                >
                  {showGlossaryPanel ? "Hide" : "View"} change history
                </button>
                <button
                  id="btn-revert-glossary"
                  type="button"
                  className={`${styles["dv-glossary-btn"]} ${styles["dv-glossary-btn--revert"]}`}
                  aria-label="Revert to literal translation, removing glossary override"
                >
                  ↩ Revert to literal
                </button>
              </div>
            </div>

            {showGlossaryPanel && <GlossaryOverridePanel id="glossary-panel" />}
          </div>
        </div>
      </section>

      {/* ── Pagination ──────────────────────────────────────────────── */}
      <nav className={styles["dv-pagination"]} aria-label="Document page navigation">
        <button
          id="btn-prev-page"
          type="button"
          className={styles["dv-page-btn"]}
          disabled={currentPage <= 1}
          onClick={() => onPageChange(currentPage - 1)}
          aria-label="Previous page"
        >
          ← Prev
        </button>
        <span aria-current="page" aria-live="polite">
          Page {currentPage} of {totalPages}
        </span>
        <button
          id="btn-next-page"
          type="button"
          className={styles["dv-page-btn"]}
          disabled={currentPage >= totalPages}
          onClick={() => onPageChange(currentPage + 1)}
          aria-label="Next page"
        >
          Next →
        </button>
      </nav>
    </article>
  );
}
