/**
 * Search Page — Multilingual Document Search Interface (Sprint 1)
 *
 * Purpose: Primary search experience. Accepts queries in EN/DE/FR,
 * streams results via SSE from /api/v1/search/stream, and renders
 * grounded answers with source citations.
 *
 * TODO: Sprint 1 — basic search form + results list (non-streaming)
 * TODO: Sprint 2 — SSE streaming with token-by-token rendering
 * TODO: Sprint 2 — language selector dropdown
 */

export default function SearchPage() {
  return (
    <div className="max-w-3xl mx-auto px-4 py-12">
      <div className="p-6 border-2 border-dashed border-blue-300 rounded-xl bg-white">
        <p className="text-sm font-medium text-blue-500">SearchPage — Sprint 1</p>
        <p className="text-gray-400 text-sm mt-1">
          Query input → POST /api/v1/search → render answer + citations
        </p>
      </div>
    </div>
  );
}
