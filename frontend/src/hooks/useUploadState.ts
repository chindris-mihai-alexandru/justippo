"use client";

import { useState, useCallback, useRef, useEffect } from "react";
import { uploadDocument, type UploadResponse } from "@/lib/api-generated";

type UploadStatus = "empty" | "loading" | "success" | "error";
type SourceLanguage = "en" | "de" | "fr";

const SUPPORTED_SOURCE_LANGUAGES: readonly SourceLanguage[] = ["en", "de", "fr"];

function normalizeSourceLanguage(languageCode?: string): SourceLanguage {
  return SUPPORTED_SOURCE_LANGUAGES.includes(languageCode as SourceLanguage)
    ? (languageCode as SourceLanguage)
    : "en";
}

interface UploadState {
  readonly status: UploadStatus;
  readonly result: UploadResponse | null;
  readonly error: string | null;
  readonly upload: (file: File, targetLang: string) => void;
  readonly reset: () => void;
}

export function useUploadState(): UploadState {
  const [status, setStatus] = useState<UploadStatus>("empty");
  const [result, setResult] = useState<UploadResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const mountedRef = useRef(true);

  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
    };
  }, []);

  const upload = useCallback(async (file: File, targetLang: string) => {
    setStatus("loading");
    setError(null);
    try {
      const res = await uploadDocument(file, targetLang);
      if (mountedRef.current) {
        setResult(res);
        setStatus("success");
        try {
          sessionStorage.setItem(
            "evidence-eu-document-data",
            JSON.stringify({
              filename: file.name,
              sourcePages: res.pages.map((p) => ({ page: p.page, text: p.text })),
              documentId: res.doc_id,
              sourceLang: normalizeSourceLanguage(res.classification?.language_code),
            })
          );
        } catch (e) {
          console.error("Failed to save document data", e);
        }
      }
    } catch (err) {
      if (mountedRef.current) {
        setError(err instanceof Error ? err.message : "Upload failed");
        setStatus("error");
      }
    }
  }, []);

  const reset = useCallback(() => {
    setStatus("empty");
    setResult(null);
    setError(null);
  }, []);

  return { status, result, error, upload, reset };
}
