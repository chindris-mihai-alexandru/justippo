// SPDX-License-Identifier: MIT
/**
 * E2E Tests — Multilingual Output Viewer (Issue #18)
 *
 * Tests:
 * 1. Viewer page loads with correct layout
 * 2. Language selector switches translation
 * 3. GDPR header is sent with every API request
 * 4. Keyboard navigation works (Tab through panels)
 * 5. Truncated banner appears when translation is partial
 */

import { test, expect, type Page } from "@playwright/test";
import { injectAuthSession } from "../fixtures/auth";

const VIEWER_ROUTE = "/viewer";
const TRANSLATE_ROUTE = "/api/v1/translate/";

// Helper: inject sessionStorage with mock document data before navigating to /viewer
async function injectSessionData(page: Page) {
  await page.goto("/upload");
  await page.evaluate(() => {
    sessionStorage.setItem(
      "evidence-eu-document-data",
      JSON.stringify({
        documentId: "550e8400-e29b-41d4-a716-446655440000",
        filename: "residence-permit.pdf",
        sourceLang: "en",
        targetLang: "de",
        pageCount: 2,
        sourcePages: [
          { page: 1, text: "EU Residence Permit Application Form. Name: John Doe." },
          { page: 2, text: "Appendix A: Required documents for cross-border application." },
        ],
        translatedPages: [
          { page: 1, text: "EU-Aufenthaltstitel-Antragsformular. Name: John Doe." },
          {
            page: 2,
            text: "Anhang A: Erforderliche Dokumente für grenzüberschreitende Anwendung.",
          },
        ],
      })
    );
  });
}

test.describe("Multilingual Output Viewer", () => {
  test.beforeEach(async ({ page }) => {
    await injectAuthSession(page);
  });

  test("viewer page loads with correct layout", async ({ page }) => {
    await injectSessionData(page);
    await page.goto(VIEWER_ROUTE);

    // Title visible
    await expect(page.getByTestId("viewer-title")).toBeVisible();
    await expect(page.getByTestId("viewer-title")).toHaveText("Document Viewer");

    // Filename info visible
    await expect(page.getByTestId("viewer-filename")).toContainText("residence-permit.pdf");

    // Both panels visible
    await expect(page.getByTestId("viewer-panel-original")).toBeVisible();
    await expect(page.getByTestId("viewer-panel-translated")).toBeVisible();

    // Side-by-side layout
    const panels = page.getByTestId("viewer-panels");
    await expect(panels).toBeVisible();
  });

  test("language selector switches translation", async ({ page }) => {
    await injectSessionData(page);
    await page.goto(VIEWER_ROUTE);

    // Initial state: DE translation
    await expect(page.getByTestId("viewer-lang")).toHaveValue("de");

    // Mock the translate API response for FR
    await page.route("**/api/v1/translate/", async (route) => {
      await route.fulfill({
        status: 200,
        json: {
          job_id: "job-fr-001",
          status: "done",
          translated_pages: [
            { page: 1, text: "Formulaire de demande de titre de séjour UE." },
            { page: 2, text: "Annexe A: Documents requis pour demande transfrontalière." },
          ],
        },
      });
    });

    // Switch to French
    await page.getByTestId("viewer-lang").selectOption("fr");

    // Wait for translated content to update
    await expect(page.getByTestId("viewer-panel-translated-text-1")).toContainText("Formulaire", {
      timeout: 10000,
    });

    // Selector should show FR
    await expect(page.getByTestId("viewer-lang")).toHaveValue("fr");
  });

  test("GDPR header is sent with every API request", async ({ page }) => {
    await injectSessionData(page);
    await page.goto(VIEWER_ROUTE);

    let gdprHeaderFound = false;

    await page.route("**/api/v1/translate/", async (route) => {
      const headers = route.request().headers();
      if (headers["x-gdpr-consent"]) {
        gdprHeaderFound = true;
      }
      await route.fulfill({
        status: 200,
        json: { job_id: "job-test", status: "done", translated_pages: [] },
      });
    });

    // Trigger a translation
    await page.getByTestId("viewer-lang").selectOption("fr");
    await page.waitForTimeout(2000);

    expect(gdprHeaderFound).toBe(true);
  });

  test("keyboard navigation works (Tab through panels)", async ({ page }) => {
    await injectSessionData(page);
    await page.goto(VIEWER_ROUTE);

    // Start from the language selector
    const selector = page.getByTestId("viewer-lang");
    await selector.focus();
    await expect(selector).toBeFocused();

    // Tab should move focus to next focusable element
    await page.keyboard.press("Tab");

    // The viewer should have focusable elements in logical order
    const focusedElement = await page.evaluate(() => document.activeElement?.tagName);
    expect(["SELECT", "BUTTON", "A", "INPUT"]).toContain(focusedElement);
  });

  test("truncated banner appears when translation is partial", async ({ page }) => {
    await injectSessionData(page);
    await page.goto(VIEWER_ROUTE);

    // Mock API to return fewer pages than source (truncated)
    await page.route("**/api/v1/translate/", async (route) => {
      await route.fulfill({
        status: 200,
        json: {
          job_id: "job-trunc-001",
          status: "done",
          translated_pages: [
            { page: 1, text: "Only page 1 translated." },
            // page 2 missing → truncated
          ],
        },
      });
    });

    // Switch language to trigger truncated response
    await page.getByTestId("viewer-lang").selectOption("fr");

    // Truncated banner should appear
    await expect(page.getByTestId("truncated-banner")).toBeVisible({ timeout: 10000 });
    await expect(page.getByTestId("truncated-banner")).toContainText("truncated");
  });
});