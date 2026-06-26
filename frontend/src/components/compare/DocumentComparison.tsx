"use client";
// SPDX-License-Identifier: MIT

/**
 * DocumentComparison — Cross-border side-by-side document diff (Sprint 3)
 *
 * Compares two document versions (e.g., source vs. translated, or
 * two country-specific forms) with visual diff highlighting.
 * Supports tab switching between diff modes: side-by-side, inline, source-only.
 *
 * WCAG 2.1 AA:
 * - Color is never the sole means of conveying diff state (icons + text).
 * - Tab list uses roving tabindex pattern.
 * - Changes are announced via aria-live when switching documents.
 */

import { useState } from "react";
import type { DiffBlock } from "@/lib/diff";
import styles from "./DocumentComparison.module.css";

// Re-export for backward compatibility — canonical definition is in @/lib/diff (DRY)
export type { DiffBlock };

export type DiffMode = "side-by-side" | "inline" | "source-only";

export interface DocumentComparisonProps {
  sourceTitle: string;
  targetTitle: string;
  sourceLanguage: string;
  targetLanguage: string;
  blocks: DiffBlock[];
  defaultMode?: DiffMode;
}

const MODE_LABELS: Record<DiffMode, string> = {
  "side-by-side": "Side by Side",
  inline: "Inline",
  "source-only": "Source Only",
};

const MODE_ICONS: Record<DiffMode, string> = {
  "side-by-side": "◫",
  inline: "▤",
  "source-only": "▣",
};

export function DocumentComparison({
  sourceTitle,
  targetTitle,
  sourceLanguage,
  targetLanguage,
  blocks,
  defaultMode = "side-by-side",
}: DocumentComparisonProps) {
  const [mode, setMode] = useState<DiffMode>(defaultMode);
  const [expandedBlocks, setExpandedBlocks] = useState<Set<number>>(new Set());

  function toggleBlock(index: number) {
    setExpandedBlocks((prev) => {
      const next = new Set(prev);
      if (next.has(index)) next.delete(index);
      else next.add(index);
      return next;
    });
  }

  const diffStats = {
    unchanged: blocks.filter((b) => b.type === "unchanged").length,
    added: blocks.filter((b) => b.type === "added").length,
    removed: blocks.filter((b) => b.type === "removed").length,
    modified: blocks.filter((b) => b.type === "modified").length,
  };

  return (
    <article
      className={styles["dc-article"]}
      aria-label={`Document comparison: ${sourceTitle} vs ${targetTitle}`}
    >
      {/* ── Header ─────────────────────────────────────────────── */}
      <header className={styles["dc-header"]}>
        <div className={styles["dc-titles"]}>
          <div className={styles["dc-title-block"]}>
            <span className={styles["dc-lang-badge"]} lang={sourceLanguage}>
              {sourceLanguage.toUpperCase()}
            </span>
            <h2 className={styles["dc-title"]}>{sourceTitle}</h2>
          </div>
          <span className={styles["dc-vs"]} aria-hidden="true">
            ⇄
          </span>
          <div className={styles["dc-title-block"]}>
            <span className={styles["dc-lang-badge"]} lang={targetLanguage}>
              {targetLanguage.toUpperCase()}
            </span>
            <h2 className={styles["dc-title"]}>{targetTitle}</h2>
          </div>
        </div>

        {/* Diff stats */}
        <div className={styles["dc-stats"]} role="status" aria-live="polite">
          <span className={styles["dc-stat"]}>
            <span className={styles["dc-stat-icon"]} aria-hidden="true">
              🟢
            </span>
            {diffStats.unchanged} same
          </span>
          <span className={styles["dc-stat"]}>
            <span className={styles["dc-stat-icon"]} aria-hidden="true">
              🔵
            </span>
            {diffStats.added} added
          </span>
          <span className={styles["dc-stat"]}>
            <span className={styles["dc-stat-icon"]} aria-hidden="true">
              🔴
            </span>
            {diffStats.removed} removed
          </span>
          <span className={styles["dc-stat"]}>
            <span className={styles["dc-stat-icon"]} aria-hidden="true">
              🟡
            </span>
            {diffStats.modified} changed
          </span>
        </div>
      </header>

      {/* ── Mode tabs ──────────────────────────────────────────── */}
      <div className={styles["dc-tabs"]} role="tablist" aria-label="Diff view mode">
        {(Object.keys(MODE_LABELS) as DiffMode[]).map((m) => {
          const active = m === mode;
          return (
            <button
              key={m}
              role="tab"
              aria-selected={active}
              aria-controls="diff-panel"
              tabIndex={active ? 0 : -1}
              className={`${styles["dc-tab"]} ${active ? styles["dc-tab--active"] : ""}`}
              onClick={() => setMode(m)}
            >
              <span aria-hidden="true">{MODE_ICONS[m]}</span>
              {MODE_LABELS[m]}
            </button>
          );
        })}
      </div>

      {/* ── Diff panel ─────────────────────────────────────────── */}
      <div id="diff-panel" role="tabpanel" className={styles["dc-panel"]} aria-live="polite">
        {mode === "side-by-side" && (
          <div className={styles["dc-side-by-side"]}>
            <div className={styles["dc-col"]} lang={sourceLanguage}>
              <h3 className={styles["dc-col-heading"]}>{sourceTitle}</h3>
              {blocks.map((block, i) => (
                <div
                  key={`src-${i}`}
                  className={`${styles["dc-block"]} ${styles[`dc-block--${block.type}`]}`}
                >
                  <DiffBlockContent block={block} mode="source" index={i} />
                </div>
              ))}
            </div>
            <div className={styles["dc-col"]} lang={targetLanguage}>
              <h3 className={styles["dc-col-heading"]}>{targetTitle}</h3>
              {blocks.map((block, i) => (
                <div
                  key={`tgt-${i}`}
                  className={`${styles["dc-block"]} ${styles[`dc-block--${block.type}`]}`}
                >
                  <DiffBlockContent
                    block={block}
                    mode="target"
                    index={i}
                    isExpanded={expandedBlocks.has(i)}
                    onToggle={() => toggleBlock(i)}
                  />
                </div>
              ))}
            </div>
          </div>
        )}

        {mode === "inline" && (
          <div className={styles["dc-inline"]}>
            {blocks.map((block, i) => (
              <div
                key={`inl-${i}`}
                className={`${styles["dc-block"]} ${styles[`dc-block--${block.type}`]}`}
              >
                {block.type === "modified" ? (
                  <div className={styles["dc-inline-modified"]}>
                    <del className={styles["dc-del"]} lang={sourceLanguage}>
                      {block.sourceText}
                    </del>
                    <ins className={styles["dc-ins"]} lang={targetLanguage}>
                      {block.targetText}
                    </ins>
                  </div>
                ) : (
                  <DiffBlockContent block={block} mode="source" index={i} />
                )}
              </div>
            ))}
          </div>
        )}

        {mode === "source-only" && (
          <div className={styles["dc-source-only"]} lang={sourceLanguage}>
            {blocks.map((block, i) => (
              <div
                key={`so-${i}`}
                className={`${styles["dc-block"]} ${styles[`dc-block--${block.type}`]}`}
              >
                <DiffBlockContent block={block} mode="source" index={i} />
              </div>
            ))}
          </div>
        )}
      </div>
    </article>
  );
}

/* ── Sub-component: individual diff block ─────────────────────── */

function DiffBlockContent({
  block,
  mode,
  index,
  isExpanded,
  onToggle,
}: {
  block: DiffBlock;
  mode: "source" | "target";
  index: number;
  isExpanded?: boolean;
  onToggle?: () => void;
}) {
  const text = mode === "source" ? block.sourceText : (block.targetText ?? "");
  const label =
    block.type === "added"
      ? "Added"
      : block.type === "removed"
        ? "Removed"
        : block.type === "modified"
          ? "Modified"
          : "Unchanged";

  return (
    <div className={styles["dc-block-inner"]}>
      <span className={styles["dc-block-label"]} aria-hidden="true">
        {block.type === "added" && "➕"}
        {block.type === "removed" && "➖"}
        {block.type === "modified" && "✏️"}
        {block.type === "unchanged" && "◼"}
        <span className={styles["dc-block-label-text"]}>{label}</span>
      </span>
      <p className={styles["dc-block-text"]}>{text}</p>
      {block.type === "modified" && mode === "target" && onToggle && (
        <button
          type="button"
          className={styles["dc-expand-btn"]}
          aria-expanded={isExpanded}
          aria-controls={`diff-detail-${index}`}
          onClick={onToggle}
        >
          {isExpanded ? "Hide details" : "Show source"}
        </button>
      )}
      {isExpanded && block.sourceText && (
        <div
          id={`diff-detail-${index}`}
          className={styles["dc-detail"]}
          role="region"
          aria-label="Original source text"
        >
          <p className={styles["dc-detail-text"]}>{block.sourceText}</p>
        </div>
      )}
    </div>
  );
}
