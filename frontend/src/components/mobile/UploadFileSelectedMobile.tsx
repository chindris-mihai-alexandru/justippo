"use client";
// SPDX-License-Identifier: MIT

/**
 * UploadFileSelectedMobile — File confirmation before submit (Sprint 3)
 *
 * Displayed after a valid file is selected but before upload.
 * Shows file details and Submit/Cancel actions.
 *
 * WCAG 2.1 AA:
 * - File info announced via aria-label
 * - Submit button has descriptive aria-label
 */

interface UploadFileSelectedMobileProps {
  file: File;
  onSubmit?: (file: File) => void;
  onCancel?: () => void;
}

export function UploadFileSelectedMobile({
  file,
  onSubmit,
  onCancel,
}: UploadFileSelectedMobileProps) {
  const sizeMB = (file.size / (1024 * 1024)).toFixed(2);
  const ext = file.name.split(".").pop()?.toUpperCase() || "FILE";

  return (
    <div className="flex flex-col gap-3">
      {/* File confirmation card */}
      <div
        className="flex items-center gap-3 rounded-[0.5rem] border border-[#00703C]/30 bg-[#00703C]/5 px-4 py-3"
        aria-label={`Selected file: ${file.name}, ${sizeMB} megabytes`}
      >
        {/* File type icon */}
        <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded bg-[#00703C]/10 text-xs font-bold text-[#00703C]">
          {ext}
        </div>
        <div className="min-w-0 flex-1">
          <p className="truncate text-sm font-semibold text-[#0f172a]">
            {file.name}
          </p>
          <p className="text-xs text-gray-500">{sizeMB} MB · Ready to upload</p>
        </div>
        <span className="text-lg" aria-hidden="true">✅</span>
      </div>

      {/* Drop zone — selected state (non-interactive) */}
      <div className="flex flex-col items-center justify-center gap-1 rounded-[0.5rem] border-2 border-solid border-[#00703C]/30 bg-[#00703C]/5 p-6 text-center">
        <span className="text-2xl" aria-hidden="true">✅</span>
        <span className="text-sm font-semibold text-[#00703C]">
          File selected
        </span>
        <span className="text-xs text-[#00703C]/70">
          {file.name}
        </span>
      </div>

      {/* Actions */}
      <div className="flex gap-2">
        <button
          type="button"
          onClick={() => onSubmit?.(file)}
          className="flex-1 rounded-[0.25rem] bg-[#1D70B8] px-4 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-[#155d99]"
          aria-label={`Upload ${file.name} for analysis`}
        >
          Upload for Analysis
        </button>
        <button
          type="button"
          onClick={onCancel}
          className="rounded-[0.25rem] border border-gray-300 bg-white px-4 py-2.5 text-sm font-semibold text-gray-600 transition-colors hover:bg-gray-50"
        >
          Cancel
        </button>
      </div>

      <p className="text-center text-xs text-gray-400">
        PDF, DOCX, PNG · Max 15 MB
      </p>
    </div>
  );
}
