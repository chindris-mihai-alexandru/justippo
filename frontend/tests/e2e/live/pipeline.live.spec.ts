import path from "node:path";
import { expect, test, type Request, type Response } from "@playwright/test";

function isPipelineRequest(request: Request): boolean {
  return ["/api/v1/documents/", "/api/v1/translate/", "/api/v1/search/"].some((pathname) =>
    request.url().includes(pathname)
  );
}

function sseEventTypes(body: string): readonly string[] {
  return [...body.matchAll(/^event:\s*(.+)$/gm)].map((match) => match[1].trim());
}

async function completedSearchBody(response: Response): Promise<string> {
  expect(response.ok(), `Search returned HTTP ${response.status()}`).toBe(true);
  const body = await response.text();
  const eventTypes = sseEventTypes(body);

  expect(eventTypes, `Incomplete Search SSE stream:\n${body}`).toContain("results_complete");
  expect(eventTypes, `Incomplete Search SSE stream:\n${body}`).toContain("done");
  expect(eventTypes, `Search returned an application error:\n${body}`).not.toContain("error");

  return body;
}

test("deployed authenticated OCR, translation, and SSE search pipeline", async ({ page }) => {
  const pipelineRequests: string[] = [];

  // The live pipeline suite verifies product APIs, not the external Matrix
  // authorization provider. Stub only EvidenceEU's opaque session-status
  // boundary; document, translation, and search requests remain fully live.
  await page.route("**/api/v1/auth/matrix/session", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        authenticated: true,
        user_id: "@ci-pipeline:matrix.org",
        device_id: "CI_PIPELINE",
      }),
    });
  });

  page.on("request", (request) => {
    if (isPipelineRequest(request)) {
      pipelineRequests.push(request.url());
    }
  });

  await page.goto("/");
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  await expect(page.getByRole("link", { name: /create|start|register/i }).first()).toBeVisible();

  await page.goto("/dashboard");
  await expect(page.getByTestId("nav-btn-logout")).toBeVisible();

  await page.goto("/translation?start=upload");
  const uploadResponse = page.waitForResponse(
    (response) =>
      response.request().method() === "POST" && response.url().includes("/api/v1/documents/")
  );
  await page
    .locator('input[type="file"]')
    .setInputFiles(
      path.resolve(__dirname, "../../../../docs/visual-audit/upload/desktop/success.png")
    );
  await page.getByTestId("upload-gdpr-consent").check();
  await page.getByTestId("translation-lang-select").selectOption("de");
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
      response.request().method() === "POST" && response.url().includes("/api/v1/translate/"),
    { timeout: 60_000 }
  );
  await page.getByRole("button", { name: "Continue to translation" }).click();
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
  const searchResponse = page.waitForResponse(
    (response) =>
      response.request().method() === "GET" && response.url().includes("/api/v1/search/"),
    { timeout: 60_000 }
  );
  await page.getByRole("button", { name: "Search" }).click();
  const searchBody = await completedSearchBody(await searchResponse);

  if (sseEventTypes(searchBody).includes("result")) {
    await expect(page.getByTestId("search-source-card").first()).toBeVisible({ timeout: 15_000 });
  } else {
    await expect(page.getByText("No results found. Try different keywords.")).toBeVisible({
      timeout: 15_000,
    });
  }

  expect(pipelineRequests.some((url) => url.includes("/api/v1/documents/"))).toBe(true);
  expect(pipelineRequests.some((url) => url.includes("/api/v1/translate/"))).toBe(true);
  expect(pipelineRequests.some((url) => url.includes("/api/v1/search/"))).toBe(true);
});
