// SPDX-License-Identifier: MIT
"use client";

/**
 * GlossaryOverridePanel — Ethical UX Disclosure Panel (Sprint 2)
 *
 * Surfaces the full audit trail of auto-applied glossary substitutions
 * and lets users revert individual terms to their literal translation.
 * This prevents algorithmic bias (ADR-005) by keeping users in control.
 */

import { STUB_OVERRIDES } from "@/mocks/glossary";
import styles from "./GlossaryOverridePanel.module.css";

interface GlossaryOverridePanelProps {
  id: string;
}

export function GlossaryOverridePanel({ id }: GlossaryOverridePanelProps) {
  return (
    <section
      id={id}
      className={styles["gop-panel"]}
      aria-label="Glossary override change history"
      lang="en"
    >
      <div className={styles["gop-header"]}>
        <h4 className={styles["gop-title"]}>Glossary Override — Change History</h4>
        <p className={styles["gop-subtitle"]}>
          These substitutions were applied automatically based on your active glossary settings
          (ADR-005). You can revert any change below.
        </p>
      </div>

      <ul className={styles["gop-list"]} role="list" aria-label="List of overridden terms">
        {STUB_OVERRIDES.map((entry) => (
          <li key={entry.id} className={styles["gop-entry"]}>
            <div className={styles["gop-entry-term"]}>
              <span className={styles["gop-label"]}>Original term</span>
              <strong className={styles["gop-term-name"]} lang="de">
                {entry.term}
              </strong>
            </div>

            <div className={styles["gop-entry-comparison"]}>
              <div className={`${styles["gop-value"]} ${styles["gop-value--literal"]}`}>
                <span className={styles["gop-label"]}>Literal translation</span>
                <span className={styles["gop-value-text"]}>
                  &ldquo;{entry.literalTranslation}&rdquo;
                </span>
              </div>
              <span className={styles["gop-arrow"]} aria-hidden="true">
                →
              </span>
              <div className={`${styles["gop-value"]} ${styles["gop-value--override"]}`}>
                <span className={styles["gop-label"]}>Applied override</span>
                <span className={styles["gop-value-text"]}>
                  &ldquo;{entry.glossaryOverride}&rdquo;
                </span>
              </div>
            </div>

            <div className={styles["gop-entry-meta"]}>
              <span className={styles["gop-meta-item"]}>
                <span className={styles["gop-meta-icon"]} aria-hidden="true">
                  🕐
                </span>
                Applied: {entry.appliedAt}
              </span>
              <span className={styles["gop-meta-item"]}>
                <span className={styles["gop-meta-icon"]} aria-hidden="true">
                  📋
                </span>
                Rule: {entry.ruleSource}
              </span>
            </div>

            <button
              id={`btn-revert-term-${entry.id}`}
              type="button"
              className={styles["gop-revert-btn"]}
              aria-label={`Revert "${entry.term}" from "${entry.glossaryOverride}" back to literal translation "${entry.literalTranslation}"`}
            >
              ↩ Revert &ldquo;{entry.term}&rdquo; to literal
            </button>
          </li>
        ))}
      </ul>

      <div className={styles["gop-footer"]}>
        <p className={styles["gop-footer-note"]}>
          <span aria-hidden="true">ℹ️</span> Reverting a term affects only this document session.
          Manage your permanent glossary rules in{" "}
          <a href="/admin/glossary" className={styles["gop-link"]}>
            Settings → Glossary
          </a>
          .
        </p>
      </div>
    </section>
  );
}
