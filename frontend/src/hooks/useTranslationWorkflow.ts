"use client";

import { useCallback, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { readUploadSession, updateUploadSessionTargetLanguage } from "@/lib/upload-session";
import type { TranslationResultMode } from "./useTranslationView";

export type TranslationWorkflowStage = "checking" | "upload" | "translate";

interface TranslationWorkflowState {
  readonly stage: TranslationWorkflowStage;
  readonly resultMode: TranslationResultMode;
  readonly referenceFile: File | null;
  readonly onContinue: (targetLang: string, file: File | null) => void;
}

export function useTranslationWorkflow(): TranslationWorkflowState {
  const [stage, setStage] = useState<TranslationWorkflowStage>("checking");
  const [resultMode, setResultMode] = useState<TranslationResultMode>("translation");
  const [referenceFile, setReferenceFile] = useState<File | null>(null);
  const searchParams = useSearchParams();

  useEffect(() => {
    setResultMode(searchParams.get("view") === "compare" ? "compare" : "translation");
    if (searchParams.get("start") === "upload") {
      setStage("upload");
      return;
    }
    const session = readUploadSession();
    setStage(
      !session.pdfReferenceEligible && session.documentId && session.sourcePages.length > 0
        ? "translate"
        : "upload"
    );
  }, [searchParams]);

  const onContinue = useCallback((targetLang: string, file: File | null) => {
    updateUploadSessionTargetLanguage(targetLang);
    setReferenceFile(file?.type === "application/pdf" ? file : null);
    setStage("translate");
  }, []);

  return { stage, resultMode, referenceFile, onContinue };
}
