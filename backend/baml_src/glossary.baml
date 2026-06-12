// ExtractGlossaryTerms — Extract legal/administrative terminology from a document
// text chunk, returning canonical forms in EN, DE, and FR with definitions.
//
// ADR-005: Domain Glossary & Terminology Management
// ADR-010: BAML as LLM generation interface (this is the first generation call)

class GlossaryTerm {
  term_en string       // Canonical English term
  term_de string       // Canonical German term
  term_fr string       // Canonical French term
  definition string    // Plain-language legal definition (English)
}

function ExtractGlossaryTerms(text: string, source_lang: string) -> GlossaryTerm[] {
  client CFGateway
  prompt #"
You are a multilingual legal terminology extraction system for European Union document processing.

Given a text chunk from an EU legal or administrative document, extract domain-specific
terminology where a near-synonym could change the legal meaning.

Rules:
1. Identify terms that have specific legal/administrative meaning (e.g., "residence permit",
   not generic words like "document" or "person").
2. For each term, provide the canonical form in English (term_en), German (term_de),
   and French (term_fr).
3. Provide a concise legal definition in English (definition).
4. If a term only exists in one or two languages, leave the others as empty strings.
5. Extract every qualifying term — do not skip terms that appear only once.
6. Do NOT hallucinate terms not present in the text.
7. If no legal terminology is found, return an empty list.

Source language: {{ source_lang }}
Text language is expected to be one of: en, de, fr.

{{ ctx.output_format }}

Text:
---
{{ text }}
---
"#
}

// Generator configuration — generates baml_client/ with Pydantic types + sync/async clients
generator python {
  version "0.222.0"
  output_type "python/pydantic"
  output_dir "../baml_client"
  default_client_mode "sync"
}
