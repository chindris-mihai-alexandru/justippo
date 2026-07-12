/**
 * API mock factories — intercept backend calls in E2E tests.
 *
 * All patterns use ** prefix so they match both local (http://localhost:8000)
 * and production (https://evidence-eu-worker.mc146.workers.dev) base URLs,
 * which are baked into the static export at build time.
 */

import type { Page } from "@playwright/test";

const SEARCH_RESULT = {
  answer:
    "EU Directive 2011/24 grants patients the right to receive healthcare in any EU member state.",
  sources: [
    {
      title: "Directive 2011/24/EU on patients' rights in cross-border healthcare",
      url: "https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32011L0024",
      excerpt: "The directive facilitates access to safe and high-quality cross-border healthcare.",
      language: "en",
    },
  ],
  queryLanguage: "en",
  resultLanguages: ["en"],
};

const UPLOAD_RESULT = {
  doc_id: "550e8400-e29b-41d4-a716-446655440000",
  status: "processed",
  ephemeral: true,
  page_count: 1,
  pages: [{ page: 1, text: "Extracted text content.", confidence: 0.97 }],
  classification: {
    document_type: "legal_document",
    language_code: "en",
    quality_score: 0.85,
    confidence: 0.8,
  },
};

const TRANSLATE_RESULT = {
  job_id: "job-550e8400",
  status: "done",
  translated_pages: [{ page: 1, text: "Übersetzter Textinhalt." }],
  download_url: null,
};

const SEARCH_SSE_RESULT = {
  id: "chunk-search-001",
  text: "EU Directive 2011/24 grants patients the right to receive healthcare in any EU member state.",
  type: "world",
  chunk_id: "chunk-search-001",
  entities: ["EU Directive 2011/24"],
  rank: 1,
};

/** Mock GET /api/v1/search/ to return a successful canned SSE result */
export async function mockSearchSuccess(page: Page): Promise<void> {
  await page.route("**/api/v1/search/**", (route) => {
    const sseBody =
      `event: result\ndata: ${JSON.stringify({ ...SEARCH_SSE_RESULT, text: "EU Directive 2011/24 " })}\n\n` +
      `event: result\ndata: ${JSON.stringify({ ...SEARCH_SSE_RESULT, id: "chunk-search-002", text: "grants patients the right ", rank: 2 })}\n\n` +
      `event: result\ndata: ${JSON.stringify({ ...SEARCH_SSE_RESULT, id: "chunk-search-003", text: "to receive healthcare in any EU member state.", rank: 3 })}\n\n` +
      `event: done\ndata: {}\n\n`;

    route.fulfill({
      status: 200,
      contentType: "text/event-stream",
      headers: { "Cache-Control": "no-cache", Connection: "keep-alive" },
      body: sseBody,
    });
  });
}

/** Mock GET /api/v1/search/ to return an SSE error on every connection */
export async function mockSearchError(page: Page): Promise<void> {
  await page.route("**/api/v1/search/**", (route) => {
    const sseBody =
      `event: error\ndata: ${JSON.stringify({ message: "Search failed" })}\n\n` +
      `event: done\ndata: {}\n\n`;
    route.fulfill({
      status: 200,
      contentType: "text/event-stream",
      headers: { "Cache-Control": "no-cache", Connection: "keep-alive" },
      body: sseBody,
    });
  });
}

/** Mock POST /api/v1/documents/ to return a successful upload result + mock translate */
export async function mockUploadSuccess(page: Page): Promise<void> {
  await page.route("**/api/v1/documents/**", (route) =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify(UPLOAD_RESULT),
    })
  );
  await page.route("**/api/v1/translate/**", async (route) => {
    // Artificial delay so the "translating" phase is visible long enough
    // for the E2E test to assert on the status element. Without this the
    // mock responds so fast (<50ms) that React batches the state transition
    // and the "translating" element never appears.
    await new Promise((r) => setTimeout(r, 2_000));
    return route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify(TRANSLATE_RESULT),
    });
  });
}

/** Mock POST /api/v1/documents/ to return a backend validation error */
export async function mockUploadError(page: Page, detail = "Unsupported file type"): Promise<void> {
  await page.route("**/api/v1/documents/**", (route) =>
    route.fulfill({
      status: 422,
      contentType: "application/json",
      body: JSON.stringify({ detail }),
    })
  );
}
