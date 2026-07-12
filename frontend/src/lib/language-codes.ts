const LANGUAGE_LABELS: Readonly<Record<string, string>> = {
  en: "English",
  de: "German",
  fr: "French",
};

export function formatLanguageCode(code: string): string {
  return code.trim().toUpperCase() || "—";
}

export function getLanguageLabel(code: string): string {
  return LANGUAGE_LABELS[code.toLowerCase()] ?? formatLanguageCode(code);
}

export function formatLanguagePair(sourceLang: string, targetLang: string): string {
  return `${formatLanguageCode(sourceLang)} → ${formatLanguageCode(targetLang)}`;
}

export const TARGET_LANGUAGE_OPTIONS = [
  { code: "de", label: "German" },
  { code: "fr", label: "French" },
  { code: "en", label: "English" },
] as const;
