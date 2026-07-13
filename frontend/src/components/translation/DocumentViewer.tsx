import { TRANSLATION_TRUNCATION_NOTICE } from "@/data/mockData";
import styles from "./DocumentViewer.module.css";
import type { ChangeEvent } from "react";
import { Button, Badge, Skeleton, SkeletonText } from "@/components/atoms";
import { LanguagePairBadge } from "./LanguagePairBadge";
import type { DocumentViewerState } from "@/hooks/useTranslationView";
import type { TranslateResponse } from "@/lib/api-generated";
import { getLanguageLabel } from "@/lib/language-codes";

interface SourcePage {
  readonly page: number;
  readonly text: string;
}

interface LanguageOption {
  readonly code: string;
  readonly label: string;
}

interface DocumentViewerProps {
  readonly className?: string;
  readonly viewState: DocumentViewerState;
  readonly filename: string;
  readonly sourceLang: string;
  readonly targetLang: string;
  readonly languageOptions: readonly LanguageOption[];
  readonly sourcePages: readonly SourcePage[];
  readonly result: TranslateResponse | null;
  readonly isTruncated: boolean;
  readonly error: string | null;
  readonly onLanguageChange: (event: ChangeEvent<HTMLSelectElement>) => void;
  readonly onReset: () => void;
  readonly onUploadClick: () => void;
}

function stripTruncationMarker(text: string): string {
  return text.replace(/\[truncated\]/g, "");
}

export function DocumentViewer({
  className = "",
  viewState,
  filename,
  sourceLang,
  targetLang,
  languageOptions,
  sourcePages,
  result,
  isTruncated,
  error,
  onLanguageChange,
  onReset,
  onUploadClick,
}: Readonly<DocumentViewerProps>) {
  const renderToolbar = () => (
    <div className={styles.toolbar} data-testid="viewer-toolbar">
      <div className={styles.toolbarStart}>
        <h1 className={styles.title} data-testid="viewer-title">
          Document Viewer
        </h1>
        <div className={styles.filename} data-testid="viewer-filename">
          {filename}
        </div>
      </div>
      <div className={styles.toolbarEnd}>
        <LanguagePairBadge sourceLang={sourceLang} targetLang={targetLang} />
        <select
          data-testid="viewer-lang"
          value={targetLang}
          onChange={onLanguageChange}
          aria-label="Target language"
        >
          {languageOptions.map((language) => (
            <option key={language.code} value={language.code}>
              {language.label}
            </option>
          ))}
        </select>
      </div>
    </div>
  );

  if (viewState === "loading") {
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

  if (viewState === "error") {
    return (
      <div className={`${styles.container} ${className}`} data-testid="viewer-panels" role="alert">
        {renderToolbar()}
        <div className={styles.centerState}>
          <p className={styles.errorText} data-testid="viewer-error">
            {error}
          </p>
          <Button variant="primary" onClick={onReset}>
            Try again
          </Button>
        </div>
      </div>
    );
  }

  if (viewState === "success" && result?.translated_pages) {
    return (
      <div className={`${styles.container} ${className}`} data-testid="viewer-panels">
        {renderToolbar()}

        {isTruncated && (
          <div className={styles.truncationBanner} data-testid="truncated-banner" role="status">
            {TRANSLATION_TRUNCATION_NOTICE}
          </div>
        )}

        <div className={styles.sideBySide} data-testid="viewer-panels-content">
          {result.translated_pages.map((page) => (
            <div key={page.page} className={styles.pageRow}>
              <div className={styles.panel} data-testid="viewer-panel-original">
                <Badge variant="info">
                  Page {page.page} — {getLanguageLabel(sourceLang)}
                </Badge>
                <p
                  className={styles.pageText}
                  data-testid={`viewer-panel-original-text-${page.page}`}
                >
                  {sourcePages[page.page - 1]?.text || "Source text not available"}
                </p>
              </div>
              <div className={styles.panel} lang={targetLang} data-testid="viewer-panel-translated">
                <Badge variant="success">
                  Page {page.page} — {getLanguageLabel(targetLang)}
                </Badge>
                <p
                  className={styles.pageText}
                  data-testid={`viewer-panel-translated-text-${page.page}`}
                >
                  {stripTruncationMarker(page.text)}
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
        <h2 className={styles.heading}>Translation</h2>
        <p className={styles.stateText}>
          No document loaded. Upload a document first to translate it.
        </p>
        <Button variant="primary" onClick={onUploadClick} data-testid="viewer-upload-cta">
          Upload document
        </Button>
      </div>
    </div>
  );
}
