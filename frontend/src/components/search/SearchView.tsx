"use client";

import styles from "./SearchView.module.css";
import { useSearchSSE } from "@/hooks/useSearchSSE";
import { Input, Button, Spinner, Badge } from "@/components/atoms";

interface SearchViewProps {
  readonly className?: string;
}

export function SearchView({ className = "" }: Readonly<SearchViewProps>) {
  const { results, status, error, retry, search, reset } = useSearchSSE();

  const handleSubmit = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const formData = new FormData(e.currentTarget);
    const query = (formData.get("q") as string) ?? "";
    search(query);
  };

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
        />
        <Button type="submit" variant="primary">
          Search
        </Button>
      </form>

      {status === "empty" && (
        <div className={styles.emptyState}>
          <p className={styles.emptyText}>
            Start typing to search your legal document corpus.
          </p>
        </div>
      )}

      {status === "loading" && (
        <div className={styles.loadingState} role="status">
          <Spinner size="md" aria-label="Searching" />
          <p className={styles.loadingText}>Searching…</p>
        </div>
      )}

      {status === "error" && (
        <div className={styles.errorState} role="alert">
          <p className={styles.errorText}>{error}</p>
          <Button variant="primary" size="sm" onClick={retry}>
            Retry
          </Button>
        </div>
      )}

      {status === "success" && results.length === 0 && (
        <div className={styles.emptyState}>
          <p className={styles.emptyText}>No results found. Try different keywords.</p>
        </div>
      )}

      {status === "success" && results.length > 0 && (
        <ul className={styles.resultsList} aria-label="Search results">
          {results.map((result) => (
            <li key={result.id} className={styles.resultCard}>
              <div className={styles.resultHeader}>
                <Badge variant="info">{result.type}</Badge>
                <span className={styles.rank}>Rank {result.rank}</span>
              </div>
              <p className={styles.resultText}>{result.text}</p>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
