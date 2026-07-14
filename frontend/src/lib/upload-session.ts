import type { UploadResponse } from "@/lib/api-generated";

type SourceLanguage = "en" | "de" | "fr";

const SUPPORTED_SOURCE_LANGUAGES: readonly SourceLanguage[] = ["en", "de", "fr"];

function normalizeSourceLanguage(languageCode?: string): SourceLanguage {
  return SUPPORTED_SOURCE_LANGUAGES.includes(languageCode as SourceLanguage)
    ? (languageCode as SourceLanguage)
    : "en";
}

export function saveUploadSession(file: File, result: UploadResponse): void {
  try {
    sessionStorage.setItem(
      "evidence-eu-document-data",
      JSON.stringify({
        filename: file.name,
        sourcePages: result.pages.map((page) => ({ page: page.page, text: page.text })),
        documentId: result.doc_id,
        sourceLang: normalizeSourceLanguage(result.classification?.language_code),
      })
    );
  } catch (error) {
    console.error("Failed to save document data", error);
  }
}
