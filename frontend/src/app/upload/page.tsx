"use client";
// SPDX-License-Identifier: MIT

/**
 * Upload Page — Document Upload and Translation Trigger (Sprint 2)
 *
 * Flow: upload → OCR → translate → navigate to /exchange with results.
 */

import { useState } from "react";
import { useRouter } from "next/navigation";
import { DocumentUploader } from "@/components/document/DocumentUploader";
import { useAuthGuard } from "@/hooks/useAuthGuard";
import { uploadDocument, translateDocument } from "@/lib/api";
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
  | { phase: "translating"; file: File; targetLang: SupportedLanguage; documentId: string }
  | { phase: "done"; file: File; targetLang: SupportedLanguage; documentId: string }
  | { phase: "error"; file: File; targetLang: SupportedLanguage; message: string };

export default function UploadPage() {
  const router = useRouter();
  const [status, setStatus] = useState<UploadPageStatus>({ phase: "idle", targetLang: "en" });
  const { authGate } = useAuthGuard("/upload");

  if (authGate) return authGate;

  function handleLangChange(lang: SupportedLanguage) {
    setStatus((prev) => ({ ...prev, targetLang: lang }));
  }

  async function handleSubmit(file: File) {
    const targetLang = status.targetLang;
    setStatus({ phase: "uploading", file, targetLang });

    try {
      const uploadResult = await uploadDocument(file, targetLang);
      setStatus({ phase: "translating", file, targetLang, documentId: uploadResult.documentId });

      const translationJob = await translateDocument(
        uploadResult.documentId,
        targetLang,
        uploadResult.pages.map((p) => ({ page: p.page, text: p.text }))
      );

      if (translationJob.status === "failed") {
        throw new Error(translationJob.error || "Translation failed");
      }

      setStatus({ phase: "done", file, targetLang, documentId: uploadResult.documentId });

      sessionStorage.setItem(
        "evidence-eu-document-data",
        JSON.stringify({
          documentId: uploadResult.documentId,
          filename: file.name,
          targetLang,
          sourceLang: uploadResult.classification.languageCode,
          pageCount: uploadResult.pageCount,
          sourcePages: uploadResult.pages,
          translatedPages: translationJob.translatedPages ?? [],
        })
      );

      router.push(
        `/exchange?doc_id=${uploadResult.documentId}&target=${targetLang}` +
          `&pages=${uploadResult.pageCount}`
      );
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
          disabled={status.phase === "uploading" || status.phase === "translating"}
          aria-label="Select target translation language"
        >
          {TARGET_LANGUAGES.map(({ code, label }) => (
            <option key={code} value={code}>
              {label}
            </option>
          ))}
        </select>
      </div>

      {/* Uploader */}
      <DocumentUploader
        onSubmit={handleSubmit}
        onCancel={handleReset}
        isUploading={status.phase === "uploading" || status.phase === "translating"}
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
          Uploading and extracting text from &ldquo;{status.file.name}&rdquo;…
        </div>
      )}

      {status.phase === "translating" && (
        <div
          className="mt-6 p-4 border rounded bg-blue-50"
          aria-live="polite"
          data-testid="upload-status-translating"
        >
          <span className="mr-2" aria-hidden="true">
            ⏳
          </span>
          Translating to {status.targetLang.toUpperCase()}…
        </div>
      )}

      {status.phase === "done" && (
        <div
          className="mt-6 p-4 border rounded bg-green-50"
          aria-live="polite"
          role="status"
          data-testid="upload-status-done"
        >
          <p className="font-medium text-green-800">Document processed and translated</p>
          <p className="text-sm text-green-700">
            Document ID: <code>{status.documentId}</code>
          </p>
          <p className="text-sm text-green-700">
            Target language: {status.targetLang.toUpperCase()}
          </p>
          <p className="text-sm text-green-700 mt-2">Redirecting to document viewer…</p>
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
          <button type="button" className="mt-2 text-sm underline" onClick={handleReset}>
            Try again
          </button>
        </div>
      )}
    </main>
  );
}
