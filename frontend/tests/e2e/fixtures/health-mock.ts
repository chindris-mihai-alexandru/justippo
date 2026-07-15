import type { Page } from "@playwright/test";

/** Mock health + auth session endpoints so ConnectingOverlay and RequireAuth
 * do not block page content or redirect unexpectedly in E2E tests.
 *
 * The Matrix auth session mock returns `authenticated: false` so that
 * RequireAuth redirects unauthenticated users to /login — matching the
 * BrowserStack smoke test expectation.
 */
export async function mockHealthyApi(page: Page): Promise<void> {
  await page.route("**/api/v1/health/**", (route) =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({ status: "healthy" }),
    })
  );

  await page.route("**/api/v1/auth/matrix/session", (route) =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({ authenticated: false }),
    })
  );
}
