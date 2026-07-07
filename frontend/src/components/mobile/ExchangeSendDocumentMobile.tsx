"use client";
// SPDX-License-Identifier: MIT

/**
 * ExchangeSendDocumentMobile — File upload within exchange context (Sprint 3)
 *
 * Simplified document upload for the exchange flow.
 * File is validated client-side before any network call.
 *
 * WCAG 2.1 AA:
 * - aria-live="assertive" on error region
 * - role="alert" for AT fallback
 * - Drop zone has role="button" + keyboard activation
 */

import { useState, useRef, useCallback, type DragEvent, type KeyboardEvent } from "react";

const MAX_BYTES = 15 * 1024 * 1024;
const MAX_LABEL = "15 MB";
const ALLOWED_TYPES = [
  "application/pdf",
  "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
  "image/png",
];

interface ExchangeSendDocumentMobileProps {
  onSend?: (file: File) => void;
  onCancel?: () => void;
  isSending?: boolean;
}

export function ExchangeSendDocumentMobile({
  onSend,
  onCancel,
  isSending = false,
}: ExchangeSendDocumentMobileProps) {
  const [status, setStatus] = useState<"idle" | "dragover" | "selected" | "sending" | "error">(
    "idle"
  );
  const [file, setFile] = useState<File | null>(null);
  const [errorMsg, setErrorMsg] = useState("");
  const inputRef = useRef<HTMLInputElement>(null);

  const validateAndSet = useCallback((f: File) => {
    if (f.size > MAX_BYTES) {
      const sizeMB = (f.size / (1024 * 1024)).toFixed(1);
      setErrorMsg(`${f.name} is ${sizeMB} MB — exceeds ${MAX_LABEL} limit.`);
      setStatus("error");
      return;
    }
    if (!ALLOWED_TYPES.includes(f.type)) {
      setErrorMsg(`${f.name} is not a supported file type.`);
      setStatus("error");
      return;
    }
    setFile(f);
    setStatus("selected");
  }, []);

  const handleDragOver = useCallback((e: DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setStatus("dragover");
  }, []);

  const handleDragLeave = useCallback((e: DragEvent) => {
    e.preventDefault();
    setStatus("idle");
  }, []);

  const handleDrop = useCallback(
    (e: DragEvent) => {
      e.preventDefault();
      e.stopPropagation();
      const f = e.dataTransfer.files[0];
      if (f) validateAndSet(f);
    },
    [validateAndSet]
  );

  const handleKeyDown = useCallback((e: KeyboardEvent) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      inputRef.current?.click();
    }
  }, []);

  const handleSend = useCallback(() => {
    if (!file || status !== "selected") return;
    setStatus("sending");
    onSend?.(file);
  }, [file, status, onSend]);

  const handleReset = useCallback(() => {
    setStatus("idle");
    setFile(null);
    setErrorMsg("");
    if (inputRef.current) inputRef.current.value = "";
  }, []);

  const isIdle = status === "idle" || status === "dragover";
  const isSelected = status === "selected";
  const isSendingState = status === "sending" || isSending;
  const hasError = status === "error";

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
          if (f) validateAndSet(f);
        }}
      />

      {/* Drop zone */}
      <div
        role="button"
        tabIndex={0}
        aria-label="Drag and drop a file or press Enter to browse"
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onKeyDown={handleKeyDown}
        onClick={() => inputRef.current?.click()}
        className={`
          flex flex-col items-center justify-center gap-2 rounded-[0.5rem] border-2 border-dashed p-6 text-center transition-all duration-200
          ${status === "dragover" ? "scale-[1.02] border-[#1D70B8] bg-[#1D70B8]/5 shadow-[0_0_0_4px_rgba(29,112,184,0.15)]" : ""}
          ${isSelected || isSendingState ? "border-[#00703C] bg-[#00703C]/5" : ""}
          ${hasError ? "border-[#D4351C] bg-[#D4351C]/5" : ""}
          ${isIdle && !hasError && !isSelected ? "border-gray-300 bg-gray-50 hover:border-[#1D70B8] hover:bg-[#1D70B8]/5" : ""}
        `}
      >
        {isIdle && !hasError && (
          <>
            <span className="text-2xl" aria-hidden="true">
              {status === "dragover" ? "📂" : "📎"}
            </span>
            <span className="text-sm font-semibold text-[#0f172a]">
              {status === "dragover" ? "Release to upload" : "Drag & drop your file"}
            </span>
            <span className="text-xs text-gray-500">or tap to browse</span>
          </>
        )}

        {isSelected && file && (
          <>
            <span className="text-2xl" aria-hidden="true">
              ✅
            </span>
            <span className="text-sm font-semibold font-mono text-[#0f172a] break-all">
              {file.name}
            </span>
            <span className="text-xs text-gray-500">
              {(file.size / (1024 * 1024)).toFixed(2)} MB
            </span>
          </>
        )}

        {isSendingState && file && (
          <>
            <span className="inline-block h-5 w-5 animate-spin rounded-full border-2 border-[#00703C]/30 border-t-[#00703C]" />
            <span className="text-sm font-semibold text-[#00703C]">Sending {file.name}…</span>
          </>
        )}
      </div>

      {/* Constraints */}
      <p className="text-center text-xs text-gray-400">PDF, DOCX, PNG · Max {MAX_LABEL}</p>

      {/* Error */}
      {hasError && (
        <div
          role="alert"
          aria-live="assertive"
          className="flex items-start gap-2 rounded-[0.25rem] border border-[#D4351C]/30 bg-[#D4351C]/5 px-3 py-2"
        >
          <span className="text-sm" aria-hidden="true">
            ⚠️
          </span>
          <div className="min-w-0 flex-1">
            <p className="text-xs font-semibold text-[#D4351C]">{errorMsg}</p>
            <p className="mt-0.5 text-xs text-[#D4351C]/80">
              Accepted: PDF, DOCX, PNG under {MAX_LABEL}
            </p>
          </div>
          <button
            type="button"
            onClick={handleReset}
            className="shrink-0 rounded bg-[#D4351C] px-2 py-1 text-xs font-semibold text-white hover:bg-[#D4351C]/90"
          >
            Try again
          </button>
        </div>
      )}

      {/* Actions */}
      {isSelected && (
        <div className="flex gap-2">
          <button
            type="button"
            onClick={handleSend}
            disabled={isSendingState}
            className="flex-1 rounded-[0.25rem] bg-[#1D70B8] px-4 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-[#155d99] disabled:cursor-not-allowed disabled:opacity-50"
          >
            Send to room
          </button>
          <button
            type="button"
            onClick={() => {
              handleReset();
              onCancel?.();
            }}
            disabled={isSendingState}
            className="rounded-[0.25rem] border border-gray-300 bg-white px-4 py-2.5 text-sm font-semibold text-gray-600 transition-colors hover:bg-gray-50 disabled:opacity-50"
          >
            Cancel
          </button>
        </div>
      )}
    </div>
  );
}
