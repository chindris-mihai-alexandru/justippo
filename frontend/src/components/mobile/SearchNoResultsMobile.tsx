"use client";
// SPDX-License-Identifier: MIT

/**
 * SearchNoResultsMobile — Search bar with "no results found" (Sprint 3)
 *
 * Displayed when a search returns zero results.
 * Includes the search bar and a helpful empty state with suggestions.
 *
 * WCAG 2.1 AA:
 * - Empty state uses aria-live="polite"
 * - Suggestions are keyboard-navigable
 */

import { useState, type FormEvent } from "react";

interface SearchNoResultsMobileProps {
  query: string;
  language?: string;
  onSearch?: (query: string, language: string) => void;
}

export function SearchNoResultsMobile({
  query,
  language = "auto",
  onSearch,
}: SearchNoResultsMobileProps) {
  const [currentQuery, setCurrentQuery] = useState(query);
  const [currentLanguage, setCurrentLanguage] = useState(language);

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    const q = currentQuery.trim();
    if (!q) return;
    onSearch?.(q, currentLanguage);
  };

  const suggestions = [
    "Try broader keywords",
    "Switch language to Auto",
    "Check spelling",
    "Use fewer words",
  ];

  return (
    <div className="flex flex-col gap-4">
      {/* Search form */}
      <form onSubmit={handleSubmit} role="search" aria-label="Search EU documents">
        <label htmlFor="mobile-search-noresults-input" className="sr-only">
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
              id="mobile-search-noresults-input"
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
            id="mobile-search-noresults-lang"
            value={currentLanguage}
            onChange={(e) => setCurrentLanguage(e.target.value)}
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

      {/* No results state */}
      <div
        aria-live="polite"
        className="flex flex-col items-center rounded-[0.5rem] border border-gray-200 bg-white px-6 py-10 text-center"
      >
        <span className="mb-3 text-4xl opacity-40" aria-hidden="true">
          📭
        </span>
        <h2 className="mb-1 text-base font-semibold text-[#0f172a]">
          No results found
        </h2>
        <p className="mb-4 max-w-[30ch] text-sm text-gray-500">
          No documents matched &ldquo;{query}&rdquo;. Try the suggestions below.
        </p>

        {/* Suggestions */}
        <ul className="flex flex-wrap justify-center gap-2">
          {suggestions.map((s) => (
            <li
              key={s}
              className="rounded-full border border-gray-200 bg-gray-50 px-3 py-1.5 text-xs text-gray-600"
            >
              {s}
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
