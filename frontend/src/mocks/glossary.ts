// SPDX-License-Identifier: MIT
/**
 * Mock data for glossary override entries.
 *
 * Replace with real glossary state from context/store in Sprint 2.
 * All consumers import from here — swap for a real API/store without
 * touching any component.
 */

export interface GlossaryEntry {
  id: string;
  term: string;
  literalTranslation: string;
  glossaryOverride: string;
  appliedAt: string;
  ruleSource: string;
}

export const STUB_OVERRIDES: GlossaryEntry[] = [
  {
    id: "go-1",
    term: "Kostenerstattung",
    literalTranslation: "cost refund",
    glossaryOverride: "reimbursement of costs",
    appliedAt: "2026-06-06 · 20:04 UTC",
    ruleSource: "EU Legal Glossary v2.1 — ADR-005",
  },
];
