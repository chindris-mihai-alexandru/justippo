import { type Page } from "@playwright/test";

export async function injectAuthSession(page: Page) {
  await page.goto("/");
  await page.evaluate(() => {
    localStorage.setItem("evidenceeu_auth", "true");
  });
}
