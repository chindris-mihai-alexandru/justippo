// SPDX-License-Identifier: MIT
/**
 * Shared TypeScript Types — EvidenceEU Frontend
 *
 * Central type definitions used across components and API client.
 * Keep in sync with backend Pydantic schemas.
 */

export type SupportedLanguage = "en" | "de" | "fr";

export interface PageContent {
  page: number;
  text: string;
}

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
  translatedPages?: Array<{ page: number; text: string }>;
  downloadUrl?: string;
  error?: string;
}

export interface DocumentUploadResult {
  documentId: string;
  pageCount: number;
  pages: Array<{ page: number; text: string; confidence: number | null }>;
  classification: {
    documentType: string;
    languageCode: string;
    qualityScore: number;
    confidence: number;
  };
}

export interface FHIRIdentifier {
  system?: string;
  value?: string;
}

export interface FHIRCoding {
  system?: string;
  version?: string;
  code?: string;
  display?: string;
}

export interface FHIRCodeableConcept {
  coding?: FHIRCoding[];
  text?: string;
}

export interface FHIRReference {
  reference?: string;
  type?: string;
  identifier?: FHIRIdentifier;
  display?: string;
}

export interface FHIRAttachment {
  contentType?: string;
  language?: string;
  data?: string;
  url?: string;
  size?: number;
  hash?: string;
  title?: string;
  creation?: string;
}

// Expanded with FHIR-compatible fields (FHIR R4 DocumentReference)
export interface ClinicalDocument {
  resourceType: "DocumentReference";
  status: "current" | "superseded" | "entered-in-error";
  docStatus?: "preliminary" | "final" | "amended" | "entered-in-error";
  type?: FHIRCodeableConcept;
  category?: FHIRCodeableConcept[];
  subject?: FHIRReference;
  date?: string;
  author?: FHIRReference[];
  description?: string;
  content: Array<{
    attachment: FHIRAttachment;
    format?: FHIRCoding;
  }>;
  context?: {
    encounter?: FHIRReference[];
    event?: FHIRCodeableConcept[];
    period?: {
      start?: string;
      end?: string;
    };
    facilityType?: FHIRCodeableConcept;
    practiceSetting?: FHIRCodeableConcept;
    sourcePatientInfo?: FHIRReference;
    related?: FHIRReference[];
  };
}
