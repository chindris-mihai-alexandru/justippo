import { defineConfig, devices } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

/**
 * Playwright E2E configuration — EvidenceEU Frontend
 *
 * Design choices:
 * - Runs against the static Next.js export (`bun run build:export`) so tests exercise
 *   the production bundle and do not depend on a live dev server.
 * - CI runs Chromium + Firefox + WebKit for cross-browser coverage. Local runs
 *   default to Chromium to keep feedback fast; set CI=true or use test:e2e:ci
 *   to run all browsers locally.
 * - Network routes in tests mock the backend (Task #19 is still open), so
 *   the suite is deterministic and fast.
 * - Traces are captured on the first retry of a failed test only.
 * - axe-core accessibility scanning runs on every page load via test fixtures.
 */

const CI = !!process.env.CI;
const BASE_URL = process.env.PLAYWRIGHT_BASE_URL ?? "http://localhost:3000";
const IS_REMOTE = !BASE_URL.startsWith("http://localhost");

export default defineConfig({
  testDir: "./tests/e2e/specs",
  outputDir: "./test-results",
  timeout: IS_REMOTE ? 60_000 : 30_000,
  expect: { timeout: IS_REMOTE ? 15_000 : 10_000 },
  fullyParallel: true,
  forbidOnly: CI,
  retries: CI ? 2 : 0,
  workers: CI ? 4 : undefined,
  reporter: [["list"], ["html", { outputFolder: "playwright-report" }]],
  use: {
    baseURL: BASE_URL,
    trace: "on-first-retry",
    screenshot: "only-on-failure",
    actionTimeout: IS_REMOTE ? 15_000 : 10_000,
    navigationTimeout: IS_REMOTE ? 30_000 : 15_000,
  },
  projects: CI
    ? [
        { name: "chromium", use: { ...devices["Desktop Chrome"] } },
        { name: "firefox", use: { ...devices["Desktop Firefox"] } },
        { name: "webkit", use: { ...devices["Desktop Safari"] } },
      ]
    : [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
  // Start a local static server ONLY when testing against a local URL.
  // When PLAYWRIGHT_BASE_URL points to a deployed remote URL (e.g.
  // BrowserStack E2E or smoke tests), skip the local server entirely —
  // the deployed URL already serves content.
  webServer: BASE_URL.startsWith("http://localhost")
    ? {
        command: "cd out && python3 -m http.server 3000",
        url: BASE_URL,
        reuseExistingServer: !CI,
        timeout: 120_000,
      }
    : undefined,
});