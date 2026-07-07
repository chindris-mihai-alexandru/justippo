"use client";
// SPDX-License-Identifier: MIT

/**
 * UploadErrorMobile — Error state with retry button (Sprint 3)
 *
 * Displayed when file validation fails or upload errors.
 * Shows the error details and a prominent retry action.
 *
 * WCAG 2.1 AA:
 * - role="alert" + aria-live="assertive" on error region
 * - Retry button is keyboard accessible with visible focus
 */

interface UploadErrorMobileProps {
  message: string;
  hint?: string;
  onRetry?: () => void;
}

export function UploadErrorMobile({
  message,
  hint = "Please check your file and try again.",
  onRetry,
}: UploadErrorMobileProps) {
  return (
    <div className="flex flex-col gap-3">
      {/* Error banner */}
      <div
        role="alert"
        aria-live="assertive"
        className="flex items-start gap-3 rounded-[0.5rem] border border-[#D4351C]/30 bg-[#D4351C]/5 px-4 py-3"
      >
        <span className="mt-0.5 text-sm" aria-hidden="true">⚠️</span>
        <div className="min-w-0 flex-1">
          <p className="text-sm font-semibold text-[#D4351C]">{message}</p>
          <p className="mt-0.5 text-xs text-[#D4351C]/80">{hint}</p>
        </div>
      </div>

      {/* Drop zone — error state */}
      <div className="flex flex-col items-center justify-center gap-2 rounded-[0.5rem] border-2 border-dashed border-[#D4351C]/40 bg-[#D4351C]/5 p-8 text-center">
        <span className="text-3xl opacity-60" aria-hidden="true">
          ❌
        </span>
        <span className="text-sm font-semibold text-[#D4351C]">
          Upload failed
        </span>
        <span className="max-w-[28ch] text-xs text-[#D4351C]/70">
          {hint}
        </span>
      </div>

      {/* Retry button */}
      {onRetry && (
        <button
          type="button"
          onClick={onRetry}
          className="w-full rounded-[0.25rem] border border-[#D4351C] bg-white px-4 py-2.5 text-sm font-semibold text-[#D4351C] transition-colors hover:bg-[#D4351C]/5"
        >
          Try again
        </button>
      )}

      <p className="text-center text-xs text-gray-400">
        PDF, DOCX, PNG · Max 15 MB
      </p>
    </div>
  );
}
