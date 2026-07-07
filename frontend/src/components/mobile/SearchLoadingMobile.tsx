"use client";
// SPDX-License-Identifier: MIT

/**
 * SearchLoadingMobile — Search bar with streaming/loading indicator (Sprint 3)
 *
 * Displayed while a search query is being processed.
 * Shows an animated progress bar and status text.
 *
 * WCAG 2.1 AA:
 * - aria-busy="true" on the results region
 * - aria-live="polite" announces loading state to screen readers
 * - prefers-reduced-motion disables animations
 */

interface SearchLoadingMobileProps {
  query: string;
  language?: string;
  onCancel?: () => void;
}

export function SearchLoadingMobile({
  query,
  language = "auto",
  onCancel,
}: SearchLoadingMobileProps) {
  return (
    <div className="flex flex-col gap-4">
      {/* Search bar — disabled during loading */}
      <div className="flex items-center gap-2">
        <div className="relative min-w-0 flex-1">
          <span
            className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"
            aria-hidden="true"
          >
            🔍
          </span>
          <input
            type="search"
            value={query}
            readOnly
            className="w-full rounded-[0.25rem] border border-[#1D70B8]/30 bg-white py-2.5 pl-9 pr-3 text-sm text-[#0f172a] placeholder:text-gray-400 focus:border-[#1D70B8] focus:outline-none focus:ring-2 focus:ring-[#1D70B8]/20"
            disabled
            aria-label="Search query"
          />
        </div>
        <span className="shrink-0 rounded-[0.25rem] border border-gray-200 bg-gray-50 px-3 py-2.5 text-xs font-semibold text-gray-500">
          {language.toUpperCase()}
        </span>
      </div>

      {/* Progress bar */}
      <div className="overflow-hidden rounded-full bg-[#1D70B8]/10">
        <div
          className="h-1 animate-[shimmer_1.5s_ease-in-out_infinite] rounded-full bg-[#1D70B8]"
          style={{
            width: "40%",
            animation: "shimmer 1.5s ease-in-out infinite",
          }}
        />
      </div>
      <style jsx>{`
        @keyframes shimmer {
          0% {
            transform: translateX(-100%);
          }
          100% {
            transform: translateX(350%);
          }
        }
        @media (prefers-reduced-motion: reduce) {
          @keyframes shimmer {
            0%,
            100% {
              transform: translateX(0);
              opacity: 0.6;
            }
          }
        }
      `}</style>

      {/* Status region */}
      <div
        aria-live="polite"
        aria-busy="true"
        className="flex flex-col items-center rounded-[0.5rem] border border-gray-200 bg-white px-6 py-8 text-center"
      >
        <span className="mb-2 inline-block h-6 w-6 animate-spin rounded-full border-2 border-[#1D70B8]/30 border-t-[#1D70B8]" />
        <p className="text-sm font-semibold text-[#0f172a]">
          Searching for &ldquo;{query}&rdquo;
        </p>
        <p className="mt-1 text-xs text-gray-500">
          Analyzing documents across EU languages…
        </p>
        {onCancel && (
          <button
            type="button"
            onClick={onCancel}
            className="mt-4 rounded-[0.25rem] border border-gray-300 bg-white px-4 py-2 text-xs font-semibold text-gray-600 transition-colors hover:bg-gray-50"
          >
            Cancel
          </button>
        )}
      </div>
    </div>
  );
}
