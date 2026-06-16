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
      excerpt:
        "The directive facilitates access to safe and high-quality cross-border healthcare.",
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
};

/** Mock GET /api/v1/search/ to return a successful canned result */
export async function mockSearchSuccess(page: Page): Promise<void> {
  await page.route("**/api/v1/search/**", (route) =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify(SEARCH_RESULT),
    })
  );
}

/** Mock GET /api/v1/search/ to return a server error */
export async function mockSearchError(page: Page): Promise<void> {
  await page.route("**/api/v1/search/**", (route) =>
    route.fulfill({ status: 500, body: "Internal Server Error" })
  );
}

/** Mock POST /api/v1/documents/ to return a successful upload result */
export async function mockUploadSuccess(page: Page): Promise<void> {
  await page.route("**/api/v1/documents/**", (route) =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify(UPLOAD_RESULT),
    })
  );
}

/** Mock POST /api/v1/documents/ to return a backend validation error */
export async function mockUploadError(
  page: Page,
  detail = "Unsupported file type"
): Promise<void> {
  await page.route("**/api/v1/documents/**", (route) =>
    route.fulfill({
      status: 422,
      contentType: "application/json",
      body: JSON.stringify({ detail }),
    })
  );
}
