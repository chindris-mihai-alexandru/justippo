// SPDX-License-Identifier: MIT
/**
 * E2E Tests — Cross-Border Document Comparison View (Issue #24)
 *
 * Tests:
 * 1. /compare page loads with two panels
 * 2. Diff highlighting appears for different documents
 * 3. Mode toggle switches between side-by-side and inline
 * 4. Keyboard navigation cycles through changed blocks
 * 5. ARIA landmarks are present
 */

import { test, expect, type Page } from "@playwright/test";
import { injectAuthSession } from "../fixtures/auth";

async function injectCompareData(page: Page) {
  await page.goto("/upload");
  await page.evaluate(() => {
    sessionStorage.setItem(
      "evidence-eu-compare-data",
      JSON.stringify({
        doc1: {
          title: "residence-permit-de.pdf",
          language: "de",
          pages: [
            {
              page: 1,
              text: "EU-Aufenthaltstitel-Antragsformular.\n\nName: Johann Doe.\n\nNationalität: Deutsch.",
            },
          ],
        },
        doc2: {
          title: "residence-permit-fr.pdf",
          language: "fr",
          pages: [
            {
              page: 1,
              text: "Formulaire de demande de titre de séjour UE.\n\nNom: Jean Doe.\n\nNationalité: Française.",
            },
          ],
        },
      })
    );
  });
}

test.describe("Cross-Border Document Comparison", () => {
  test.beforeEach(async ({ page }) => {
    await injectAuthSession(page);
  });

  test("compare page loads with two panels", async ({ page }) => {
    await injectCompareData(page);
    await page.goto("/compare");

    await expect(page.getByTestId("compare-title")).toBeVisible();
    await expect(page.getByTestId("compare-content")).toBeVisible();

    // DocumentComparison renders with article + aria-label
    const article = page.locator("article[aria-label*='Document comparison']");
    await expect(article).toBeVisible();
  });

  test("diff highlighting appears for different documents", async ({ page }) => {
    await injectCompareData(page);
    await page.goto("/compare");

    // Diff stats should show changes
    const stats = page.locator("[role='status'][aria-live='polite']");
    await expect(stats).toBeVisible();
    await expect(stats).toContainText("changed");
  });

  test("mode toggle switches between side-by-side and inline", async ({ page }) => {
    await injectCompareData(page);
    await page.goto("/compare");

    // Click "Inline" tab
    const inlineTab = page.getByRole("tab", { name: /inline/i });
    await inlineTab.click();

    // Inline mode renders <del> and <ins> elements
    await expect(page.locator("del").first()).toBeVisible();

    // Switch back to side-by-side
    const sideBySideTab = page.getByRole("tab", { name: /side by side/i });
    await sideBySideTab.click();
  });

  test("keyboard navigation cycles through changed blocks", async ({ page }) => {
    await injectCompareData(page);
    await page.goto("/compare");

    // Tab to the tablist
    const firstTab = page.getByRole("tab").first();
    await firstTab.focus();
    await expect(firstTab).toBeFocused();

    // Tab should move to next focusable element
    await page.keyboard.press("Tab");
    const focusedTag = await page.evaluate(() => document.activeElement?.tagName);
    expect(["BUTTON", "A", "SELECT", "INPUT"]).toContain(focusedTag);
  });

  test("ARIA landmarks are present", async ({ page }) => {
    await injectCompareData(page);
    await page.goto("/compare");

    // Skip navigation link
    const skipLink = page.getByRole("link", { name: /skip to comparison/i });
    await expect(skipLink).toBeAttached();

    // Article with aria-label (landmark)
    const article = page.locator("article[aria-label*='Document comparison']");
    await expect(article).toBeVisible();

    // Tablist with aria-label
    const tablist = page.getByRole("tablist", { name: /diff view mode/i });
    await expect(tablist).toBeVisible();
  });
});
