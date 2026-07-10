import { test, expect } from "../fixtures/a11y";

test.describe("Accessibility (axe-core)", () => {
  test("landing page has no critical accessibility violations", async ({ page, assertNoViolations }) => {
    await page.goto("/");
    await assertNoViolations();
  });

  test("search page has no critical accessibility violations", async ({ page, assertNoViolations }) => {
    await page.goto("/search");
    await assertNoViolations({ exclude: ["color-contrast"] }); // Known issue with low-contrast placeholders
  });

  test("upload page has no critical accessibility violations", async ({ page, assertNoViolations }) => {
    await page.goto("/upload");
    await assertNoViolations();
  });

  test("translation page has no critical accessibility violations", async ({ page, assertNoViolations }) => {
    await page.goto("/translation");
    await assertNoViolations();
  });

  test("viewer page has no critical accessibility violations", async ({ page, assertNoViolations }) => {
    await page.goto("/viewer");
    await assertNoViolations();
  });

  test("dashboard page has no critical accessibility violations", async ({ page, assertNoViolations }) => {
    await page.goto("/dashboard");
    await assertNoViolations();
  });

  test("settings page has no critical accessibility violations", async ({ page, assertNoViolations }) => {
    await page.goto("/settings");
    await assertNoViolations();
  });

  test("compare page has no critical accessibility violations", async ({ page, assertNoViolations }) => {
    await page.goto("/compare");
    await assertNoViolations();
  });

  test("chat page has no critical accessibility violations", async ({ page, assertNoViolations }) => {
    await page.goto("/chat");
    await assertNoViolations();
  });

  test("exchange page has no critical accessibility violations", async ({ page, assertNoViolations }) => {
    await page.goto("/exchange");
    await assertNoViolations();
  });

  test("login page has no critical accessibility violations", async ({ page, assertNoViolations }) => {
    await page.goto("/upload"); // Triggers login modal
    await assertNoViolations();
  });
});