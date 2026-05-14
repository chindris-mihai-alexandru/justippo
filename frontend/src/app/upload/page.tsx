/**
 * Upload Page — Document Upload and Translation Trigger (Sprint 2)
 *
 * Purpose: Allows users to upload a PDF or scanned document,
 * select source and target languages, and initiate the
 * BabelDOC layout-preserving translation pipeline.
 *
 * TODO: Sprint 2 — file drag-and-drop upload zone
 * TODO: Sprint 2 — language pair selector (source auto-detect or manual)
 * TODO: Sprint 2 — translation progress indicator (polling /translate/status)
 * TODO: Sprint 2 — download button for translated PDF
 */

export default function UploadPage() {
  return (
    <div className="max-w-3xl mx-auto px-4 py-12">
      <div className="p-6 border-2 border-dashed border-orange-300 rounded-xl bg-white">
        <p className="text-sm font-medium text-orange-500">UploadPage — Sprint 2</p>
        <p className="text-gray-400 text-sm mt-1">
          PDF upload → OCR → BabelDOC translation → download layout-preserved output
        </p>
      </div>
    </div>
  );
}
