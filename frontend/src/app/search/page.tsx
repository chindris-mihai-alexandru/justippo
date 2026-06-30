"use client";
// SPDX-License-Identifier: MIT

/**
 * Search Page — Multilingual Document Search Interface
 *
 * Behavior:
 *  - Reads initial query from `?q=` URL param (set by home page)
 *  - Calls GET /api/v1/search/stream?query=... (SSE implementation)
 *  - Renders grounded answer + source citations
 *
 * Note: Full RAG integration is deferred to Phase 2. Search currently uses the graceful fallback stub.
 */

import { useState, useEffect, useRef, Suspense } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import { SearchBar } from "@/components/search/SearchBar";
import { SearchResults } from "@/components/search/SearchResults";
import "@/app/tokens.css";
import styles from "./SearchPage.module.css";
import { searchStream, type SearchResult } from "@/lib/api";

type SearchState =
  | { status: "idle" }
  | { status: "loading" }
  | { status: "done"; result: SearchResult }
  | { status: "error"; message: string };

function SearchPageInner() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const initialQuery = searchParams.get("q") ?? "";

  const [query, setQuery] = useState(initialQuery);
  const [language, setLanguage] = useState("auto");
  const [state, setState] = useState<SearchState>({ status: "idle" });
  const cleanupRef = useRef<(() => void) | null>(null);

  useEffect(() => {
    setQuery(initialQuery);
  }, [initialQuery]);

  useEffect(() => {
    if (initialQuery) {
      runSearch(initialQuery, language);
    } else {
      setState({ status: "idle" });
    }
    return () => {
      if (cleanupRef.current) cleanupRef.current();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [initialQuery]);

  async function runSearch(q: string, lang: string) {
    if (cleanupRef.current) {
      cleanupRef.current();
      cleanupRef.current = null;
    }

    setState({ status: "loading" });
    let answerText = "";

    try {
      const cleanup = searchStream(
        q,
        lang,
        (token) => {
          answerText += token;
          setState({
            status: "done",
            result: {
              answer: answerText,
              sources: [],
              queryLanguage: lang,
              resultLanguages: ["en"],
            },
          });
        },
        (sources) => {
          setState((prev) => {
            if (prev.status === "done") {
              return {
                status: "done",
                result: {
                  ...prev.result,
                  sources: sources || [],
                },
              };
            }
            return prev;
          });
        },
        (err) => {
          setState({
            status: "error",
            message: err.message || "An error occurred during search streaming.",
          });
        }
      );
      cleanupRef.current = cleanup;
    } catch (err) {
      setState({
        status: "error",
        message: err instanceof Error ? err.message : "An unexpected error occurred.",
      });
    }
  }

  function handleSubmit(q: string, lang: string) {
    setQuery(q);
    setLanguage(lang);
    router.replace(`/search?q=${encodeURIComponent(q)}`, { scroll: false });
    runSearch(q, lang);
  }

  return (
    <main id="main-content" className={styles["sp-page"]}>
      <h1 className="sr-only">Document Search</h1>

      <SearchBar
        initialQuery={query}
        initialLanguage={language}
        onSubmit={handleSubmit}
        isLoading={state.status === "loading"}
      />

      <div className={styles["sp-stub-notice"]} role="note">
        <span aria-hidden="true">🔧</span>
        <span>
          <strong>Phase 2:</strong> Real RAG results (Hindsight 4-way hybrid) are scheduled for
          Phase 2. Search currently calls the graceful fallback stub.
        </span>
      </div>

      {state.status === "idle" && (
        <div className={styles["sp-empty-state"]} aria-live="polite">
          <span className={styles["sp-empty-icon"]} aria-hidden="true">
            📄
          </span>
          <p className={styles["sp-empty-text"]}>
            Enter a query to search EU documents across EN, DE, and FR.
          </p>
        </div>
      )}

      {state.status === "loading" && (
        <div aria-live="polite" aria-label="Searching…" className={styles["sp-empty-state"]}>
          <span className={styles["sp-empty-icon"]} aria-hidden="true">
            ⏳
          </span>
          <p className={styles["sp-empty-text"]}>Searching…</p>
        </div>
      )}

      {state.status === "error" && (
        <div
          className={`${styles["sp-state-box"]} ${styles["sp-state-box--error"]}`}
          role="alert"
          data-testid="search-error-box"
        >
          <span className={styles["sp-state-icon"]} aria-hidden="true">
            ⚠️
          </span>
          <h2 className={styles["sp-state-title"]}>Search failed</h2>
          <p className={styles["sp-state-body"]}>{state.message}</p>
          <button
            type="button"
            id="search-retry"
            className={styles["sp-retry-btn"]}
            onClick={() => runSearch(query.trim(), language)}
          >
            Try again
          </button>
        </div>
      )}

      {state.status === "done" && (
        <SearchResults
          query={query}
          answer={state.result.answer}
          sources={state.result.sources.map((s) => ({
            title: s.title,
            url: s.url,
            excerpt: s.excerpt,
            language: s.language,
          }))}
          queryLanguage={state.result.queryLanguage}
          onRetry={() => runSearch(query.trim(), language)}
        />
      )}
    </main>
  );
}

export default function SearchPage() {
  return (
    <Suspense
      fallback={
        <main id="main-content" className={styles["sp-page"]}>
          <div className={styles["sp-empty-state"]}>
            <span className={styles["sp-empty-icon"]} aria-hidden="true">
              📄
            </span>
            <p className={styles["sp-empty-text"]}>Loading search…</p>
          </div>
        </main>
      }
    >
      <SearchPageInner />
    </Suspense>
  );
}
