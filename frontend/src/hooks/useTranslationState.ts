"use client";

import { useState, useCallback, useRef, useEffect } from "react";
import { translateDocument, type TranslateResponse } from "@/lib/api-generated";

type TranslationStatus = "empty" | "loading" | "success" | "error";
type TargetLanguage = "en" | "de" | "fr";

const VALID_LANGUAGES: readonly TargetLanguage[] = ["en", "de", "fr"];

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
  const mountedRef = useRef(true);

  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
    };
  }, []);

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
        const validLang = VALID_LANGUAGES.includes(targetLang as TargetLanguage)
          ? (targetLang as TargetLanguage)
          : "de";
        const res = await translateDocument({
          document_id: documentId,
          source_language: sourceLang,
          target_language: validLang,
          preserve_layout: true,
          pages: [...pages],
        });
        if (mountedRef.current) {
          setResult(res);
          const truncated =
            res.translated_pages?.some((p) => p.text.endsWith("[truncated for demo]")) ?? false;
          setIsTruncated(truncated);
          setStatus("success");
        }
      } catch (err) {
        if (mountedRef.current) {
          setError(err instanceof Error ? err.message : "Translation failed");
          setStatus("error");
        }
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
