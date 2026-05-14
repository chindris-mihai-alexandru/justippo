/**
 * Shared TypeScript Types — EvidenceEU Frontend
 *
 * Central type definitions used across components and API client.
 * Keep in sync with backend Pydantic schemas.
 */

export type SupportedLanguage = "en" | "de" | "fr";

export interface DocumentSource {
  title: string;
  url: string;
  excerpt: string;
  language: SupportedLanguage;
  documentType: "regulation" | "form" | "guideline" | "contract" | "other";
}

export interface SearchResultType {
  answer: string;
  sources: DocumentSource[];
  queryLanguage: SupportedLanguage;
  resultLanguages: SupportedLanguage[];
}

export interface DocumentMetadata {
  documentId: string;
  filename: string;
  status: "queued" | "processing" | "ready" | "failed";
  detectedLanguage: SupportedLanguage;
  pageCount: number;
  createdAt: string;
  translations: Array<{
    language: SupportedLanguage;
    status: "queued" | "processing" | "done" | "failed";
    downloadUrl?: string;
  }>;
}

export interface TranslationJobType {
  jobId: string;
  status: "queued" | "processing" | "done" | "failed";
  downloadUrl?: string;
}

// Phase 2 stub — never used during capstone
// TODO: Phase 2 — expand with FHIR-compatible fields
// eslint-disable-next-line @typescript-eslint/no-empty-object-type
export interface ClinicalDocument {
  // TODO: Phase 2 — FHIR-compatible clinical document type
}
