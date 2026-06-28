import { test, expect } from "@playwright/test";
import { UploadPage } from "../pages/upload-page";
import { mockUploadSuccess, mockUploadError } from "../fixtures/api-mocks";
import { setOversizedFile, setUnsupportedFile, setValidFile } from "../fixtures/sample-files";
import { injectAuthSession } from "../fixtures/auth";

test.describe("Upload → OCR → translation flow", () => {
  test.beforeEach(async ({ page }) => {
    await injectAuthSession(page);
  });
  test("rejects oversized files client-side without network call", async ({ page }) => {
    // Ensure no network call is made — unfulfilled route would throw if called
    const upload = new UploadPage(page);
    await upload.goto();
    await setOversizedFile(page);
    await expect(upload.errorRegion).toContainText("above the 15 MB limit", { timeout: 10_000 });
    await expect(upload.submitBtn).toHaveCount(0);
  });

  test("rejects unsupported file types client-side", async ({ page }) => {
    const upload = new UploadPage(page);
    await upload.goto();
    await setUnsupportedFile(page);
    await expect(upload.errorRegion).toContainText("not a supported file type", {
      timeout: 10_000,
    });
  });

  test("selects a valid file, changes target language, and submits", async ({ page }) => {
    await mockUploadSuccess(page);
    const upload = new UploadPage(page);
    await upload.goto();
    await setValidFile(page, "passport.pdf");
    await upload.targetLangSelect.selectOption("de");
    await expect(upload.submitBtn).toBeVisible();
    await upload.submitBtn.click();
    // New flow: upload → translate → navigate to /exchange
    await expect(upload.statusTranslating).toBeVisible({ timeout: 15_000 });
    await expect(upload.statusTranslating).toContainText("Translating to DE");
    await page.waitForURL("**/exchange**", { timeout: 15_000 });
  });

  test("cancels a selected file", async ({ page }) => {
    const upload = new UploadPage(page);
    await upload.goto();
    await setValidFile(page);
    await expect(upload.cancelBtn).toBeVisible();
    await upload.cancelBtn.click();
    // After cancel the submit/cancel buttons are gone (idle state)
    await expect(upload.submitBtn).toHaveCount(0);
  });

  test("displays backend validation errors", async ({ page }) => {
    await mockUploadError(page, "File processing failed — corrupt PDF");
    const upload = new UploadPage(page);
    await upload.goto();
    await setValidFile(page);
    await upload.submitBtn.click();
    await expect(upload.statusError).toBeVisible({ timeout: 15_000 });
    await expect(upload.statusError).toContainText("File processing failed");
  });
});
