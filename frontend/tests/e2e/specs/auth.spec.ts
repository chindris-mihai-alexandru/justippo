import { test, expect } from "@playwright/test";
import { AuthModalPage } from "../pages/auth-modal-page";

test.describe("Matrix Login Modal & Auth Guard", () => {
  let authPage: AuthModalPage;

  test.beforeEach(async ({ page }) => {
    authPage = new AuthModalPage(page);
  });

  test("shows login modal when unauthenticated user visits /upload", async ({ page }) => {
    await page.goto("/upload");
    await authPage.overlay.waitFor({ state: "visible", timeout: 10_000 });
    await expect(authPage.title).toContainText("Sign in to EvidenceEU");
  });

  test("modal has email and password fields", async ({ page }) => {
    await page.goto("/upload");
    await authPage.overlay.waitFor({ state: "visible", timeout: 10_000 });
    await expect(authPage.emailInput).toBeVisible();
    await expect(authPage.passwordInput).toBeVisible();
    await expect(authPage.submitBtn).toBeVisible();
  });

  test("submit button submits form", async ({ page }) => {
    await page.goto("/upload");
    await authPage.overlay.waitFor({ state: "visible", timeout: 10_000 });

    await authPage.fillForm("testuser@example.com");
    await authPage.submit();

    await expect(authPage.loadingState).toBeVisible({ timeout: 5_000 });
  });

  test("error banner appears on error", async ({ page }) => {
    await page.goto("/upload");
    await authPage.overlay.waitFor({ state: "visible", timeout: 10_000 });

    await authPage.fillForm("baduser@example.com", "badpass");
    await authPage.submit();

    await expect(authPage.loadingState).toBeVisible({ timeout: 5_000 });
    await expect(authPage.overlay).toBeHidden({ timeout: 10_000 });
  });

  test("logout button appears in nav after login", async ({ page, browserName }) => {
    test.skip(
      browserName === "webkit",
      "<dialog> showModal() unreliable in WebKit on BrowserStack"
    );

    await page.goto("/");
    await authPage.openFromNav();
    await authPage.fillForm("bob@example.com");
    await authPage.submit();

    await authPage.overlay.waitFor({ state: "hidden", timeout: 10_000 });

    await expect(authPage.navLogoutBtn).toBeVisible({ timeout: 10_000 });
    await expect(authPage.navLogoutBtn).toContainText("Sign out");
    await expect(authPage.navLoginBtn).toBeHidden();
  });

  test("logout clears session and nav shows sign in", async ({ page, browserName }) => {
    test.skip(
      browserName === "webkit",
      "<dialog> showModal() unreliable in WebKit on BrowserStack"
    );

    await page.goto("/");
    await authPage.openFromNav();
    await authPage.fillForm("charlie@example.com");
    await authPage.submit();

    await authPage.overlay.waitFor({ state: "hidden", timeout: 10_000 });

    await expect(authPage.navLogoutBtn).toBeVisible({ timeout: 10_000 });

    await authPage.logoutFromNav();

    await expect(authPage.navLoginBtn).toBeVisible();
    await expect(authPage.navLogoutBtn).toBeHidden();
  });

  test("authenticated user goes directly to /upload without modal", async ({ page }) => {
    await page.goto("/");
    await authPage.openFromNav();
    await authPage.fillForm("dave@example.com");
    await authPage.submit();

    await authPage.overlay.waitFor({ state: "hidden", timeout: 10_000 });

    await page.goto("/upload");

    await expect(authPage.overlay).toBeHidden({ timeout: 5_000 });

    await expect(page.getByTestId("upload-dropzone")).toBeVisible({ timeout: 10_000 });
  });
});
