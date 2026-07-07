"use client";
// SPDX-License-Identifier: MIT

/**
 * SearchErrorMobile — Search bar with error banner (Sprint 3)
 *
 * Displayed when a search query fails.
 * Shows the search bar and an error banner with retry option.
 *
 * WCAG 2.1 AA:
 * - Error uses role="alert" + aria-live="assertive"
 * - Retry button is keyboard accessible
 */

import { useState, type FormEvent } from "react";

interface SearchErrorMobileProps {
  query: string;
  errorMessage?: string;
  onRetry?: (query: string, language: string) => void;
}

export function SearchErrorMobile({
  query,
  errorMessage = "Search failed. Please check your connection and try again.",
  onRetry,
}: SearchErrorMobileProps) {
  const [currentQuery, setCurrentQuery] = useState(query);
  const [language, setLanguage] = useState("auto");

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    const q = currentQuery.trim();
    if (!q) return;
    onRetry?.(q, language);
  };

  return (
    <div className="flex flex-col gap-4">
      {/* Search form */}
      <form onSubmit={handleSubmit} role="search" aria-label="Search EU documents">
        <label htmlFor="mobile-search-error-input" className="sr-only">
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
              id="mobile-search-error-input"
              type="search"
              value={currentQuery}
              onChange={(e) => setCurrentQuery(e.target.value)}
              placeholder="e.g. patient rights directive"
              className="w-full rounded-[0.25rem] border border-gray-300 bg-white py-2.5 pl-9 pr-3 text-sm text-[#0f172a] placeholder:text-gray-400 focus:border-[#1D70B8] focus:outline-none focus:ring-2 focus:ring-[#1D70B8]/20"
              autoComplete="off"
              spellCheck={false}
            />
          </div>

          <select
            id="mobile-search-error-lang"
            value={language}
            onChange={(e) => setLanguage(e.target.value)}
            aria-label="Select language"
            className="shrink-0 appearance-none rounded-[0.25rem] border border-gray-300 bg-gray-50 px-3 py-2.5 text-xs font-semibold text-gray-600 focus:border-[#1D70B8] focus:outline-none focus:ring-2 focus:ring-[#1D70B8]/20"
          >
            <option value="auto">Auto</option>
            <option value="en">EN</option>
            <option value="de">DE</option>
            <option value="fr">FR</option>
          </select>

          <button
            type="submit"
            disabled={!currentQuery.trim()}
            className="shrink-0 rounded-[0.25rem] bg-[#1D70B8] px-4 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-[#155d99] disabled:cursor-not-allowed disabled:opacity-50"
          >
            Search
          </button>
        </div>
      </form>

      {/* Error banner */}
      <div
        role="alert"
        aria-live="assertive"
        className="flex items-start gap-3 rounded-[0.5rem] border border-[#D4351C]/30 bg-[#D4351C]/5 px-4 py-3"
      >
        <span className="mt-0.5 text-sm" aria-hidden="true">⚠️</span>
        <div className="min-w-0 flex-1">
          <p className="text-sm font-semibold text-[#D4351C]">
            Something went wrong
          </p>
          <p className="mt-0.5 text-xs text-[#D4351C]/80">{errorMessage}</p>
        </div>
      </div>

      {/* Retry prompt */}
      <div className="flex flex-col items-center rounded-[0.5rem] border border-gray-200 bg-white px-6 py-8 text-center">
        <span className="mb-2 text-3xl opacity-50" aria-hidden="true">
          🔄
        </span>
        <h2 className="mb-1 text-sm font-semibold text-[#0f172a]">
          Search could not complete
        </h2>
        <p className="mb-4 max-w-[28ch] text-xs text-gray-500">
          Try searching again or adjust your query.
        </p>
        <button
          type="button"
          onClick={() => onRetry?.(currentQuery, language)}
          disabled={!currentQuery.trim()}
          className="rounded-[0.25rem] border border-[#D4351C] bg-white px-5 py-2 text-sm font-semibold text-[#D4351C] transition-colors hover:bg-[#D4351C]/5 disabled:cursor-not-allowed disabled:opacity-50"
        >
          Try again
        </button>
      </div>
    </div>
  );
}
