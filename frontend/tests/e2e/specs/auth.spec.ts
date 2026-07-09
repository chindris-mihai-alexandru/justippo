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

    // Fill form
    await authPage.fillForm("testuser");
    await authPage.submit();

    // Should show loading state
    await expect(authPage.loadingState).toBeVisible({ timeout: 5_000 });
  });

  test("error banner appears on error", async ({ page }) => {
    await page.goto("/upload");
    await authPage.overlay.waitFor({ state: "visible", timeout: 10_000 });

    // Mock API to return error
    await page.route("**/api/**", async (route) => {
      await route.fulfill({
        status: 401,
        json: { error: "Invalid credentials" },
      });
    });

    await authPage.fillForm("baduser", "badpass");
    await authPage.submit();

    // Should show error banner
    await expect(authPage.errorBanner).toBeVisible({ timeout: 5_000 });
    await expect(authPage.errorBanner).toContainText("Invalid credentials");
  });

  test("logout button appears in nav after login", async ({ page, browserName }) => {
    test.skip(browserName === "webkit", "<dialog> showModal() unreliable in WebKit on BrowserStack");
    
    await page.goto("/");
    await authPage.openFromNav();
    await authPage.fillForm("bob");
    await authPage.submit();

    // Wait for modal to close (login completes)
    await authPage.overlay.waitFor({ state: "hidden", timeout: 10_000 });
    
    // Nav should show logout
    await expect(authPage.navLogoutBtn).toBeVisible({ timeout: 10_000 });
    await expect(authPage.navLogoutBtn).toContainText("Sign out");
    await expect(authPage.navLoginBtn).toBeHidden();
  });

  test("logout clears session and nav shows sign in", async ({ page, browserName }) => {
    test.skip(browserName === "webkit", "<dialog> showModal() unreliable in WebKit on BrowserStack");
    
    await page.goto("/");
    await authPage.openFromNav();
    await authPage.fillForm("charlie");
    await authPage.submit();

    await authPage.overlay.waitFor({ state: "hidden", timeout: 10_000 });

    // Verify logged in
    await expect(authPage.navLogoutBtn).toBeVisible({ timeout: 10_000 });

    // Logout
    await authPage.logoutFromNav();

    // Verify logged out
    await expect(authPage.navLoginBtn).toBeVisible();
    await expect(authPage.navLogoutBtn).toBeHidden();

    const sessionStr = await page.evaluate(() => sessionStorage.getItem("evidence-eu-auth-session"));
    expect(sessionStr).toBeNull();
  });

  test("authenticated user goes directly to /upload without modal", async ({ page }) => {
    await page.goto("/");
    await authPage.openFromNav();
    await authPage.fillForm("dave");
    await authPage.submit();

    await authPage.overlay.waitFor({ state: "hidden", timeout: 10_000 });

    // Now navigate to /upload
    await page.goto("/upload");

    // Modal should NOT appear
    await expect(authPage.overlay).toBeHidden({ timeout: 5_000 });

    // Upload content should be visible - check for dropzone
    await expect(page.locator(".dropzone")).toBeVisible({ timeout: 10_000 });
  });
});