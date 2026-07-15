import { TRANSLATION_TRUNCATION_NOTICE } from "@/data/mockData";
import { stripTruncationMarker } from "@/lib/translation-truncation";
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

interface SourceSection {
  readonly page: number;
  readonly index: number;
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
  readonly sourceSections: readonly SourceSection[];
  readonly result: TranslateResponse | null;
  readonly isTruncated: boolean;
  readonly error: string | null;
  readonly onLanguageChange: (event: ChangeEvent<HTMLSelectElement>) => void;
  readonly onReset: () => void;
  readonly onUploadClick: () => void;
}

export function DocumentViewer({
  className = "",
  viewState,
  filename,
  sourceLang,
  targetLang,
  languageOptions,
  sourcePages,
  sourceSections,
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
        {renderToolbar()}
        <div className={styles.sideBySide} role="status" aria-label="Translating document">
          {sourceSections.map((section) => (
            <div key={`${section.page}-${section.index}`} className={styles.pageRow}>
              <div className={styles.panel} data-testid="viewer-panel-original">
                <Badge variant="info">
                  Page {section.page}, section {section.index + 1} — {getLanguageLabel(sourceLang)}
                </Badge>
                <p className={styles.pageText}>{section.text}</p>
              </div>
              <div className={styles.panel} aria-label="Translation pending">
                <Skeleton height="1rem" width="140px" borderRadius="var(--stitch-radius-sm)" />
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
          {result.translated_pages.flatMap((page) => {
            const sections =
              page.sections && page.sections.length > 0
                ? page.sections
                : [
                    {
                      index: 0,
                      source_text:
                        sourcePages.find((sourcePage) => sourcePage.page === page.page)?.text ||
                        "Source text not available",
                      translated_text: page.text,
                    },
                  ];

            return sections.map((section) => (
              <div key={`${page.page}-${section.index}`} className={styles.pageRow}>
                <div className={styles.panel} data-testid="viewer-panel-original">
                  <Badge variant="info">
                    Page {page.page}, section {section.index + 1} — {getLanguageLabel(sourceLang)}
                  </Badge>
                  <p
                    className={styles.pageText}
                    data-testid={`viewer-panel-original-text-${page.page}-${section.index}`}
                  >
                    {section.source_text}
                  </p>
                </div>
                <div
                  className={styles.panel}
                  lang={targetLang}
                  data-testid="viewer-panel-translated"
                >
                  <Badge variant="success">
                    Page {page.page}, section {section.index + 1} — {getLanguageLabel(targetLang)}
                  </Badge>
                  <p
                    className={styles.pageText}
                    data-testid={`viewer-panel-translated-text-${page.page}-${section.index}`}
                  >
                    {stripTruncationMarker(section.translated_text)}
                  </p>
                </div>
              </div>
            ));
          })}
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
