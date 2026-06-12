/**
 * Search Page — Multilingual Document Search Interface (Sprint 1)
 *
 * Sprint 1 behaviour:
 *  - Reads initial query from `?q=` URL param (set by home page)
 *  - Calls GET /api/v1/search/?query=... (non-streaming, stub response)
 *  - Renders grounded answer + source citations
 *
 * Sprint 2: replace search() with searchStream() SSE implementation.
 *
 * Note: `useSearchParams` requires a Suspense boundary in Next.js 14
 * static generation — SearchPageInner is wrapped below.
 */

"use client";

import { useState, useEffect, type FormEvent, Suspense } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import "@/app/tokens.css";
import styles from "./SearchPage.module.css";
import type { SearchResult } from "@/lib/api";

const LANGUAGES = [
  { code: "auto", label: "Auto" },
  { code: "en",   label: "EN"   },
  { code: "de",   label: "DE"   },
  { code: "fr",   label: "FR"   },
];

type SearchState =
  | { status: "idle" }
  | { status: "loading" }
  | { status: "done"; result: SearchResult }
  | { status: "error"; message: string };

/** Sprint 1 stub — calls the live backend health route then returns mock data */
async function fetchSearch(query: string, language: string): Promise<SearchResult> {
  const apiBase = process.env.NEXT_PUBLIC_API_URL ?? "";
  const params = new URLSearchParams({ query, language });
  const res = await fetch(`${apiBase}/api/v1/search/?${params.toString()}`, {
    headers: { "Accept": "application/json" },
  });

  if (!res.ok) {
    throw new Error(`Search failed (${res.status} ${res.statusText})`);
  }

  // The search endpoint is a stub in Sprint 1 — return body as-is
  // In Sprint 2 this will return SSE stream tokens
  const data = await res.json() as Partial<SearchResult>;
  return {
    answer:         data.answer         ?? "(Sprint 1 stub — real RAG results in Sprint 2)",
    sources:        data.sources        ?? [],
    queryLanguage:  data.queryLanguage  ?? language,
    resultLanguages: data.resultLanguages ?? ["en"],
  };
}

function SearchPageInner() {
  const router       = useRouter();
  const searchParams = useSearchParams();
  const initialQuery = searchParams.get("q") ?? "";

  const [query,    setQuery]    = useState(initialQuery);
  const [language, setLanguage] = useState("auto");
  const [state,    setState]    = useState<SearchState>({ status: "idle" });

  // Auto-run search if `?q=` param is present on first load
  useEffect(() => {
    if (initialQuery) {
      runSearch(initialQuery, language);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function runSearch(q: string, lang: string) {
    setState({ status: "loading" });
    try {
      const result = await fetchSearch(q, lang);
      setState({ status: "done", result });
    } catch (err) {
      setState({
        status: "error",
        message: err instanceof Error ? err.message : "An unexpected error occurred.",
      });
    }
  }

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    const q = query.trim();
    if (!q) return;
    router.replace(`/search?q=${encodeURIComponent(q)}`, { scroll: false });
    runSearch(q, language);
  }

  return (
    <main id="main-content" className={styles["sp-page"]}>
      <h1 className="sr-only">Document Search</h1>

      {/* ── Search bar ─────────────────────────────────────────── */}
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
          <span className={styles["sp-search-icon"]} aria-hidden="true">🔍</span>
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
              <option key={code} value={code}>{label}</option>
            ))}
          </select>
          <button
            id="search-submit"
            type="submit"
            className={styles["sp-search-btn"]}
            disabled={!query.trim() || state.status === "loading"}
            aria-busy={state.status === "loading"}
          >
            {state.status === "loading" ? (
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

      {/* ── Sprint 1 stub notice ──────────────────────────────── */}
      <div className={styles["sp-stub-notice"]} role="note">
        <span aria-hidden="true">🔧</span>
        <span>
          <strong>Sprint 1:</strong> Search calls the live backend stub.
          Real RAG results (Hindsight 4-way hybrid) ship in Sprint 2.
        </span>
      </div>

      {/* ── Results ──────────────────────────────────────────── */}
      {state.status === "idle" && (
        <div className={styles["sp-empty-state"]} aria-live="polite">
          <span className={styles["sp-empty-icon"]} aria-hidden="true">📄</span>
          <p className={styles["sp-empty-text"]}>
            Enter a query to search EU documents across EN, DE, and FR.
          </p>
        </div>
      )}

      {state.status === "loading" && (
        <div aria-live="polite" aria-label="Searching…" className={styles["sp-empty-state"]}>
          <span className={styles["sp-empty-icon"]} aria-hidden="true">⏳</span>
          <p className={styles["sp-empty-text"]}>Searching…</p>
        </div>
      )}

      {state.status === "error" && (
        <div className={`${styles["sp-state-box"]} ${styles["sp-state-box--error"]}`} role="alert">
          <span className={styles["sp-state-icon"]} aria-hidden="true">⚠️</span>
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
        <div aria-live="polite">
          {/* Result header */}
          <div className={styles["sp-results-header"]}>
            <p className={styles["sp-results-title"]}>
              Results for <strong>&ldquo;{query}&rdquo;</strong>
            </p>
            <span className={styles["sp-results-lang-badge"]}>
              {state.result.queryLanguage.toUpperCase()}
            </span>
          </div>

          {/* Answer */}
          <div className={styles["sp-answer-block"]}>
            <p className={styles["sp-answer-label"]}>Answer</p>
            <p className={styles["sp-answer-text"]}>{state.result.answer}</p>
          </div>

          {/* Sources */}
          {state.result.sources.length > 0 && (
            <>
              <h2 className={styles["sp-sources-title"]}>
                Sources ({state.result.sources.length})
              </h2>
              <ul className={styles["sp-source-list"]}>
                {state.result.sources.map((src, i) => (
                  <li
                    key={src.url ?? i}
                    className={styles["sp-source-card"]}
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

          {state.result.sources.length === 0 && (
            <div className={styles["sp-state-box"]}>
              <span className={styles["sp-state-icon"]} aria-hidden="true">📭</span>
              <h2 className={styles["sp-state-title"]}>No sources returned</h2>
              <p className={styles["sp-state-body"]}>
                The backend returned an answer with no source citations.
                Real citations will appear in Sprint 2 when Hindsight RAG is wired.
              </p>
            </div>
          )}
        </div>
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
            <span className={styles["sp-empty-icon"]} aria-hidden="true">📄</span>
            <p className={styles["sp-empty-text"]}>Loading search…</p>
          </div>
        </main>
      }
    >
      <SearchPageInner />
    </Suspense>
  );
}
