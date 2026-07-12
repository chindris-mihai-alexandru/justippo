"use client";

import styles from "./TranslationView.module.css";
import { useTranslationView } from "@/hooks/useTranslationView";
import { Button, Badge, Skeleton, SkeletonText } from "@/components/atoms";

interface TranslationViewProps {
  readonly className?: string;
}

const LANGUAGES = [
  { code: "de", label: "German" },
  { code: "fr", label: "French" },
  { code: "en", label: "English" },
] as const;

export function TranslationView({ className = "" }: Readonly<TranslationViewProps>) {
  const {
    status,
    result,
    error,
    isTruncated,
    reset,
    filename,
    sourcePages,
    targetLang,
    handleLanguageChange,
  } = useTranslationView();

  const renderToolbar = () => (
    <div className={styles.toolbar} data-testid="viewer-toolbar">
      <h1 className={styles.title} data-testid="viewer-title">
        Document Viewer
      </h1>
      <div className={styles.filename} data-testid="viewer-filename">
        {filename}
      </div>
      <select
        data-testid="viewer-lang"
        value={targetLang}
        onChange={handleLanguageChange}
        aria-label="Target language"
      >
        {LANGUAGES.map((l) => (
          <option key={l.code} value={l.code}>
            {l.label}
          </option>
        ))}
      </select>
    </div>
  );

  if (status === "loading") {
    return (
      <div className={`${styles.container} ${className}`} data-testid="viewer-panels">
        <div className={styles.toolbar}>
          <Skeleton height="1.25rem" width="160px" />
          <Skeleton height="2rem" width="120px" borderRadius="var(--stitch-radius-xl)" />
        </div>
        <div className={styles.sideBySide} role="status" aria-label="Translating document">
          {[1, 2].map((page) => (
            <div key={page} className={styles.pageRow}>
              <div className={styles.panel}>
                <Skeleton height="1rem" width="80px" borderRadius="var(--stitch-radius-sm)" />
                <SkeletonText lines={3} lastLineWidth="70%" />
              </div>
              <div className={styles.panel}>
                <Skeleton height="1rem" width="100px" borderRadius="var(--stitch-radius-sm)" />
                <SkeletonText lines={3} lastLineWidth="55%" />
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  if (status === "error") {
    return (
      <div className={`${styles.container} ${className}`} data-testid="viewer-panels" role="alert">
        <div className={styles.centerState}>
          <p className={styles.errorText}>{error}</p>
          <Button variant="primary" onClick={reset}>
            Try Again
          </Button>
        </div>
      </div>
    );
  }

  if (status === "success" && result?.translated_pages) {
    return (
      <div className={`${styles.container} ${className}`} data-testid="viewer-panels">
        {renderToolbar()}

        {isTruncated && (
          <div className={styles.truncationBanner} data-testid="truncated-banner" role="status">
            Preview limited to the first pages of this document.
          </div>
        )}

        <div className={styles.sideBySide} data-testid="viewer-panels-content">
          {result.translated_pages.map((page) => (
            <div key={page.page} className={styles.pageRow}>
              <div className={styles.panel} data-testid="viewer-panel-original">
                <Badge variant="info">Page {page.page} — Original</Badge>
                <p
                  className={styles.pageText}
                  data-testid={`viewer-panel-original-text-${page.page}`}
                >
                  {sourcePages?.[page.page - 1]?.text || "Source text not available"}
                </p>
              </div>
              <div className={styles.panel} lang={targetLang} data-testid="viewer-panel-translated">
                <Badge variant="success">Translated ({targetLang})</Badge>
                <p
                  className={styles.pageText}
                  data-testid={`viewer-panel-translated-text-${page.page}`}
                >
                  {page.text.replace(/\[truncated for demo\]/g, "")}
                </p>
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className={`${styles.container} ${className}`} data-testid="viewer-panels">
      {renderToolbar()}
      <div className={styles.centerState}>
        <h1 className={styles.heading}>Translation</h1>
        <p className={styles.stateText}>
          No document loaded. Upload a document first to translate it.
        </p>
        <Button
          variant="primary"
          onClick={() => {
            window.location.href = "/upload";
          }}
        >
          Upload Document
        </Button>
      </div>
    </div>
  );
}
