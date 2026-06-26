// SPDX-License-Identifier: MIT
/**
 * Home Page — EvidenceEU Landing & Search Entry Point (Sprint 1)
 *
 * Purpose: Hero section with primary search bar + use-case cards.
 *   - Clicking search navigates to /search?q=<query>
 *   - Sprint 2: wire SSE streaming on search page
 */

"use client";

import { useState, useEffect, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import "@/app/tokens.css";
import styles from "./HomePage.module.css";

const USE_CASES = [
  {
    icon: "🛂",
    iconClass: "hp-card-icon--blue",
    title: "Cross-border Migrants",
    body: "Submit diplomas, civil status documents, and residence permits to authorities in Germany, France, or any EU member state — translated with layout preserved.",
  },
  {
    icon: "⚖️",
    iconClass: "hp-card-icon--purple",
    title: "Legal Professionals",
    body: "Search and compare EU directives, notarial acts, and court documents across languages. Glossary overrides ensure consistent legal terminology.",
  },
  {
    icon: "🏢",
    iconClass: "hp-card-icon--green",
    title: "HR Departments",
    body: "Verify foreign qualifications and employment records for international hires. Receive grounded answers with source citations from official EU repositories.",
  },
] as const;

const EXAMPLE_QUERIES = [
  "EU patient rights directive Germany",
  "Diplom anerkennung Frankreich Verfahren",
  "apostille requirements cross-border",
];

export default function HomePage() {
  const router = useRouter();
  const [query, setQuery] = useState("");

  useEffect(() => {
    // Demo Warm-up: Fire a health check on mount to wake up the Cloudflare Worker
    // and prevent a 5-second cold start when clicking search/upload.
    const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    fetch(`${API_BASE}/api/v1/health/`).catch(() => {});
  }, []);

  function handleSearch(e: FormEvent) {
    e.preventDefault();
    const q = query.trim();
    if (!q) return;
    router.push(`/search?q=${encodeURIComponent(q)}`);
  }

  return (
    <main id="main-content">
      {/* ── Hero ─────────────────────────────────────────────────── */}
      <section className={styles["hp-hero"]} aria-labelledby="hp-headline">
        {/* Status badge */}
        <div className={styles["hp-badge"]} role="status" aria-live="polite">
          <span className={styles["hp-badge-dot"]} aria-hidden="true" />
          Sprint 1 · Live on Cloudflare
        </div>

        <h1 id="hp-headline" className={styles["hp-headline"]}>
          Document Intelligence for{" "}
          <span className={styles["hp-headline-gradient"]}>Cross-Border Europe</span>
        </h1>

        <p className={styles["hp-subline"]}>
          Search, translate, and exchange EU legal and administrative documents in English, German,
          and French — with full layout preservation.
        </p>

        {/* ── Search bar ─────────────────────────────────────────── */}
        <div className={styles["hp-search-wrap"]}>
          <form
            onSubmit={handleSearch}
            className={styles["hp-search-form"]}
            role="search"
            aria-label="Search EU documents"
          >
            <span className={styles["hp-search-icon"]} aria-hidden="true">
              🔍
            </span>
            <input
              id="home-search-input"
              type="search"
              className={styles["hp-search-input"]}
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search EU documents… e.g. patient rights directive"
              aria-label="Search EU documents"
              autoFocus
              autoComplete="off"
              spellCheck="false"
            />
            <button
              id="home-search-submit"
              type="submit"
              className={styles["hp-search-btn"]}
              disabled={!query.trim()}
            >
              Search
            </button>
          </form>

          <p className={styles["hp-search-hint"]}>
            Try:{" "}
            {EXAMPLE_QUERIES.map((q, i) => (
              <span key={q}>
                <button
                  type="button"
                  data-testid="example-query"
                  style={{
                    background: "none",
                    border: "none",
                    padding: 0,
                    cursor: "pointer",
                    color: "inherit",
                    font: "inherit",
                    textDecoration: "underline dotted",
                  }}
                  onClick={() => setQuery(q)}
                >
                  {q}
                </button>
                {i < EXAMPLE_QUERIES.length - 1 && " · "}
              </span>
            ))}
          </p>
        </div>

        {/* ── Feature pills ─────────────────────────────────────── */}
        <div className={styles["hp-features"]} aria-label="Key features">
          {[
            ["🌍", "EN · DE · FR"],
            ["📐", "Layout Preserved"],
            ["🔒", "GDPR Compliant"],
            ["⚡", "SSE Streaming"],
            ["📚", "Source Citations"],
          ].map(([icon, label]) => (
            <span key={label} className={styles["hp-feature-pill"]}>
              <span aria-hidden="true">{icon}</span> {label}
            </span>
          ))}
        </div>
      </section>

      {/* ── Stat Bar ─────────────────────────────────────────────── */}
      <div className={styles["hp-stats"]} aria-label="Platform statistics">
        {[
          ["3", "Languages"],
          ["4-way", "Hybrid RAG"],
          ["< 2s", "P95 Latency"],
          ["100%", "GDPR"],
        ].map(([value, label]) => (
          <div key={label} className={styles["hp-stat"]}>
            <div className={styles["hp-stat-value"]}>{value}</div>
            <div className={styles["hp-stat-label"]}>{label}</div>
          </div>
        ))}
      </div>

      {/* ── Use-case Cards ───────────────────────────────────────── */}
      <section className={styles["hp-cards-section"]} aria-labelledby="hp-usecases-title">
        <p className={styles["hp-section-label"]}>Who is it for</p>
        <h2 id="hp-usecases-title" className={styles["hp-section-title"]}>
          Built for cross-border document workflows
        </h2>

        <div className={styles["hp-cards-grid"]}>
          {USE_CASES.map(({ icon, iconClass, title, body }) => (
            <article key={title} className={styles["hp-card"]}>
              <div className={`${styles["hp-card-icon"]} ${styles[iconClass]}`} aria-hidden="true">
                {icon}
              </div>
              <h3 className={styles["hp-card-title"]}>{title}</h3>
              <p className={styles["hp-card-body"]}>{body}</p>
            </article>
          ))}
        </div>
      </section>
    </main>
  );
}
