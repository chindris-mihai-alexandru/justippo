"use client";
// SPDX-License-Identifier: MIT

/**
 * UploadProcessingMobile — Progress indicator during upload (Sprint 3)
 *
 * Displayed while a file is being uploaded/processed.
 * Shows an animated progress bar with status text.
 *
 * WCAG 2.1 AA:
 * - aria-busy="true" on progress region
 * - aria-live="polite" announces progress updates
 * - prefers-reduced-motion disables animations
 */

interface UploadProcessingMobileProps {
  filename: string;
  fileSize?: number;
  progress?: number; // 0-100, optional
  status?: "uploading" | "processing";
}

export function UploadProcessingMobile({
  filename,
  fileSize,
  progress,
  status = "uploading",
}: UploadProcessingMobileProps) {
  const sizeMB = fileSize ? (fileSize / (1024 * 1024)).toFixed(2) : null;

  return (
    <div className="flex flex-col gap-3">
      {/* Progress card */}
      <div
        aria-live="polite"
        aria-busy="true"
        className="rounded-[0.5rem] border border-[#1D70B8]/30 bg-[#1D70B8]/5 px-4 py-4"
      >
        <div className="mb-3 flex items-center gap-3">
          <span className="inline-block h-5 w-5 animate-spin rounded-full border-2 border-[#1D70B8]/30 border-t-[#1D70B8]" />
          <div className="min-w-0 flex-1">
            <p className="truncate text-sm font-semibold text-[#0f172a]">
              {status === "uploading" ? "Uploading" : "Processing"} {filename}
            </p>
            {sizeMB && (
              <p className="text-xs text-gray-500">{sizeMB} MB</p>
            )}
          </div>
        </div>

        {/* Progress bar */}
        {typeof progress === "number" ? (
          <div>
            <div className="mb-1 flex items-center justify-between">
              <span className="text-xs text-[#1D70B8]">
                {status === "uploading" ? "Uploading" : "Analyzing document"}
              </span>
              <span className="text-xs font-semibold text-[#1D70B8]">
                {Math.min(100, Math.max(0, progress))}%
              </span>
            </div>
            <div className="overflow-hidden rounded-full bg-[#1D70B8]/10">
              <div
                className="h-1.5 rounded-full bg-[#1D70B8] transition-all duration-300"
                style={{ width: `${Math.min(100, Math.max(0, progress))}%` }}
              />
            </div>
          </div>
        ) : (
          /* Indeterminate progress bar */
          <div className="overflow-hidden rounded-full bg-[#1D70B8]/10">
            <div
              className="h-1.5 rounded-full bg-[#1D70B8]"
              style={{
                width: "30%",
                animation: "uploadShimmer 1.5s ease-in-out infinite",
              }}
            />
          </div>
        )}
      </div>

      <style jsx>{`
        @keyframes uploadShimmer {
          0% {
            transform: translateX(-100%);
          }
          100% {
            transform: translateX(400%);
          }
        }
        @media (prefers-reduced-motion: reduce) {
          @keyframes uploadShimmer {
            0%,
            100% {
              transform: translateX(0);
              opacity: 0.6;
            }
          }
        }
      `}</style>

      {/* Status details */}
      <div className="flex flex-col items-center text-center">
        <p className="text-xs text-gray-500">
          {status === "uploading"
            ? "Your file is being securely uploaded. Do not close this page."
            : "Analyzing document content with OCR. This may take a moment."}
        </p>
      </div>
    </div>
  );
}
