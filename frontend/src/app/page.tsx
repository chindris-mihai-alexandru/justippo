/**
 * Home Page — EvidenceEU Landing / Search Entry Point (Sprint 1)
 *
 * Purpose: Root page that renders the primary search interface.
 * Sprint 1 delivers the basic search input and results list.
 * Sprint 2 adds SSE streaming and document upload entry point.
 */

// TODO: Sprint 1 — implement search page layout with hero + search bar
// TODO: Sprint 2 — add SSE streaming progress indicator

export default function HomePage() {
  return (
    <main className="min-h-screen bg-gray-50">
      <div className="max-w-4xl mx-auto px-4 py-16">
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">EvidenceEU</h1>
          <p className="text-xl text-gray-600">
            Multilingual Document Intelligence for Cross-Border Europe
          </p>
        </div>
        <div className="p-8 border-2 border-dashed border-blue-300 rounded-xl bg-white text-center">
          <p className="text-sm text-blue-500 font-medium">SearchPage — Sprint 1</p>
          <p className="text-gray-400 text-sm mt-2">
            Multilingual search interface with SSE streaming results
          </p>
        </div>
      </div>
    </main>
  );
}
