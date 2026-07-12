import { test, expect } from "@playwright/test";
import { LoginPage } from "../pages/login-page";

const DEMO_EMAIL = "test@test.com";
const DEMO_PASSWORD = "test123";

test.describe("Login page & auth guard", () => {
  let loginPage: LoginPage;

  test.beforeEach(async ({ page }) => {
    loginPage = new LoginPage(page);
  });

  test("redirects unauthenticated user from /upload to login", async ({ page }) => {
    await page.goto("/upload");
    await expect(page).toHaveURL(/\/login\?redirect=%2Fupload/, { timeout: 10_000 });
    await expect(loginPage.heading).toBeVisible();
  });

  test("login page has email and password fields", async () => {
    await loginPage.goto();
    await expect(loginPage.emailInput).toBeVisible();
    await expect(loginPage.passwordInput).toBeVisible();
    await expect(loginPage.submitBtn).toBeVisible();
  });

  test("invalid credentials show error", async () => {
    await loginPage.goto();
    await loginPage.fillForm("baduser@example.com", "badpass");
    await loginPage.submit();
    await expect(loginPage.formError).toBeVisible({ timeout: 10_000 });
  });

  test("valid credentials sign in and show logout in nav", async ({ page }) => {
    await loginPage.goto();
    await loginPage.fillForm(DEMO_EMAIL, DEMO_PASSWORD);
    await loginPage.submit();
    await expect(loginPage.navLogoutBtn).toBeVisible({ timeout: 10_000 });
    await expect(loginPage.navLoginBtn).toBeHidden();
  });

  test("logout clears session and nav shows sign in", async ({ page }) => {
    await loginPage.goto();
    await loginPage.fillForm(DEMO_EMAIL, DEMO_PASSWORD);
    await loginPage.submit();
    await expect(loginPage.navLogoutBtn).toBeVisible({ timeout: 10_000 });

    await loginPage.logoutFromNav();
    await expect(page).toHaveURL(/\/login\?redirect=%2Fdashboard/, { timeout: 10_000 });
    await expect(loginPage.navLoginBtn).toBeVisible();
    await expect(loginPage.navLogoutBtn).toBeHidden();
  });

  test("authenticated user reaches /upload after login redirect", async ({ page }) => {
    await page.goto("/login?redirect=%2Fupload");
    await loginPage.fillForm(DEMO_EMAIL, DEMO_PASSWORD);
    await loginPage.submit();
    await expect(page).toHaveURL(/\/upload/, { timeout: 10_000 });
    await expect(page.getByTestId("upload-dropzone")).toBeVisible({ timeout: 10_000 });
  });
});
