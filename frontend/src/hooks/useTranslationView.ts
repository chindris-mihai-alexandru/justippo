"use client";

import { useCallback, useEffect, useMemo, useState, type ChangeEvent } from "react";
import { useRouter } from "next/navigation";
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
import {
  readUploadSession,
  updateUploadSessionTargetLanguage,
  type UploadSessionData,
} from "@/lib/upload-session";

interface SourcePage {
  page: number;
  text: string;
}

export interface SourceSection {
  readonly page: number;
  readonly index: number;
  readonly text: string;
}

const EMPTY_DOCUMENT: UploadSessionData = {
  filename: "Document",
  sourcePages: [],
  documentId: "",
  sourceLang: "en",
  targetLang: "de",
};
const EMPTY_SOURCE_PAGES: readonly SourcePage[] = [];

const FORCED_ERROR_MESSAGE = TRANSLATION_ERROR_COPY.unavailable;

export type DocumentViewerState = "loading" | "success" | "error" | "empty";
export type TranslationResultMode = "translation" | "compare";

interface UseTranslationViewOptions {
  readonly forcedState?: DocumentViewerState;
  readonly initialResultMode?: TranslationResultMode;
}

interface TranslationViewState {
  readonly viewState: DocumentViewerState;
  readonly result: TranslateResponse | null;
  readonly error: string | null;
  readonly isTruncated: boolean;
  readonly reset: () => void;
  readonly filename: string;
  readonly sourcePages: readonly SourcePage[];
  readonly sourceSections: readonly SourceSection[];
  readonly sourceLang: string;
  readonly targetLang: string;
  readonly resultMode: TranslationResultMode;
  readonly languageOptions: typeof TARGET_LANGUAGE_OPTIONS;
  readonly handleLanguageChange: (e: ChangeEvent<HTMLSelectElement>) => void;
  readonly onShowTranslation: () => void;
  readonly onShowComparison: () => void;
  readonly onUploadClick: () => void;
}

/**
 * Controller hook for TranslationView / DocumentViewer: reads the uploaded
 * document from sessionStorage after hydration, auto-translates it, and manages
 * the target-language selection.
 */
export function useTranslationView({
  forcedState,
  initialResultMode = "translation",
}: Readonly<UseTranslationViewOptions> = {}): TranslationViewState {
  const { status, result, error, isTruncated, reset, translate } = useTranslate();
  const isClient = useIsClient();
  const router = useRouter();
  const [targetLang, setTargetLang] = useState("de");
  const [resultMode, setResultMode] = useState<TranslationResultMode>(initialResultMode);
  const [documentData, setDocumentData] = useState<UploadSessionData>(EMPTY_DOCUMENT);

  const liveFilename = documentData.filename || "Document";
  const liveSourcePages = documentData.sourcePages || EMPTY_SOURCE_PAGES;
  const documentId = documentData.documentId || "";
  const liveSourceLang = documentData.sourceLang || "en";
  const liveSourceSections = useMemo(
    () =>
      liveSourcePages.flatMap((page) => {
        const sections = page.text
          .replace(/\r\n?/g, "\n")
          .split(/\n\s*\n+/)
          .map((section) => section.replace(/\s*\n\s*/g, " ").trim())
          .filter(Boolean);
        return (sections.length > 0 ? sections : [page.text]).map((text, index) => ({
          page: page.page,
          index,
          text,
        }));
      }),
    [liveSourcePages]
  );

  useEffect(() => {
    if (isClient && !forcedState) {
      const session = readUploadSession();
      setDocumentData(session);
      setTargetLang(session.targetLang);
    }
  }, [forcedState, isClient]);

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
      updateUploadSessionTargetLanguage(newLang);
      if (!forcedState && documentId && liveSourcePages.length > 0) {
        translate(documentId, liveSourceLang, newLang, liveSourcePages);
      }
    },
    [forcedState, translate, documentId, liveSourceLang, liveSourcePages]
  );

  const onUploadClick = useCallback(() => {
    router.push("/translation?start=upload");
  }, [router]);

  const onShowTranslation = useCallback(() => setResultMode("translation"), []);
  const onShowComparison = useCallback(() => setResultMode("compare"), []);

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
    sourceSections: liveSourceSections,
    sourceLang,
    targetLang: resolvedTargetLang,
    resultMode,
    languageOptions: TARGET_LANGUAGE_OPTIONS,
    handleLanguageChange,
    onShowTranslation,
    onShowComparison,
    onUploadClick,
  };
}
