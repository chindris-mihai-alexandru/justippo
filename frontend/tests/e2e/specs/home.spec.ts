import { test, expect } from "@playwright/test";
import { HomePage } from "../pages/home-page";

test.describe("Home page", () => {
  test("renders headline and search bar", async ({ page }) => {
    const home = new HomePage(page);
    await home.goto();
    await expect(home.headline).toBeVisible();
    await expect(home.searchInput).toBeVisible();
    await expect(home.searchSubmit).toBeDisabled();
  });

  test("search navigates to search page with query", async ({ page }) => {
    const home = new HomePage(page);
    await home.goto();
    await home.search("EU patient rights directive");
    await expect(page).toHaveURL(/\/search\?q=/);
  });

  test("example query buttons populate the search input", async ({ page }) => {
    const home = new HomePage(page);
    await home.goto();
    const firstQuery = home.exampleQueries.first();
    const queryText = await firstQuery.textContent();
    // Wrap in expect.toPass() to handle WebKit dropping synthetic events during React hydration.
    // If the click fires before React is ready, it's dropped and the input never gets filled.
    await expect(async () => {
      await firstQuery.click();
      await expect(home.searchInput).toHaveValue(queryText ?? "");
    }).toPass({ timeout: 10_000 });
    await expect(home.searchSubmit).toBeEnabled();
  });
});
