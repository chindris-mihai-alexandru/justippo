"use client";

import { useCallback, useEffect, useState } from "react";
import { readUploadSession, updateUploadSessionTargetLanguage } from "@/lib/upload-session";
import type { TranslationResultMode } from "./useTranslationView";

export type TranslationWorkflowStage = "checking" | "upload" | "translate";

interface TranslationWorkflowState {
  readonly stage: TranslationWorkflowStage;
  readonly resultMode: TranslationResultMode;
  readonly onContinue: (targetLang: string) => void;
}

export function useTranslationWorkflow(): TranslationWorkflowState {
  const [stage, setStage] = useState<TranslationWorkflowStage>("checking");
  const [resultMode, setResultMode] = useState<TranslationResultMode>("translation");

  useEffect(() => {
    const searchParams = new URLSearchParams(window.location.search);
    setResultMode(searchParams.get("view") === "compare" ? "compare" : "translation");
    if (searchParams.get("start") === "upload") {
      setStage("upload");
      return;
    }
    const session = readUploadSession();
    setStage(session.documentId && session.sourcePages.length > 0 ? "translate" : "upload");
  }, []);

  const onContinue = useCallback((targetLang: string) => {
    updateUploadSessionTargetLanguage(targetLang);
    setStage("translate");
  }, []);

  return { stage, resultMode, onContinue };
}
