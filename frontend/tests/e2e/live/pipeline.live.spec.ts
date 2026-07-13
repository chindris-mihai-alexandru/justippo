import path from "node:path";
import { expect, test, type Request } from "@playwright/test";

function requiredEnvironment(name: "LIVE_TEST_EMAIL" | "LIVE_TEST_PASSWORD"): string {
  const value = process.env[name];
  if (!value) {
    throw new Error(`${name} is required for the post-deployment live suite`);
  }
  return value;
}

function isPipelineRequest(request: Request): boolean {
  return ["/api/v1/documents/", "/api/v1/translate/", "/api/v1/search/"].some((pathname) =>
    request.url().includes(pathname)
  );
}

test("deployed email/password, OCR, translation, and SSE search pipeline", async ({ page }) => {
  const pipelineRequests: string[] = [];
  page.on("request", (request) => {
    if (isPipelineRequest(request)) {
      pipelineRequests.push(request.url());
    }
  });

  await page.goto("/");
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  await expect(page.getByRole("link", { name: /create|start|register/i }).first()).toBeVisible();

  await page.goto("/login");
  await page.getByTestId("login-email").fill(requiredEnvironment("LIVE_TEST_EMAIL"));
  await page.getByTestId("login-password").fill(requiredEnvironment("LIVE_TEST_PASSWORD"));
  await page.getByTestId("login-submit").click();
  await expect(page).toHaveURL(/\/dashboard(?:\?|$)/);
  await expect(page.getByTestId("nav-btn-logout")).toBeVisible();

  await page.goto("/upload");
  const uploadResponse = page.waitForResponse(
    (response) =>
      response.request().method() === "POST" && response.url().includes("/api/v1/documents/")
  );
  await page
    .locator('input[type="file"]')
    .setInputFiles(
      path.resolve(__dirname, "../../../../docs/visual-audit/upload/desktop/success.png")
    );
  await page.getByTestId("upload-lang-select").selectOption("de");
  await page.getByTestId("upload-gdpr-consent").check();
  await page.getByRole("button", { name: "Upload for analysis" }).click();
  const completedUploadResponse = await uploadResponse;
  expect(completedUploadResponse.ok()).toBe(true);
  const uploadResult = (await completedUploadResponse.json()) as {
    readonly pages?: readonly { readonly text?: string }[];
  };
  expect(uploadResult.pages?.some((page) => Boolean(page.text?.trim()))).toBe(true);
  await expect(page.getByText("Document processed")).toBeVisible({ timeout: 60_000 });

  const translationResponse = page.waitForResponse(
    (response) =>
      response.request().method() === "POST" && response.url().includes("/api/v1/translate/")
  );
  await page.goto("/translation");
  const completedTranslationResponse = await translationResponse;
  expect(completedTranslationResponse.ok()).toBe(true);
  const translationResult = (await completedTranslationResponse.json()) as {
    readonly status?: string;
    readonly translated_pages?: readonly { readonly text?: string }[];
  };
  expect(translationResult.status).toBe("done");
  expect(translationResult.translated_pages?.some((page) => Boolean(page.text?.trim()))).toBe(true);
  await expect(page.getByTestId("viewer-panel-translated").first()).toBeVisible({
    timeout: 60_000,
  });

  await page.goto("/search");
  await page.locator("#search-input").fill("residence permit renewal");
  await page.getByRole("button", { name: "Search" }).click();
  await expect(page.getByTestId("search-source-card").first()).toBeVisible({ timeout: 60_000 });

  expect(pipelineRequests.some((url) => url.includes("/api/v1/documents/"))).toBe(true);
  expect(pipelineRequests.some((url) => url.includes("/api/v1/translate/"))).toBe(true);
  expect(pipelineRequests.some((url) => url.includes("/api/v1/search/"))).toBe(true);
});
