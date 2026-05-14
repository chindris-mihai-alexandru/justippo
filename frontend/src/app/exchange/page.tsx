/**
 * Exchange Page — Cross-Border Document Exchange via Matrix (Sprint 3)
 *
 * Purpose: Secure document sharing interface. Creates a Matrix room,
 * invites a recipient by Matrix ID, and shares an E2EE-encrypted document.
 *
 * FEATURE FLAGGED — only rendered when NEXT_PUBLIC_ENABLE_MATRIX_EXCHANGE=true
 *
 * TODO: Sprint 3 — Matrix room creation form
 * TODO: Sprint 3 — recipient Matrix ID input
 * TODO: Sprint 3 — document selector from uploaded documents
 * TODO: Sprint 3 — exchange status and audit trail viewer
 */

export default function ExchangePage() {
  return (
    <div className="max-w-3xl mx-auto px-4 py-12">
      <div className="p-6 border-2 border-dashed border-purple-300 rounded-xl bg-white">
        <p className="text-sm font-medium text-purple-500">ExchangePage — Sprint 3</p>
        <p className="text-gray-400 text-sm mt-1">
          Matrix E2EE document exchange — cross-border secure sharing
        </p>
      </div>
    </div>
  );
}
