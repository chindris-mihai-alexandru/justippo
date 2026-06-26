"use client";
// SPDX-License-Identifier: MIT

// SPDX-License-Identifier: MIT

/**
 * LanguageSelector — Accessible EN/DE/FR language picker.
 *
 * WCAG 2.1 AA:
 * - <select> with associated <label> for screen reader support.
 * - aria-label when used standalone (no visible label).
 * - Disabled state communicated via native [disabled] attribute.
 */

import type { SupportedLanguage } from "@/types";

const LANGUAGES: { code: SupportedLanguage; label: string }[] = [
  { code: "en", label: "English" },
  { code: "de", label: "German" },
  { code: "fr", label: "French" },
];

interface LanguageSelectorProps {
  value: SupportedLanguage;
  onChange: (lang: SupportedLanguage) => void;
  disabled?: boolean;
  label?: string;
  testId?: string;
}

export function LanguageSelector({
  value,
  onChange,
  disabled = false,
  label = "Target language",
  testId = "language-selector",
}: LanguageSelectorProps) {
  const selectId = `${testId}-select`;
  return (
    <div className="mb-4">
      <label htmlFor={selectId} className="block text-sm font-medium mb-1">
        {label}
      </label>
      <select
        id={selectId}
        data-testid={testId}
        className="border rounded px-3 py-2 disabled:opacity-50 disabled:cursor-not-allowed"
        value={value}
        onChange={(e) => onChange(e.target.value as SupportedLanguage)}
        disabled={disabled}
        aria-label={label}
      >
        {LANGUAGES.map(({ code, label: langLabel }) => (
          <option key={code} value={code}>
            {langLabel}
          </option>
        ))}
      </select>
    </div>
  );
}
