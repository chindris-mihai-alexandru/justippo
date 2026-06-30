import { test, expect } from "@playwright/test";
import { AuthModalPage } from "../pages/auth-modal-page";

test.describe("Matrix Login Modal & Auth Guard", () => {
  let authPage: AuthModalPage;

  test.beforeEach(async ({ page }) => {
    authPage = new AuthModalPage(page);
  });

  test("shows login modal when unauthenticated user visits /upload", async ({ page }) => {
    await page.goto("/upload");
    await expect(authPage.modal).toBeVisible();
    await expect(authPage.title).toContainText("Sign in with Matrix");
  });

  test("modal has GDPR consent checkbox", async ({ page }) => {
    await page.goto("/upload");
    await expect(authPage.gdprCheckbox).toBeVisible();
    await expect(page.locator("label[for='matrix-gdpr-consent']")).toContainText("GDPR Article 5");
  });

  test("connect button disabled until checkbox checked", async ({ page }) => {
    await page.goto("/upload");
    
    // Fill required text fields
    await authPage.fillForm("testuser");
    
    // Button should be disabled because GDPR is unchecked
    await expect(authPage.connectBtn).toBeDisabled();
    
    // Check GDPR
    await authPage.checkGdpr();
    
    // Button should now be enabled
    await expect(authPage.connectBtn).toBeEnabled();
  });

  test("successful login stores session and redirects", async ({ page }) => {
    await page.goto("/upload");
    
    await authPage.fillForm("alice", "matrix.org");
    await authPage.checkGdpr();
    await authPage.connect();
    
    // Modal should close
    await expect(authPage.modal).toBeHidden();
    
    // Should be on the upload page (redirected)
    await expect(page).toHaveURL(/\/upload/);
    
    // Upload page content should be visible (e.g. the file input)
    await expect(page.locator("#file-input")).toBeAttached();
    
    // Check sessionStorage via evaluate
    const sessionStr = await page.evaluate(() => sessionStorage.getItem("evidence-eu-auth-session"));
    expect(sessionStr).toBeTruthy();
    
    if (sessionStr) {
      const session = JSON.parse(sessionStr);
      expect(session.userId).toBe("@alice:matrix.org");
      expect(session.displayName).toBe("alice");
    }
  });

  test("logout button appears in nav after login", async ({ page, browserName }) => {
    test.skip(browserName === "webkit", "<dialog> showModal() unreliable in WebKit on BrowserStack");
    // Navigate to home, click login in nav
    await page.goto("/");
    await authPage.openFromNav();
    
    await authPage.fillForm("bob");
    await authPage.checkGdpr();
    await authPage.connect();
    
    // Nav should show logout
    await expect(authPage.navLogoutBtn).toBeVisible();
    await expect(authPage.navLogoutBtn).toContainText("bob");
    await expect(authPage.navLoginBtn).toBeHidden();
  });

  test("logout clears session and nav shows sign in", async ({ page, browserName }) => {
    test.skip(browserName === "webkit", "<dialog> showModal() unreliable in WebKit on BrowserStack");
    await page.goto("/");
    await authPage.openFromNav();
    await authPage.fillForm("charlie");
    await authPage.checkGdpr();
    await authPage.connect();
    
    // Verify logged in
    await expect(authPage.navLogoutBtn).toBeVisible();
    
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
    await authPage.checkGdpr();
    await authPage.connect();
    
    // Now navigate to /upload
    await page.goto("/upload");
    
    // Modal should NOT appear
    await expect(authPage.modal).toBeHidden();
    
    // Upload content should be visible
    await expect(page.locator("#file-input")).toBeAttached();
  });
});
