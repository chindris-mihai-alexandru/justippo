# PDF Reference Translation Fixture Matrix

**Status:** Synthetic test plan; no personal documents

| ID | PDF shape | Expected intake | Expected composed result |
| --- | --- | --- | --- |
| P01 | Native text PDF | Reference route | Translated reference + requirements summary |
| P02 | Image-only scan | Reference route | OCR-backed translated reference |
| P03 | Mixed text and scanned pages | Reference route | One translated reference |
| P04 | Empty AcroForm | Reference route | Visible labels translated; no editable guarantee |
| P05 | AcroForm with sample synthetic values | Reference route | Reference output only; no field editing |
| P06 | Visibly renderable XFA form | Reference route | Reference output when rendering succeeds |
| P07 | Digitally signed PDF | Reference route | Original unchanged; separate reference output |
| P08 | Table-heavy application | Reference route | Table relationships available for explanation |
| P09 | Selection marks and checkboxes | Reference route | Selection state available for explanation |
| P10 | Password-protected PDF | Reject after processor inspection | `PASSWORD_REQUIRED` |
| P11 | Corrupt bytes labeled as PDF | Reject at intake | `INVALID_PDF` |
| P12 | PDF header after a legal leading comment | Reference route | Accepted when header is within 1,024 bytes |
| P13 | Oversized PDF | Reject before provider call | `FILE_TOO_LARGE` |
| P14 | Over-page-limit PDF | Reject after processor inspection | `PAGE_LIMIT_EXCEEDED` |

## Assertions

- All valid PDF shapes receive the same `pdf_reference_translation` route.
- The translated artifact is always labeled as a reference copy.
- The original browser-held file remains unchanged.
- No response promises editable fields or in-app form filling.
- Azure and BabelDOC are both required in the composed provider workflow.
- Requirement explanations distinguish visible document content from sourced EU-law context.
- EU-law statements include retrieved citations and do not infer a law solely from document type.
- Logs and errors contain no document content, filenames, values, or credentials.

## Phase 5 explanation cases

| Case | Expected behavior |
| --- | --- |
| Field label plus entered value | Label may become a requirement; value never enters the legal query |
| Explicit instruction sentence | Returned as a stated document requirement |
| Official `europa.eu` result | Returned as a citation and eligible to support generated context |
| Non-EU or insecure source URL | Excluded from citations and generation context |
| No verified official source | `not_found`; no generated legal narrative |
| Retrieval failure | `unavailable`; deterministic requirements preserved |
| Generation failure | `sources_only`; verified citations preserved |
| Missing, zero, or out-of-range source marker | Generated narrative suppressed as unverified |
| Prompt-like text inside the PDF | Kept inside guarded evidence delimiters; never used as an instruction |
