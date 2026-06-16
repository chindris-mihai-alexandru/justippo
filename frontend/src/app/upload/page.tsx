"use client";

/**
 * Upload Page — Document Upload and Translation Trigger (Sprint 2)
 *
 * Purpose: Allows users to upload a PDF or scanned document,
 * select source and target languages, and initiate the
 * BabelDOC layout-preserving translation pipeline.
 *
 * Implemented for E2E testability (Task 4 / #36):
 * - Renders DocumentUploader for client-side validation and file selection.
 * - Adds target-language selector wired to the upload form.
 * - Calls uploadDocument() from lib/api.ts when the user submits.
 * - Shows processing status and a mocked translation preview.
 *
 * Remaining work (after Task #19 frontend–backend connection closes):
 * - Replace uploadDocument() stub with a real multipart POST to /api/v1/documents/.
 * - Poll /api/v1/documents/{id} for OCR + translation status.
 * - Add download button for translated PDF once Sprint 3 R2 storage is ready.
 */

import { useState } from "react";
import { DocumentUploader } from "@/components/document/DocumentUploader";
import { uploadDocument } from "@/lib/api";
import type { SupportedLanguage } from "@/types";

const TARGET_LANGUAGES: { code: SupportedLanguage; label: string }[] = [
  { code: "en", label: "English" },
  { code: "de", label: "German" },
  { code: "fr", label: "French" },
];

type UploadPageStatus =
  | { phase: "idle"; targetLang: SupportedLanguage }
  | { phase: "selected"; file: File; targetLang: SupportedLanguage }
  | { phase: "uploading"; file: File; targetLang: SupportedLanguage }
  | { phase: "done"; file: File; targetLang: SupportedLanguage; documentId: string }
  | { phase: "error"; file: File; targetLang: SupportedLanguage; message: string };

export default function UploadPage() {
  const [status, setStatus] = useState<UploadPageStatus>({ phase: "idle", targetLang: "en" });

  function handleLangChange(lang: SupportedLanguage) {
    setStatus((prev) => ({ ...prev, targetLang: lang }));
  }

  async function handleSubmit(file: File) {
    const targetLang = status.targetLang;
    setStatus({ phase: "uploading", file, targetLang });

    try {
      // TODO: #19 — uploadDocument() currently throws; replace with real API client.
      const { documentId } = await uploadDocument(file, targetLang);
      setStatus({ phase: "done", file, targetLang, documentId });
    } catch (err) {
      setStatus({
        phase: "error",
        file,
        targetLang,
        message: err instanceof Error ? err.message : "Upload failed",
      });
    }
  }

  function handleReset() {
    setStatus({ phase: "idle", targetLang: status.targetLang });
  }

  return (
    <main id="main-content" className="max-w-3xl mx-auto px-4 py-12">
      <h1 className="text-2xl font-semibold mb-4">Upload document</h1>
      <p className="text-gray-600 mb-6">
        PDF, DOCX, or PNG → OCR text extraction → layout-preserving translation.
      </p>

      {/* Language selector */}
      <div className="mb-6">
        <label htmlFor="upload-target-lang" className="block text-sm font-medium mb-1">
          Target language
        </label>
        <select
          id="upload-target-lang"
          data-testid="upload-target-lang"
          className="border rounded px-3 py-2"
          value={status.targetLang}
          onChange={(e) => handleLangChange(e.target.value as SupportedLanguage)}
          disabled={status.phase === "uploading"}
          aria-label="Select target translation language"
        >
          {TARGET_LANGUAGES.map(({ code, label }) => (
            <option key={code} value={code}>
              {label}
            </option>
          ))}
        </select>
      </div>

      {/* Uploader — component manages its own drop zone / file input */}
      <DocumentUploader
        onSubmit={handleSubmit}
        onCancel={handleReset}
        isUploading={status.phase === "uploading"}
      />

      {/* Status regions */}
      {status.phase === "uploading" && (
        <div
          className="mt-6 p-4 border rounded bg-blue-50"
          aria-live="polite"
          data-testid="upload-status-uploading"
        >
          <span className="mr-2" aria-hidden="true">
            ⏳
          </span>
          Uploading and extracting text from “{status.file.name}”…
        </div>
      )}

      {status.phase === "done" && (
        <div
          className="mt-6 p-4 border rounded bg-green-50"
          aria-live="polite"
          role="status"
          data-testid="upload-status-done"
        >
          <p className="font-medium text-green-800">Document processed</p>
          <p className="text-sm text-green-700">
            Document ID: <code>{status.documentId}</code>
          </p>
          <p className="text-sm text-green-700">
            Target language: {status.targetLang.toUpperCase()}
          </p>
          {/* TODO: #19 + Sprint 3 — add download button and link to /exchange/{documentId} */}
        </div>
      )}

      {status.phase === "error" && (
        <div
          className="mt-6 p-4 border rounded bg-red-50"
          role="alert"
          aria-live="assertive"
          data-testid="upload-status-error"
        >
          <p className="font-medium text-red-800">Upload failed</p>
          <p className="text-sm text-red-700">{status.message}</p>
          <button
            type="button"
            className="mt-2 text-sm underline"
            onClick={handleReset}
          >
            Try again
          </button>
        </div>
      )}
    </main>
  );
}
