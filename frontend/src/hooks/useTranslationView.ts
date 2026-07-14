"use client";

import { useCallback, useEffect, useMemo, useState, type ChangeEvent } from "react";
import { useTranslate } from "./useTranslate";
import { useIsClient } from "./useIsClient";
import {
  TRANSLATION_ERROR_COPY,
  TRANSLATION_SAMPLE_FILENAME,
  TRANSLATION_SAMPLE_RESULT,
  TRANSLATION_SAMPLE_SOURCE_PAGES,
} from "@/data/mockData";
import type { TranslateResponse } from "@/lib/api-generated";
import { isTranslationTruncated } from "@/lib/translation-truncation";
import { TARGET_LANGUAGE_OPTIONS } from "@/lib/language-codes";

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

const FORCED_ERROR_MESSAGE = TRANSLATION_ERROR_COPY.unavailable;

function readDocumentData(isClient: boolean): DocumentData {
  if (!isClient || typeof window === "undefined") return EMPTY_DOCUMENT;
  try {
    const raw = sessionStorage.getItem("evidence-eu-document-data");
    return raw ? { ...EMPTY_DOCUMENT, ...JSON.parse(raw) } : EMPTY_DOCUMENT;
  } catch {
    return EMPTY_DOCUMENT;
  }
}

export type DocumentViewerState = "loading" | "success" | "error" | "empty";

interface UseTranslationViewOptions {
  readonly forcedState?: DocumentViewerState;
}

interface TranslationViewState {
  readonly viewState: DocumentViewerState;
  readonly result: TranslateResponse | null;
  readonly error: string | null;
  readonly isTruncated: boolean;
  readonly reset: () => void;
  readonly filename: string;
  readonly sourcePages: readonly SourcePage[];
  readonly sourceLang: string;
  readonly targetLang: string;
  readonly languageOptions: typeof TARGET_LANGUAGE_OPTIONS;
  readonly handleLanguageChange: (e: ChangeEvent<HTMLSelectElement>) => void;
  readonly onUploadClick: () => void;
}

/**
 * Controller hook for TranslationView / DocumentViewer: reads the uploaded
 * document from sessionStorage after hydration, auto-translates it, and manages
 * the target-language selection.
 */
export function useTranslationView({
  forcedState,
}: Readonly<UseTranslationViewOptions> = {}): TranslationViewState {
  const { status, result, error, isTruncated, reset, translate } = useTranslate();
  const isClient = useIsClient();
  const [targetLang, setTargetLang] = useState("de");

  const documentData = readDocumentData(isClient);
  const liveFilename = documentData.filename || "Document";
  const liveSourcePages = useMemo(() => documentData.sourcePages || [], [documentData.sourcePages]);
  const documentId = documentData.documentId || "";
  const liveSourceLang = documentData.sourceLang || "en";

  useEffect(() => {
    if (forcedState) {
      return;
    }
    if (isClient && documentId && liveSourcePages.length > 0 && status === "empty") {
      translate(documentId, liveSourceLang, targetLang, liveSourcePages);
    }
  }, [
    forcedState,
    isClient,
    documentId,
    liveSourcePages,
    liveSourceLang,
    targetLang,
    status,
    translate,
  ]);

  const handleLanguageChange = useCallback(
    (e: ChangeEvent<HTMLSelectElement>) => {
      const newLang = e.target.value;
      setTargetLang(newLang);
      if (!forcedState && documentId && liveSourcePages.length > 0) {
        translate(documentId, liveSourceLang, newLang, liveSourcePages);
      }
    },
    [forcedState, translate, documentId, liveSourceLang, liveSourcePages]
  );

  const onUploadClick = useCallback(() => {
    window.location.href = "/upload";
  }, []);

  const liveViewState: DocumentViewerState = status === "empty" ? "empty" : status;
  const viewState = forcedState ?? liveViewState;

  const filename = forcedState === "success" ? TRANSLATION_SAMPLE_FILENAME : liveFilename;
  const sourcePages = forcedState === "success" ? TRANSLATION_SAMPLE_SOURCE_PAGES : liveSourcePages;
  const sourceLang = forcedState === "success" ? "de" : liveSourceLang;
  const resolvedTargetLang = forcedState === "success" ? "en" : targetLang;
  const resolvedResult =
    forcedState === "success"
      ? (TRANSLATION_SAMPLE_RESULT as unknown as TranslateResponse)
      : result;
  const resolvedError = forcedState === "error" ? FORCED_ERROR_MESSAGE : error;
  const resolvedTruncated =
    forcedState === "success"
      ? TRANSLATION_SAMPLE_RESULT.translated_pages != null &&
        isTranslationTruncated(TRANSLATION_SAMPLE_RESULT as unknown as TranslateResponse)
      : isTruncated;

  return {
    viewState,
    result: resolvedResult,
    error: resolvedError,
    isTruncated: resolvedTruncated,
    reset,
    filename,
    sourcePages,
    sourceLang,
    targetLang: resolvedTargetLang,
    languageOptions: TARGET_LANGUAGE_OPTIONS,
    handleLanguageChange,
    onUploadClick,
  };
}
