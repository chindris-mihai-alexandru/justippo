"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter, useSearchParams, usePathname } from "next/navigation";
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
  const pathname = usePathname();
  const requestedView = searchParams.get("view");
  const requestedStart = searchParams.get("start");
  const isViewerRoute = pathname === "/viewer";

  useEffect(() => {
    setResultMode(requestedView === "compare" ? "compare" : "translation");
    // Explicit upload start: always clear and go to upload
    if (requestedStart === "upload") {
      clearUploadSession();
      setStage("upload");
      return;
    }
    // Viewer route and compare view preserve session and skip to translate
    if (isViewerRoute || requestedView === "compare") {
      const existing = readUploadSession();
      setStage(existing.documentId ? "translate" : "upload");
      return;
    }
    // Fresh visit to /translation: clear and start at upload
    clearUploadSession();
    setStage("upload");
  }, [requestedStart, requestedView, isViewerRoute]);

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
