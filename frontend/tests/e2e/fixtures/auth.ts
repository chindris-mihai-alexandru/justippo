import { type Page } from "@playwright/test";
import { AUTH_STORAGE_KEY } from "../../../src/lib/auth-storage-keys";
import { mockHealthyApi, mockAuthenticatedSession } from "./health-mock";

/** Mark the current page's origin as signed in for builds that use localStorage auth. */
export async function seedAuthStorage(page: Page): Promise<void> {
  await page.evaluate((key) => localStorage.setItem(key, "true"), AUTH_STORAGE_KEY);
}

/**
 * Inject an authenticated session for E2E tests in either auth mode.
 *
 * Matrix builds (NEXT_PUBLIC_MATRIX_AUTH_PREVIEW_ENABLED=true) check
 * /api/v1/auth/matrix/session on mount; other builds read localStorage. The
 * init script seeds storage before app JS runs on every later navigation.
 */
export async function injectAuthSession(page: Page): Promise<void> {
  await mockHealthyApi(page);
  await mockAuthenticatedSession(page);
  await page.addInitScript((key) => localStorage.setItem(key, "true"), AUTH_STORAGE_KEY);
  await page.goto("/");
}
