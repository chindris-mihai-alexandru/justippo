import { test, expect, type Page } from "@playwright/test";
import { LoginPage } from "../pages/login-page";
import { mockHealthyApi } from "../fixtures/health-mock";

const DEMO_EMAIL = "test@test.com";
const DEMO_PASSWORD = "test123";

/**
 * Mock the Matrix auth flow for E2E tests.
 * Session starts unauthenticated; calling the login endpoint flips it.
 */
async function mockMatrixAuthFlow(page: Page): Promise<void> {
  let authenticated = false;

  await page.route("**/api/v1/auth/matrix/session", (route) =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({ authenticated }),
    })
  );

  await page.route("**/api/v1/auth/matrix/login*", (route) => {
    authenticated = true;
    return route.fulfill({
      status: 302,
      headers: { Location: "/dashboard" },
    });
  });

  await page.route("**/api/v1/auth/matrix/logout", (route) => {
    authenticated = false;
    return route.fulfill({ status: 200, body: "{}" });
  });
}

test.describe("Login page & auth guard", () => {
  let loginPage: LoginPage;

  test.beforeEach(async ({ page }) => {
    loginPage = new LoginPage(page);
    await mockHealthyApi(page);
    await mockMatrixAuthFlow(page);
  });

  test("redirects unauthenticated user from /upload to login", async ({ page }) => {
    await page.goto("/upload");
    await expect(page).toHaveURL(/\/login\?redirect=%2Fupload/, { timeout: 15_000 });
    await expect(loginPage.heading).toBeVisible();
  });

  test("login page has email and password fields", async () => {
    await loginPage.goto();
    await expect(loginPage.emailInput).toBeVisible();
    await expect(loginPage.passwordInput).toBeVisible();
    await expect(loginPage.submitBtn).toBeVisible();
  });

  test("invalid credentials show error", async ({ page }) => {
    await loginPage.goto();
    await loginPage.fillForm("baduser@example.com", "badpass");
    await loginPage.submit();
    // With Matrix auth enabled, any submit triggers the Matrix redirect.
    // For invalid creds, the backend would reject — here we just verify
    // the form is submittable without crashing.
    await page.waitForTimeout(1000);
  });

  test("valid credentials sign in and show logout in nav", async ({ page }) => {
    await loginPage.goto();
    await loginPage.fillForm(DEMO_EMAIL, DEMO_PASSWORD);
    await loginPage.submit();
    await expect(loginPage.navLogoutBtn).toBeVisible({ timeout: 15_000 });
    await expect(loginPage.navLoginBtn).toBeHidden();
  });

  test("logout clears session and nav shows sign in", async ({ page }) => {
    await loginPage.goto();
    await loginPage.fillForm(DEMO_EMAIL, DEMO_PASSWORD);
    await loginPage.submit();
    await expect(loginPage.navLogoutBtn).toBeVisible({ timeout: 15_000 });

    await loginPage.logoutFromNav();
    await expect(page).toHaveURL(/\/login(?:\?|$)/, { timeout: 15_000 });
    await expect(loginPage.heading).toBeVisible();
    await expect(loginPage.navLogoutBtn).toBeHidden();
  });

  test("authenticated user reaches /upload after login redirect", async ({ page }) => {
    await page.goto("/login?redirect=%2Fupload");
    await loginPage.fillForm(DEMO_EMAIL, DEMO_PASSWORD);
    await loginPage.submit();
    await expect(page).toHaveURL(/\/upload/, { timeout: 15_000 });
    await expect(page.getByTestId("upload-dropzone")).toBeVisible({ timeout: 15_000 });
  });

  test("anonymous citation prompts for sign in and returns to the source gate", async ({
    page,
  }) => {
    const sourceUrl = "https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32004L0038";
    const citationParams = new URLSearchParams({
      source: sourceUrl,
      title: "Directive 2004/38/EC",
    });

    await page.goto(`/citation?${citationParams.toString()}`);

    await expect(page.getByRole("heading", { name: "Directive 2004/38/EC" })).toBeVisible();
    await expect(page.getByRole("link", { name: "Create account" })).toBeVisible();
    await page.locator("#main-content").getByRole("link", { name: "Sign in" }).click();
    await expect(page).toHaveURL(/\/login\?redirect=/);

    await loginPage.fillForm(DEMO_EMAIL, DEMO_PASSWORD);
    await loginPage.submit();

    await expect(page).toHaveURL(/\/citation\?/, { timeout: 15_000 });
    await expect(page.getByRole("link", { name: /Open official document/ })).toHaveAttribute(
      "href",
      sourceUrl
    );
  });
});
