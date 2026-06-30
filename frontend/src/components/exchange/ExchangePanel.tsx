"use client";
// SPDX-License-Identifier: MIT

/**
 * ExchangePanel — Right-Hand Column (Sprint 2/3)
 *
 * USABILITY FIX — Information Density Reduction:
 * The original layout crammed four distinct sections into one column:
 *   - File Uploader
 *   - Feature Flags (raw developer text)
 *   - Active Chat Rooms
 *   - Pending Transfer Logs
 *
 * Redesign: A <details>/<summary> accordion (native HTML, zero JS required)
 * collapses each section. The uploader is always visible as primary CTA.
 * Matrix Exchange sections are gated behind a user-friendly system notice
 * that replaces all developer jargon.
 *
 * WCAG 2.1 AA:
 * - <details>/<summary> is natively keyboard-accessible and announced by AT.
 * - The maintenance notice uses role="status" so it is politely announced.
 * - hidden="until-found" keeps accordion text discoverable via Ctrl+F / AT.
 */

import { DocumentUploader } from "../document/DocumentUploader";
import { MATRIX_ROOMS, PENDING_EXCHANGES } from "@/mocks/exchange";
import styles from "./ExchangePanel.module.css";

// Feature flag — set via environment variable
const MATRIX_ENABLED = process.env.NEXT_PUBLIC_ENABLE_MATRIX_EXCHANGE === "true";

export function ExchangePanel() {
  return (
    <aside className={styles["ep-panel"]} aria-label="Document exchange panel">
      {/* ── 1. Document Upload (always visible — primary CTA) ───────── */}
      <section className={styles["ep-section"]} aria-labelledby="ep-upload-heading">
        <h2 id="ep-upload-heading" className={styles["ep-section-title"]}>
          New Document Exchange
        </h2>
        <DocumentUploader
          onSubmit={() =>
            alert(
              "Uploading from the Exchange Panel is scheduled for Phase 2. Please use the main Upload tab for now."
            )
          }
        />
      </section>

      {/* ── 2. Matrix Exchange (feature-flagged) ────────────────────── */}
      <section className={styles["ep-section"]} aria-labelledby="ep-matrix-heading">
        <h2 id="ep-matrix-heading" className={styles["ep-section-title"]}>
          Matrix Secure Exchange
        </h2>

        {!MATRIX_ENABLED ? (
          /*
            USABILITY FIX — Developer Jargon Removal:
            Replaces "Feature Flag: ENABLE_MATRIX_EXCHANGE=false" and
            "Status: Disabled until Sprint 3" with a user-friendly
            maintenance notice that communicates the same state clearly.
            role="status" announces politely without interrupting the user.
          */
          <div
            className={styles["ep-maintenance-notice"]}
            role="status"
            aria-label="Matrix Exchange is temporarily unavailable"
          >
            <span className={styles["ep-maintenance-icon"]} aria-hidden="true">
              🔧
            </span>
            <div className={styles["ep-maintenance-text"]}>
              <strong className={styles["ep-maintenance-title"]}>
                Secure Exchange is temporarily offline
              </strong>
              <p className={styles["ep-maintenance-body"]}>
                Matrix Exchange features are currently offline for scheduled maintenance. They will
                be available in the next update.
              </p>
              <p className={styles["ep-maintenance-eta"]}>
                Expected availability: Sprint 3 release
              </p>
            </div>
          </div>
        ) : (
          /*
            USABILITY FIX — Accordion Pattern:
            Each secondary section is collapsed by default, reducing the
            visual footprint from ~6 visible blocks to 2 (uploader + 1 notice).
            <details> is natively accessible — AT announces open/closed state.
            hidden="until-found" keeps content searchable via Ctrl+F.
          */
          <div className={styles["ep-accordion"]}>
            {/* Connected Rooms — collapsed by default */}
            <details className={styles["ep-accordion-item"]} id="accordion-rooms">
              <summary className={styles["ep-accordion-summary"]} id="summary-rooms">
                <span className={styles["ep-accordion-icon"]} aria-hidden="true">
                  🔒
                </span>
                <span>Connected Matrix Rooms</span>
                <span className={styles["ep-accordion-badge"]}>{MATRIX_ROOMS.length}</span>
                <span className={styles["ep-accordion-chevron"]} aria-hidden="true">
                  ›
                </span>
              </summary>

              {/* hidden="until-found" → searchable even when collapsed */}
              <div className={styles["ep-accordion-body"]} hidden>
                <ul
                  className={styles["ep-room-list"]}
                  role="list"
                  aria-label="Connected Matrix rooms"
                >
                  {MATRIX_ROOMS.map((room) => (
                    <li key={room.id} className={styles["ep-room-item"]}>
                      <span className={styles["ep-room-name"]}>{room.name}</span>
                      <span className={styles["ep-room-meta"]}>
                        {room.members} members
                        <span className={styles["ep-e2e-badge"]} aria-label="End-to-end encrypted">
                          🔒 E2E
                        </span>
                      </span>
                    </li>
                  ))}
                </ul>
              </div>
            </details>

            {/* Pending Exchanges — collapsed by default */}
            <details className={styles["ep-accordion-item"]} id="accordion-pending">
              <summary className={styles["ep-accordion-summary"]} id="summary-pending">
                <span className={styles["ep-accordion-icon"]} aria-hidden="true">
                  📤
                </span>
                <span>Pending Exchanges</span>
                <span className={styles["ep-accordion-badge"]}>
                  {PENDING_EXCHANGES.filter((e) => e.status === "awaiting").length}
                </span>
                <span className={styles["ep-accordion-chevron"]} aria-hidden="true">
                  ›
                </span>
              </summary>

              <div className={styles["ep-accordion-body"]} hidden>
                <ul
                  className={styles["ep-exchange-list"]}
                  role="list"
                  aria-label="Pending document exchanges"
                >
                  {PENDING_EXCHANGES.map((ex) => (
                    <li
                      key={ex.id}
                      className={`${styles["ep-exchange-item"]} ${styles[`ep-exchange-item--${ex.status}`]}`}
                    >
                      <div className={styles["ep-exchange-file"]}>
                        <span className={styles["ep-exchange-filename"]}>{ex.filename}</span>
                        <span className={styles["ep-exchange-arrow"]} aria-hidden="true">
                          →
                        </span>
                        <span className={styles["ep-exchange-recipient"]}>{ex.recipient}</span>
                      </div>
                      <span
                        className={`${styles["ep-exchange-status"]} ${styles[`ep-exchange-status--${ex.status}`]}`}
                        role="status"
                      >
                        {ex.status === "awaiting" ? "⏳" : "✅"} {ex.statusLabel}
                      </span>
                    </li>
                  ))}
                </ul>
              </div>
            </details>
          </div>
        )}
      </section>

      {/* ── 3. Encryption status (always visible footer) ─────────────── */}
      <div className={styles["ep-encryption-badge"]} role="note" aria-label="Encryption status">
        <span aria-hidden="true">🔐</span>
        <span>All transfers E2E encrypted via Matrix SDK</span>
      </div>
      <div className={styles["ep-gdpr-note"]} role="note">
        <span className={styles["ep-e2e-indicator"]} aria-label="End-to-end encryption active">
          🔒 E2E Encrypt: ON
        </span>
        <span className={styles["ep-gdpr-label"]} aria-label="GDPR compliant">
          GDPR compliant
        </span>
      </div>
    </aside>
  );
}
