"use client";

import { useCallback, useEffect, useMemo, useState, type ChangeEvent } from "react";
import { useTranslationState } from "./useTranslationState";
import { useIsClient } from "./useIsClient";

interface SourcePage {
  page: number;
  text: string;
}

interface DocumentData {
  filename: string;
  sourcePages: SourcePage[];
  documentId: string;
  sourceLang: string;
}

const EMPTY_DOCUMENT: DocumentData = {
  filename: "Document",
  sourcePages: [],
  documentId: "",
  sourceLang: "en",
};

function readDocumentData(isClient: boolean): DocumentData {
  if (!isClient || typeof window === "undefined") return EMPTY_DOCUMENT;
  try {
    const raw = sessionStorage.getItem("evidence-eu-document-data");
    return raw ? { ...EMPTY_DOCUMENT, ...JSON.parse(raw) } : EMPTY_DOCUMENT;
  } catch {
    return EMPTY_DOCUMENT;
  }
}

type TranslationState = ReturnType<typeof useTranslationState>;

interface TranslationViewState {
  readonly status: TranslationState["status"];
  readonly result: TranslationState["result"];
  readonly error: TranslationState["error"];
  readonly isTruncated: TranslationState["isTruncated"];
  readonly reset: TranslationState["reset"];
  readonly filename: string;
  readonly sourcePages: readonly SourcePage[];
  readonly targetLang: string;
  readonly handleLanguageChange: (e: ChangeEvent<HTMLSelectElement>) => void;
}

/**
 * Controller hook for TranslationView: reads the uploaded document from
 * sessionStorage after hydration, auto-translates it, and manages the
 * target-language selection.
 */
export function useTranslationView(): TranslationViewState {
  const { status, result, error, isTruncated, reset, translate } = useTranslationState();
  const isClient = useIsClient();
  const [targetLang, setTargetLang] = useState("de");

  const documentData = readDocumentData(isClient);
  const filename = documentData.filename || "Document";
  const sourcePages = useMemo(() => documentData.sourcePages || [], [documentData.sourcePages]);
  const documentId = documentData.documentId || "";
  const sourceLang = documentData.sourceLang || "en";

  useEffect(() => {
    if (isClient && documentId && sourcePages.length > 0 && status === "empty") {
      translate(documentId, sourceLang, targetLang, sourcePages);
    }
  }, [isClient, documentId, sourcePages, sourceLang, targetLang, status, translate]);

  const handleLanguageChange = useCallback(
    (e: ChangeEvent<HTMLSelectElement>) => {
      const newLang = e.target.value;
      setTargetLang(newLang);
      if (documentId && sourcePages.length > 0) {
        translate(documentId, sourceLang, newLang, sourcePages);
      }
    },
    [translate, documentId, sourceLang, sourcePages]
  );

  return {
    status,
    result,
    error,
    isTruncated,
    reset,
    filename,
    sourcePages,
    targetLang,
    handleLanguageChange,
  };
}
