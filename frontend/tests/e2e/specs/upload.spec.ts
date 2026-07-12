import { test, expect } from "@playwright/test";
import { UploadPage } from "../pages/upload-page";
import { mockUploadSuccess, mockUploadError } from "../fixtures/api-mocks";
import { mockHealthyApi } from "../fixtures/health-mock";
import { setOversizedFile, setUnsupportedFile, setValidFile } from "../fixtures/sample-files";
import { injectAuthSession } from "../fixtures/auth";

async function consentToUpload(page: import("@playwright/test").Page) {
  await page.getByTestId("upload-gdpr-consent").check();
}

test.describe("Upload → OCR → translation flow", () => {
  test.beforeEach(async ({ page }) => {
    await mockHealthyApi(page);
    await injectAuthSession(page);
  });

  test("rejects oversized files client-side without network call", async ({ page }) => {
    const upload = new UploadPage(page);
    await upload.goto();
    await setOversizedFile(page);
    await expect(upload.errorText).toContainText("above the 15 MB limit", { timeout: 10_000 });
    await expect(upload.submitBtn).toHaveCount(0);
  });

  test("rejects unsupported file types client-side", async ({ page }) => {
    const upload = new UploadPage(page);
    await upload.goto();
    await setUnsupportedFile(page);
    await expect(upload.errorText).toContainText("not a supported file type", {
      timeout: 10_000,
    });
  });

  test("selects a valid file, changes target language, and submits", async ({ page }) => {
    await mockUploadSuccess(page);
    const upload = new UploadPage(page);
    await upload.goto();
    await setValidFile(page, "passport.pdf");
    await page.getByTestId("upload-lang-select").selectOption("de");
    await consentToUpload(page);
    await expect(upload.submitBtn).toBeEnabled();
    await upload.submitBtn.click();
    await expect(upload.successHeading).toBeVisible({ timeout: 15_000 });
  });

  test("cancels a selected file", async ({ page }) => {
    const upload = new UploadPage(page);
    await upload.goto();
    await setValidFile(page);
    await expect(upload.cancelBtn).toBeVisible();
    await upload.cancelBtn.click();
    await expect(upload.submitBtn).toHaveCount(0);
  });

  test("displays backend validation errors", async ({ page }) => {
    await mockUploadError(page, "File processing failed — corrupt PDF");
    const upload = new UploadPage(page);
    await upload.goto();
    await setValidFile(page);
    await consentToUpload(page);
    await upload.submitBtn.click();
    await expect(page.getByTestId("upload-error")).toBeVisible({ timeout: 15_000 });
    await expect(page.getByTestId("upload-error")).toContainText("File processing failed");
  });
});
