import { test, expect } from "@playwright/test";

test.describe("Home page", () => {
  test.beforeEach(async ({ page }) => {
    await page.route("**/api/v1/health/**", (route) =>
      route.fulfill({ status: 200, json: { status: "healthy" } })
    );
  });

  test("renders headline and CTA links", async ({ page }) => {
    await page.goto("/");
    const headline = page.locator("h1");
    await expect(headline).toBeVisible();
    await expect(page.getByRole("link", { name: "Upload a Document" })).toBeVisible();
    await expect(page.getByRole("link", { name: "Search Corpus" })).toBeVisible();
  });

  test("Upload CTA navigates to /upload", async ({ page }) => {
    await page.goto("/");
    await page.getByRole("link", { name: "Upload a Document" }).click();
    await expect(page).toHaveURL(/\/upload/);
  });

  test("Search CTA navigates to /search", async ({ page }) => {
    await page.goto("/");
    await page.getByRole("link", { name: "Search Corpus" }).click();
    await expect(page).toHaveURL(/\/search/);
  });
});
