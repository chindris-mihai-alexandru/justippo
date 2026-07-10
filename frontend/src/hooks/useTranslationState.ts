"use client";

import { useState, useCallback } from "react";
import { translateDocument, type TranslateResponse } from "@/lib/api-generated";

type TranslationStatus = "empty" | "loading" | "success" | "error";

interface TranslationState {
  readonly status: TranslationStatus;
  readonly result: TranslateResponse | null;
  readonly error: string | null;
  readonly isTruncated: boolean;
  readonly translate: (
    documentId: string,
    sourceLang: string,
    targetLang: string,
    pages: readonly { page: number; text: string }[]
  ) => void;
  readonly reset: () => void;
}

export function useTranslationState(): TranslationState {
  const [status, setStatus] = useState<TranslationStatus>("empty");
  const [result, setResult] = useState<TranslateResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isTruncated, setIsTruncated] = useState(false);

  const translate = useCallback(
    async (
      documentId: string,
      sourceLang: string,
      targetLang: string,
      pages: readonly { page: number; text: string }[]
    ) => {
      setStatus("loading");
      setError(null);
      setIsTruncated(false);
      try {
        const res = await translateDocument({
          document_id: documentId,
          source_language: sourceLang,
          target_language: targetLang as "en" | "de" | "fr",
          preserve_layout: true,
          pages: pages as { page: number; text: string }[],
        });
        setResult(res);
        // Detect truncation by suffix heuristic
        const truncated =
          res.translated_pages?.some((p) => p.text.endsWith("[truncated for demo]")) ?? false;
        setIsTruncated(truncated);
        setStatus("success");
      } catch (err) {
        setError(err instanceof Error ? err.message : "Translation failed");
        setStatus("error");
      }
    },
    []
  );

  const reset = useCallback(() => {
    setStatus("empty");
    setResult(null);
    setError(null);
    setIsTruncated(false);
  }, []);

  return { status, result, error, isTruncated, translate, reset };
}
