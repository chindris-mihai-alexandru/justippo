import { test, expect } from "@playwright/test";
import { ViewerPage } from "../pages/viewer-page";

test.describe("Multilingual document viewer", () => {
  test("renders bilingual columns with correct lang attributes", async ({ page }) => {
    const viewer = new ViewerPage(page);
    await viewer.goto();
    await expect(viewer.columnEn).toBeVisible();
    await expect(viewer.columnDe).toBeVisible();
    await expect(viewer.columnEn).toHaveAttribute("lang", "en");
    await expect(viewer.columnDe).toHaveAttribute("lang", "de");
  });

  test("language toggles control column visibility", async ({ page }) => {
    const viewer = new ViewerPage(page);
    await viewer.goto();
    // Hide English column
    await viewer.toggleEn.click();
    await expect(viewer.columnEn).toBeHidden();
    await expect(viewer.columnDe).toBeVisible();
    // Restore English
    await viewer.toggleEn.click();
    await expect(viewer.columnEn).toBeVisible();
  });

  test("pagination updates page indicator", async ({ page }) => {
    const viewer = new ViewerPage(page);
    await viewer.goto();
    await expect(viewer.prevBtn).toBeDisabled();
    await viewer.nextBtn.click();
    await expect(
      page.locator("nav[aria-label='Document page navigation'] [aria-current='page']")
    ).toContainText("Page 2");
    await expect(viewer.prevBtn).toBeEnabled();
  });

  test("glossary history panel opens and closes", async ({ page }) => {
    const viewer = new ViewerPage(page);
    await viewer.goto();
    await expect(viewer.glossaryPanel).toHaveCount(0);
    await viewer.glossaryBtn.click();
    await expect(viewer.glossaryPanel).toBeVisible();
    await viewer.glossaryBtn.click();
    await expect(viewer.glossaryPanel).toHaveCount(0);
  });

  test("breadcrumb navigates back to search", async ({ page }) => {
    const viewer = new ViewerPage(page);
    await viewer.goto();
    await viewer.breadcrumbBack.click();
    await expect(page).toHaveURL(/\/search/);
  });
});
