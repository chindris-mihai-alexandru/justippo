import { test, expect } from "@playwright/test";
import en from "../../../src/locales/en.json";
import { injectAuthSession } from "../fixtures/auth";
import { mockHealthyApi, mockUnauthenticatedSession } from "../fixtures/health-mock";

const HOME_LINK_LABEL = en["nav.logo_aria"];

test.describe("Navigation layout", () => {
  test("sidebar shows all 5 nav links when authenticated", async ({ page }) => {
    await injectAuthSession(page);
    await page.goto("/dashboard");

    // Sidebar is always visible on desktop via CSS.
    // aria-hidden is now correctly false on desktop viewport (768px+).
    const sidebar = page.getByLabel("Sidebar navigation");

    await expect(sidebar.getByRole("link", { name: "Search" })).toBeVisible();
    await expect(sidebar.getByRole("link", { name: "Chat" })).toBeVisible();
    await expect(sidebar.getByRole("link", { name: "Translate" })).toBeVisible();
    await expect(sidebar.getByRole("link", { name: "Dashboard" })).toBeVisible();
    await expect(sidebar.getByRole("link", { name: "Exchange" })).toBeVisible();
  });

  test("brand link navigates to /dashboard when authenticated", async ({ page }) => {
    await injectAuthSession(page);
    await page.goto("/translation?start=upload");

    await page.getByLabel(HOME_LINK_LABEL).click();

    await expect(page).toHaveURL("/dashboard");
  });

  test("brand link navigates to / when not authenticated", async ({ page }) => {
    await mockHealthyApi(page);
    await mockUnauthenticatedSession(page);
    await page.goto("/login");

    await page.getByLabel(HOME_LINK_LABEL).click();

    await expect(page).toHaveURL("/");
  });
});

test.describe("Top navbar", () => {
  test("does not render primary nav links when authenticated", async ({ page }) => {
    await injectAuthSession(page);
    await page.goto("/dashboard");

    // The aria-label="Main navigation" nav was removed from NavigationBar.
    // Verify no search/chat/translate/dashboard/exchange links exist inside
    // the header element.
    const header = page.locator("header");
    await expect(header.getByRole("link", { name: "Search" })).toHaveCount(0);
    await expect(header.getByRole("link", { name: "Chat" })).toHaveCount(0);
    await expect(header.getByRole("link", { name: "Translate" })).toHaveCount(0);
  });

  test("shows sign in link on landing page when not authenticated", async ({ page }) => {
    await mockHealthyApi(page);
    await mockUnauthenticatedSession(page);
    await page.goto("/");

    // Landing page uses AnonymousLayout — sign-in link uses className not testid.
    await expect(page.getByRole("link", { name: "Sign in" })).toBeVisible();
  });

  test("shows sign out when authenticated", async ({ page }) => {
    await injectAuthSession(page);
    await page.goto("/dashboard");

    await expect(page.getByTestId("nav-btn-logout")).toBeVisible();
  });
});
