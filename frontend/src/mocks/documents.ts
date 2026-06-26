// SPDX-License-Identifier: MIT
/**
 * Mock data for document content stubs.
 *
 * Replace these with real SSE-streamed content from the RAG service in Sprint 2.
 * All consumers import from here — swap this file for a real API call without
 * touching any component.
 */

export interface DocumentContent {
  heading: string;
  subheading: string;
  body: string;
  table: string;
  quote: string;
}

export const EN_CONTENT: DocumentContent = {
  heading: "DIRECTIVE 2011/24/EU OF THE EUROPEAN PARLIAMENT AND OF THE COUNCIL",
  subheading: "Article 7 — Reimbursement of costs",
  body: "1. Member States shall ensure that the costs of cross-border healthcare…",
  table: "Table 1: Reimbursement Thresholds",
  quote: "…incurred costs shall be reimbursed",
};

export const DE_CONTENT: DocumentContent = {
  heading: "RICHTLINIE 2011/24/EU DES EUROPÄISCHEN PARLAMENTS UND DES RATES",
  subheading: "Artikel 7 — Erstattung der Kosten",
  body: "1. Die Mitgliedstaaten stellen sicher, dass die Kosten der grenzüber…",
  table: "Tabelle 1: Erstattungsschwellen",
  quote: "…angefallene Kosten werden erstattet",
};
