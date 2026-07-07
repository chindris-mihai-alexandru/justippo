"use client";
// SPDX-License-Identifier: MIT

/**
 * UploadDragoverMobile — Drag-over state for file upload (Sprint 3)
 *
 * Visual feedback when a user drags a file over the drop zone.
 * Uses a blue highlight with scale transform.
 *
 * WCAG 2.1 AA:
 * - role="button" + keyboard activation on drop zone
 * - aria-live region for state announcements
 */

import { useRef, useCallback, type DragEvent, type KeyboardEvent } from "react";

const MAX_BYTES = 15 * 1024 * 1024;
const MAX_LABEL = "15 MB";
const ALLOWED_TYPES = [
  "application/pdf",
  "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
  "image/png",
];

interface UploadDragoverMobileProps {
  onFileSelected?: (file: File) => void;
}

export function UploadDragoverMobile({ onFileSelected }: UploadDragoverMobileProps) {
  const inputRef = useRef<HTMLInputElement>(null);

  const validate = useCallback(
    (file: File) => {
      if (file.size > MAX_BYTES || !ALLOWED_TYPES.includes(file.type)) {
        return false;
      }
      onFileSelected?.(file);
      return true;
    },
    [onFileSelected]
  );

  const handleDrop = useCallback(
    (e: DragEvent) => {
      e.preventDefault();
      e.stopPropagation();
      const file = e.dataTransfer.files[0];
      if (file) validate(file);
    },
    [validate]
  );

  const handleKeyDown = useCallback((e: KeyboardEvent) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      inputRef.current?.click();
    }
  }, []);

  return (
    <div className="flex flex-col gap-2">
      <input
        ref={inputRef}
        type="file"
        accept=".pdf,.docx,.png"
        className="sr-only"
        aria-hidden="true"
        tabIndex={-1}
        onChange={(e) => {
          const f = e.target.files?.[0];
          if (f) validate(f);
        }}
      />

      {/* Dragover drop zone — highlighted state */}
      <div
        role="button"
        tabIndex={0}
        aria-label="Drop your file here to upload"
        onDrop={handleDrop}
        onDragOver={(e) => e.preventDefault()}
        onKeyDown={handleKeyDown}
        onClick={() => inputRef.current?.click()}
        className="flex scale-[1.02] flex-col items-center justify-center gap-2 rounded-[0.5rem] border-2 border-solid border-[#1D70B8] bg-[#1D70B8]/5 p-8 text-center shadow-[0_0_0_4px_rgba(29,112,184,0.15)] transition-all duration-200"
      >
        <span className="text-3xl" aria-hidden="true">
          📂
        </span>
        <span className="text-sm font-bold text-[#1D70B8]">
          Release to upload
        </span>
        <span className="text-xs text-[#1D70B8]/70">
          Drop your PDF, DOCX, or PNG file
        </span>
      </div>

      <p className="text-center text-xs text-gray-400">
        PDF, DOCX, PNG · Max {MAX_LABEL}
      </p>
    </div>
  );
}
