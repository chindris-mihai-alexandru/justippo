// SPDX-License-Identifier: MIT
/**
 * E2E Tests — Cross-Border Document Comparison View (Issue #24)
 *
 * Tests:
 * 1. /compare page loads with diff blocks
 * 2. Diff highlighting appears for different documents
 * 3. Keyboard navigation cycles through changed blocks
 * 4. ARIA landmarks are present
 */

import { test, expect, type Page } from "@playwright/test";
import { injectAuthSession } from "../fixtures/auth";

async function injectCompareData(page: Page) {
  await page.goto("/upload");
  await page.evaluate(() => {
    sessionStorage.setItem(
      "evidence-eu-compare-data",
      JSON.stringify({
        blocks: [
          { type: "unchanged", sourceText: "EU-Aufenthaltstitel-Antragsformular.", targetText: "EU-Aufenthaltstitel-Antragsformular." },
          { type: "removed", sourceText: "Name: Johann Doe.", targetText: "" },
          { type: "added", sourceText: "", targetText: "Name: Jean Doe." },
          { type: "removed", sourceText: "Nationalität: Deutsch.", targetText: "" },
          { type: "added", sourceText: "", targetText: "Nationalité: Française." },
        ],
      })
    );
  });
}

test.describe("Cross-Border Document Comparison", () => {
  test.beforeEach(async ({ page }) => {
    await injectAuthSession(page);
  });

  test("compare page loads with diff blocks", async ({ page }) => {
    await injectCompareData(page);
    await page.goto("/compare");

    await expect(page.locator("h1:has-text('Document Comparison')")).toBeVisible();

    // Diff blocks should be rendered
    const blocks = page.locator(".block");
    await expect(blocks.first()).toBeVisible();
    await expect(blocks).toHaveCount(5);
  });

  test("diff highlighting appears for different documents", async ({ page }) => {
    await injectCompareData(page);
    await page.goto("/compare");

    // Check for diff type badges
    await expect(page.locator('badge:has-text("removed")')).toBeVisible();
    await expect(page.locator('badge:has-text("added")')).toBeVisible();
    await expect(page.locator('badge:has-text("unchanged")')).toBeVisible();
  });

  test("keyboard navigation cycles through changed blocks", async ({ page }) => {
    await injectCompareData(page);
    await page.goto("/compare");

    // Tab to first focusable element
    const firstBlock = page.locator(".block").first();
    await firstBlock.focus();
    await expect(firstBlock).toBeFocused();

    // Tab should move to next focusable element
    await page.keyboard.press("Tab");
    const focusedTag = await page.evaluate(() => document.activeElement?.tagName);
    expect(["BUTTON", "A", "SELECT", "INPUT", "DIV"]).toContain(focusedTag);
  });

  test("ARIA landmarks are present", async ({ page }) => {
    await injectCompareData(page);
    await page.goto("/compare");

    // Main content area
    const main = page.locator("main, [role=main]");
    await expect(main).toBeAttached();

    // Heading
    const heading = page.getByRole("heading", { level: 1, name: "Document Comparison" });
    await expect(heading).toBeVisible();
  });
});