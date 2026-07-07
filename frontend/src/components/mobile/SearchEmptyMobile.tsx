"use client";
// SPDX-License-Identifier: MIT

/**
 * SearchEmptyMobile — Search bar with empty state (Sprint 3)
 *
 * Initial state before any search has been performed.
 * Includes the search bar and a contextual empty state message.
 *
 * WCAG 2.1 AA:
 * - Search input has associated label
 * - Empty state uses aria-live="polite" for dynamic updates
 */

import { useState, type FormEvent } from "react";

interface SearchEmptyMobileProps {
  onSearch?: (query: string, language: string) => void;
  isSearching?: boolean;
}

const LANGUAGES = [
  { code: "auto", label: "Auto" },
  { code: "en", label: "EN" },
  { code: "de", label: "DE" },
  { code: "fr", label: "FR" },
] as const;

export function SearchEmptyMobile({
  onSearch,
  isSearching = false,
}: SearchEmptyMobileProps) {
  const [query, setQuery] = useState("");
  const [language, setLanguage] = useState("auto");

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    const q = query.trim();
    if (!q || isSearching) return;
    onSearch?.(q, language);
  };

  return (
    <div className="flex flex-col gap-4">
      {/* Search form */}
      <form onSubmit={handleSubmit} role="search" aria-label="Search EU documents">
        <label htmlFor="mobile-search-input" className="sr-only">
          Search EU documents
        </label>
        <div className="flex items-center gap-2">
          <div className="relative min-w-0 flex-1">
            <span
              className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"
              aria-hidden="true"
            >
              🔍
            </span>
            <input
              id="mobile-search-input"
              type="search"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="e.g. patient rights directive"
              className="w-full rounded-[0.25rem] border border-gray-300 bg-white py-2.5 pl-9 pr-3 text-sm text-[#0f172a] placeholder:text-gray-400 focus:border-[#1D70B8] focus:outline-none focus:ring-2 focus:ring-[#1D70B8]/20"
              autoComplete="off"
              spellCheck={false}
            />
          </div>

          <select
            id="mobile-search-lang"
            value={language}
            onChange={(e) => setLanguage(e.target.value)}
            aria-label="Select language"
            className="shrink-0 appearance-none rounded-[0.25rem] border border-gray-300 bg-gray-50 px-3 py-2.5 text-xs font-semibold text-gray-600 focus:border-[#1D70B8] focus:outline-none focus:ring-2 focus:ring-[#1D70B8]/20"
          >
            {LANGUAGES.map(({ code, label }) => (
              <option key={code} value={code}>
                {label}
              </option>
            ))}
          </select>

          <button
            type="submit"
            disabled={!query.trim() || isSearching}
            className="shrink-0 rounded-[0.25rem] bg-[#1D70B8] px-4 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-[#155d99] disabled:cursor-not-allowed disabled:opacity-50"
            aria-busy={isSearching}
          >
            {isSearching ? (
              <span className="flex items-center gap-1.5">
                <span className="inline-block h-3.5 w-3.5 animate-spin rounded-full border-2 border-white/40 border-t-white" />
                Searching
              </span>
            ) : (
              "Search"
            )}
          </button>
        </div>
      </form>

      {/* Empty state */}
      <div
        aria-live="polite"
        className="flex flex-col items-center rounded-[0.5rem] border border-gray-200 bg-white px-6 py-12 text-center"
      >
        <span className="mb-3 text-4xl opacity-50" aria-hidden="true">
          📄
        </span>
        <h2 className="mb-1 text-base font-semibold text-[#0f172a]">
          Search cross-border documents
        </h2>
        <p className="max-w-[30ch] text-sm text-gray-500">
          Find regulations, forms, and guidelines across EU languages with AI-powered answers.
        </p>
      </div>
    </div>
  );
}
