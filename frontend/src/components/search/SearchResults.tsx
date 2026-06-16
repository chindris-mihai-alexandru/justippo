"use client";

/**
 * SearchResults — Render search results with answer and sources (Sprint 1)
 *
 * Extracted from SearchPage for Storybook isolation and reusability.
 */

import styles from "../../app/search/SearchPage.module.css";

export interface Source {
  title: string;
  url: string;
  excerpt: string;
  language: string;
}

export interface SearchResultsProps {
  query: string;
  answer: string;
  sources: Source[];
  queryLanguage: string;
  onRetry?: () => void;
}

export function SearchResults({
  query,
  answer,
  sources,
  queryLanguage,
  onRetry,
}: SearchResultsProps) {
  return (
    <div aria-live="polite">
      {/* Result header */}
      <div className={styles["sp-results-header"]} data-testid="search-results-header">
        <p className={styles["sp-results-title"]}>
          Results for <strong>&ldquo;{query}&rdquo;</strong>
        </p>
        <span className={styles["sp-results-lang-badge"]}>
          {queryLanguage.toUpperCase()}
        </span>
      </div>

      {/* Answer */}
      <div className={styles["sp-answer-block"]}>
        <p className={styles["sp-answer-label"]}>Answer</p>
        <p className={styles["sp-answer-text"]} data-testid="search-answer">{answer}</p>
      </div>

      {/* Sources */}
      {sources.length > 0 && (
        <>
          <h2 className={styles["sp-sources-title"]}>
            Sources ({sources.length})
          </h2>
          <ul className={styles["sp-source-list"]} data-testid="search-source-list">
            {sources.map((src, i) => (
              <li
                key={src.url ?? i}
                className={styles["sp-source-card"]}
                data-testid="search-source-card"
                style={{ animationDelay: `${i * 60}ms` }}
              >
                <div className={styles["sp-source-header"]}>
                  <a
                    href={src.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className={styles["sp-source-title"]}
                  >
                    {src.title}
                  </a>
                  <span className={styles["sp-source-lang"]}>
                    {src.language.toUpperCase()}
                  </span>
                </div>
                <p className={styles["sp-source-excerpt"]}>{src.excerpt}</p>
              </li>
            ))}
          </ul>
        </>
      )}

      {sources.length === 0 && (
        <div className={styles["sp-state-box"]}>
          <span className={styles["sp-state-icon"]} aria-hidden="true">📭</span>
          <h2 className={styles["sp-state-title"]}>No sources returned</h2>
          <p className={styles["sp-state-body"]}>
            The backend returned an answer with no source citations.
            Real citations will appear in Sprint 2 when Hindsight RAG is wired.
          </p>
        </div>
      )}

      {onRetry && (
        <div className={styles["sp-state-box"]}>
          <button
            type="button"
            id="search-retry"
            className={styles["sp-retry-btn"]}
            onClick={onRetry}
          >
            Try again
          </button>
        </div>
      )}
    </div>
  );
}
