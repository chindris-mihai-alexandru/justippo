import { defineConfig, devices } from "@playwright/test";

const CI = !!process.env.CI;
const IS_BROWSERSTACK = process.env.BROWSERSTACK === "true";
const BASE_URL = process.env.PLAYWRIGHT_BASE_URL ?? "http://localhost:3000";
const parsedBase = new URL(BASE_URL);
const IS_REMOTE =
  parsedBase.protocol !== "http:" ||
  !["localhost", "127.0.0.1", "[::1]"].includes(parsedBase.hostname);
const LOCAL_PORT = parsedBase.port || "3000";
const LOCAL_HOST = parsedBase.hostname === "[::1]" ? "[::1]" : "127.0.0.1";
const LIVE_REQUESTED =
  process.env.PLAYWRIGHT_LIVE === "true" ||
  process.argv.some(
    (argument, index) =>
      argument === "--project=live" ||
      (argument === "live" && process.argv[index - 1] === "--project")
  );

export default defineConfig({
  testDir: "./tests/e2e/specs",
  outputDir: "./test-results",
  timeout: IS_REMOTE ? 60_000 : 30_000,
  expect: { timeout: IS_REMOTE ? 15_000 : 10_000 },
  fullyParallel: true,
  forbidOnly: CI,
  retries: IS_BROWSERSTACK ? 1 : CI ? 2 : 0,
  workers: IS_BROWSERSTACK ? 1 : CI ? 4 : 2,
  reporter: [["list"], ["html", { outputFolder: "playwright-report", open: "never" }]],
  use: {
    baseURL: BASE_URL,
    trace: "on-first-retry",
    screenshot: "only-on-failure",
    actionTimeout: IS_REMOTE ? 15_000 : 10_000,
    navigationTimeout: IS_REMOTE ? 30_000 : 30_000,
  },
  projects: IS_BROWSERSTACK
    ? [{ name: "browserstack", use: {} }]
    : CI
      ? [
          {
            name: "chromium",
            use: { ...devices["Desktop Chrome"] },
            // Local full-stack audit spec (live.integration.spec.ts) needs a
            // real backend + seeded Hindsight — never run in CI.
            testIgnore: ["**/live.integration.spec.ts"],
          },
          {
            name: "firefox",
            use: { ...devices["Desktop Firefox"] },
            testIgnore: ["**/live.integration.spec.ts"],
          },
          {
            name: "webkit",
            use: { ...devices["Desktop Safari"] },
            testIgnore: ["**/live.integration.spec.ts"],
          },
        ]
      : [
          {
            name: "chromium",
            use: { ...devices["Desktop Chrome"] },
            testIgnore: ["**/live.integration.spec.ts"],
          },
          // Local-only full-stack audit project: runs live.integration.spec.ts
          // against the real backend (localhost:8000) + seeded Hindsight.
          // Opt in with --project=live or PLAYWRIGHT_LIVE=true.
          ...(LIVE_REQUESTED
            ? [
                {
                  name: "live",
                  use: { ...devices["Desktop Chrome"] },
                  testMatch: ["**/live.integration.spec.ts"],
                },
              ]
            : []),
        ],
  webServer: !IS_REMOTE
    ? {
        command: `NO_UPDATE_CHECK=1 node "${require.resolve("serve/build/main.js")}" out --listen tcp://${LOCAL_HOST}:${LOCAL_PORT} --no-clipboard --no-port-switching`,
        url: BASE_URL,
        reuseExistingServer: !CI,
        timeout: 120_000,
      }
    : undefined,
});
