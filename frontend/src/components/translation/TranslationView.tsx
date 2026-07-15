"use client";

import { DocumentViewer } from "./DocumentViewer";
import { useTranslationView, type DocumentViewerState } from "@/hooks/useTranslationView";

interface TranslationViewProps {
  readonly className?: string;
  readonly forcedState?: DocumentViewerState;
}

export function TranslationView({ className = "", forcedState }: Readonly<TranslationViewProps>) {
  const viewer = useTranslationView({ forcedState });

  return (
    <DocumentViewer
      className={className}
      viewState={viewer.viewState}
      filename={viewer.filename}
      sourceLang={viewer.sourceLang}
      targetLang={viewer.targetLang}
      languageOptions={viewer.languageOptions}
      sourcePages={viewer.sourcePages}
      sourceSections={viewer.sourceSections}
      result={viewer.result}
      isTruncated={viewer.isTruncated}
      error={viewer.error}
      onLanguageChange={viewer.handleLanguageChange}
      onReset={viewer.reset}
      onUploadClick={viewer.onUploadClick}
    />
  );
}
