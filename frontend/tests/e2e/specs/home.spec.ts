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
    await expect(page.getByRole("link", { name: "Get started free" })).toBeVisible();
    await expect(page.getByRole("link", { name: "See how it works" })).toBeVisible();
  });

  test("primary CTA navigates to registration", async ({ page }) => {
    await page.goto("/");
    await page.getByRole("link", { name: "Get started free" }).click();
    await expect(page).toHaveURL(/\/register/);
  });

  test("secondary CTA navigates to the how-it-works section", async ({ page }) => {
    await page.goto("/");
    await page.getByRole("link", { name: "See how it works" }).click();
    await expect(page).toHaveURL(/\/#how-it-works$/);
    await expect(page.getByRole("region", { name: "Solution pillars" })).toBeVisible();
  });
});
