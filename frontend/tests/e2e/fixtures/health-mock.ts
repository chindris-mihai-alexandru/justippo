import type { Page } from "@playwright/test";

/** Mock health endpoint so ConnectingOverlay does not block page content in E2E. */
export async function mockHealthyApi(page: Page): Promise<void> {
  await page.route("**/api/v1/health/**", (route) =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({ status: "healthy" }),
    })
  );
}
