import { type Page } from "@playwright/test";

export async function injectAuthSession(page: Page) {
  // Navigate to root to set session storage on the correct origin
  await page.goto("/");
  await page.evaluate(() => {
    sessionStorage.setItem("evidence-eu-auth-session", JSON.stringify({
      userId: "@test:matrix.org",
      displayName: "testuser",
      homeserver: "matrix.org",
      accessToken: "sprint-2-demo-token",
      loggedInAt: Date.now()
    }));
  });
}
