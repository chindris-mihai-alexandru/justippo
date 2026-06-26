"use client";
// SPDX-License-Identifier: MIT

// SPDX-License-Identifier: MIT

/**
 * DocumentPanel — Single-side document content renderer.
 *
 * Renders text content with the correct `lang` attribute for screen readers.
 * Shows a skeleton loading state when isLoading=true.
 * WCAG 2.1 AA: role="document", aria-label, lang attribute, aria-live for content updates.
 */

import type { SupportedLanguage } from "@/types";

interface DocumentPanelProps {
  content: string;
  language: SupportedLanguage;
  isLoading?: boolean;
  label?: string;
  testId?: string;
}

export function DocumentPanel({
  content,
  language,
  isLoading = false,
  label,
  testId = "document-panel",
}: DocumentPanelProps) {
  const ariaLabel = label ?? `Document content in ${language.toUpperCase()}`;
  const langLabel = language.toUpperCase();

  return (
    <div
      role="document"
      aria-label={ariaLabel}
      lang={language}
      data-testid={testId}
      className="flex-1 border rounded-lg p-6 min-h-[400px] overflow-y-auto bg-white"
      aria-live="polite"
    >
      {isLoading ? (
        <div
          data-testid={`${testId}-skeleton`}
          className="space-y-3 animate-pulse"
          aria-hidden="true"
        >
          <div className="h-4 bg-gray-200 rounded w-3/4" />
          <div className="h-4 bg-gray-200 rounded w-full" />
          <div className="h-4 bg-gray-200 rounded w-5/6" />
          <div className="h-4 bg-gray-200 rounded w-2/3" />
          <div className="h-4 bg-gray-200 rounded w-4/5" />
          <div className="h-4 bg-gray-200 rounded w-3/4" />
          <div className="h-4 bg-gray-200 rounded w-full" />
          <div className="h-4 bg-gray-200 rounded w-1/2" />
        </div>
      ) : content ? (
        <p
          className="text-gray-800 whitespace-pre-wrap leading-relaxed text-sm"
          data-testid={`${testId}-text`}
        >
          {content}
        </p>
      ) : (
        <p className="text-gray-400 italic" data-testid={`${testId}-empty`}>
          No content available for {langLabel}.
        </p>
      )}
    </div>
  );
}
