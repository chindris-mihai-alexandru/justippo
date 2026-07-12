"use client";

import styles from "./SearchView.module.css";
import { useSearchView } from "@/hooks/useSearchView";
import { Button, Spinner, Badge } from "@/components/atoms";

interface SearchViewProps {
  readonly className?: string;
}

export function SearchView({ className = "" }: Readonly<SearchViewProps>) {
  const { results, status, error, retry, query, setQuery, handleSubmit } = useSearchView();

  return (
    <div className={`${styles.container} ${className}`}>
      <form onSubmit={handleSubmit} className={styles.searchForm} role="search">
        <input
          id="search-input"
          name="q"
          type="search"
          placeholder="Search your documents..."
          aria-label="Search query"
          className={styles.searchInput}
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <Button type="submit" variant="primary">
          Search
        </Button>
      </form>

      {status === "empty" && (
        <div className={styles.emptyState}>
          <p className={styles.emptyText}>Start typing to search your legal document corpus.</p>
        </div>
      )}

      {status === "loading" && (
        <div className={styles.loadingState} role="status">
          <Spinner size="md" aria-label="Searching" />
          <p className={styles.loadingText}>Searching…</p>
        </div>
      )}

      {status === "error" && (
        <div className={styles.errorState} role="alert" data-testid="search-error-box">
          <p className={styles.errorText}>{error}</p>
          <span data-testid="search-retry">
            <Button variant="primary" size="sm" onClick={retry}>
              Retry
            </Button>
          </span>
        </div>
      )}

      {status === "success" && results.length === 0 && (
        <div className={styles.emptyState}>
          <p className={styles.emptyText}>No results found. Try different keywords.</p>
        </div>
      )}

      {status === "success" && results.length > 0 && (
        <div data-testid="search-answer">
          <ul
            className={styles.resultsList}
            aria-label="Search results"
            data-testid="search-source-list"
          >
            {results.map((result) => (
              <li key={result.id} className={styles.resultCard} data-testid="search-source-card">
                <div className={styles.resultHeader}>
                  <Badge variant="info">{result.type}</Badge>
                  <span className={styles.rank}>Rank {result.rank}</span>
                </div>
                <p className={styles.resultText}>{result.text}</p>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
