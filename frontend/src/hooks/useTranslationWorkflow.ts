"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import {
  clearUploadSession,
  readUploadSession,
  updateUploadSessionTargetLanguage,
} from "@/lib/upload-session";
import type { TranslationResultMode } from "./useTranslationView";

export type TranslationWorkflowStage = "checking" | "upload" | "translate";

interface TranslationWorkflowState {
  readonly stage: TranslationWorkflowStage;
  readonly resultMode: TranslationResultMode;
  readonly referenceFile: File | null;
  readonly onContinue: (targetLang: string, file: File | null) => void;
  readonly onChooseAnother: () => void;
}

export function useTranslationWorkflow(): TranslationWorkflowState {
  const [stage, setStage] = useState<TranslationWorkflowStage>("checking");
  const [resultMode, setResultMode] = useState<TranslationResultMode>("translation");
  const [referenceFile, setReferenceFile] = useState<File | null>(null);
  const searchParams = useSearchParams();
  const router = useRouter();
  const requestedView = searchParams.get("view");
  const requestedStart = searchParams.get("start");

  useEffect(() => {
    setResultMode(requestedView === "compare" ? "compare" : "translation");
    // Clear session data on fresh visits (no view param) or explicit upload
    // starts. When view=compare is present, preserve session data and skip
    // directly to translate stage if a document is already in session.
    if (requestedStart === "upload" || !requestedView) {
      clearUploadSession();
      setStage("upload");
      return;
    }
    // view=compare: skip to translate if session has a document, else upload
    const existing = readUploadSession();
    setStage(existing.documentId ? "translate" : "upload");
  }, [requestedStart, requestedView]);

  const onContinue = useCallback((targetLang: string, file: File | null) => {
    updateUploadSessionTargetLanguage(targetLang);
    const session = readUploadSession();
    setReferenceFile(
      session.pdfProcessingMode === "pdf_reference_translation" && file?.type === "application/pdf"
        ? file
        : null
    );
    setStage("translate");
  }, []);

  const onChooseAnother = useCallback(() => {
    setReferenceFile(null);
    clearUploadSession();
    setStage("upload");
    if (requestedStart !== "upload") {
      router.replace("/translation?start=upload");
    }
  }, [requestedStart, router]);

  return { stage, resultMode, referenceFile, onContinue, onChooseAnother };
}
