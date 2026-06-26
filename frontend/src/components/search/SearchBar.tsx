// SPDX-License-Identifier: MIT
"use client";

/**
 * SearchBar — Reusable search input with language selector (Sprint 1)
 *
 * Extracted from SearchPage for Storybook isolation and reusability.
 */

import { useState, useEffect, type FormEvent } from "react";
import styles from "../../app/search/SearchPage.module.css";

const LANGUAGES = [
  { code: "auto", label: "Auto" },
  { code: "en", label: "EN" },
  { code: "de", label: "DE" },
  { code: "fr", label: "FR" },
] as const;

export interface SearchBarProps {
  initialQuery?: string;
  initialLanguage?: string;
  onSubmit: (query: string, language: string) => void;
  isLoading?: boolean;
}

export function SearchBar({
  initialQuery = "",
  initialLanguage = "auto",
  onSubmit,
  isLoading = false,
}: SearchBarProps) {
  const [query, setQuery] = useState(initialQuery);
  const [language, setLanguage] = useState(initialLanguage);

  useEffect(() => {
    setQuery(initialQuery);
  }, [initialQuery]);

  useEffect(() => {
    setLanguage(initialLanguage);
  }, [initialLanguage]);

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    const q = query.trim();
    if (!q || isLoading) return;
    onSubmit(q, language);
  }

  return (
    <div className={styles["sp-search-wrap"]}>
      <label htmlFor="search-input" className={styles["sp-search-label"]}>
        Search EU documents
      </label>
      <form
        onSubmit={handleSubmit}
        className={styles["sp-search-form"]}
        role="search"
        aria-label="Search EU documents"
      >
        <span className={styles["sp-search-icon"]} aria-hidden="true">
          🔍
        </span>
        <input
          id="search-input"
          type="search"
          className={styles["sp-search-input"]}
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="e.g. patient rights directive Germany"
          aria-label="Search query"
          autoComplete="off"
          spellCheck="false"
        />
        <select
          id="search-lang-select"
          className={styles["sp-lang-select"]}
          value={language}
          onChange={(e) => setLanguage(e.target.value)}
          aria-label="Select language"
        >
          {LANGUAGES.map(({ code, label }) => (
            <option key={code} value={code}>
              {label}
            </option>
          ))}
        </select>
        <button
          id="search-submit"
          type="submit"
          className={styles["sp-search-btn"]}
          disabled={!query.trim() || isLoading}
          aria-busy={isLoading}
        >
          {isLoading ? (
            <>
              <span className={styles["sp-spinner"]} aria-hidden="true" />
              Searching…
            </>
          ) : (
            "Search"
          )}
        </button>
      </form>
    </div>
  );
}
