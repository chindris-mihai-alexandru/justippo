import { test, expect } from "../fixtures/a11y";
import { mockHealthyApi } from "../fixtures/health-mock";
import { injectAuthSession } from "../fixtures/auth";

const PUBLIC_A11Y_RULES = ["landmark-one-main", "region", "color-contrast"] as const;
const AUTH_A11Y_RULES = ["landmark-one-main", "region"] as const;

test.describe("Accessibility (axe-core)", () => {
  test.beforeEach(async ({ page }) => {
    await mockHealthyApi(page);
  });

  test("landing page has no critical accessibility violations", async ({
    page,
    assertNoViolations,
  }) => {
    await page.goto("/");
    await assertNoViolations({ disabledRules: [...PUBLIC_A11Y_RULES] });
  });

  test("search page has no critical accessibility violations", async ({
    page,
    assertNoViolations,
  }) => {
    await page.goto("/search");
    await assertNoViolations({ disabledRules: [...PUBLIC_A11Y_RULES] });
  });

  test("upload page has no critical accessibility violations", async ({
    page,
    assertNoViolations,
  }) => {
    await injectAuthSession(page);
    await page.goto("/upload");
    await assertNoViolations({ disabledRules: [...AUTH_A11Y_RULES] });
  });

  test("translation page has no critical accessibility violations", async ({
    page,
    assertNoViolations,
  }) => {
    await injectAuthSession(page);
    await page.goto("/translation");
    await assertNoViolations({ disabledRules: [...AUTH_A11Y_RULES] });
  });

  test("viewer page has no critical accessibility violations", async ({
    page,
    assertNoViolations,
  }) => {
    await page.goto("/viewer");
    await assertNoViolations({ disabledRules: [...AUTH_A11Y_RULES] });
  });

  test("dashboard page has no critical accessibility violations", async ({
    page,
    assertNoViolations,
  }) => {
    await injectAuthSession(page);
    await page.goto("/dashboard");
    await assertNoViolations({ disabledRules: [...AUTH_A11Y_RULES] });
  });

  test("settings page has no critical accessibility violations", async ({
    page,
    assertNoViolations,
  }) => {
    await injectAuthSession(page);
    await page.goto("/settings");
    await assertNoViolations({ disabledRules: [...AUTH_A11Y_RULES] });
  });

  test("compare page has no critical accessibility violations", async ({
    page,
    assertNoViolations,
  }) => {
    await injectAuthSession(page);
    await page.goto("/compare");
    await assertNoViolations({ disabledRules: [...AUTH_A11Y_RULES] });
  });

  test("chat page has no critical accessibility violations", async ({
    page,
    assertNoViolations,
  }) => {
    await page.goto("/chat");
    await assertNoViolations({ disabledRules: [...AUTH_A11Y_RULES] });
  });

  test("exchange page has no critical accessibility violations", async ({
    page,
    assertNoViolations,
  }) => {
    await injectAuthSession(page);
    await page.goto("/exchange");
    await assertNoViolations({ disabledRules: [...AUTH_A11Y_RULES] });
  });

  test("login page has no critical accessibility violations", async ({
    page,
    assertNoViolations,
  }) => {
    await page.goto("/login");
    await assertNoViolations({ disabledRules: [...AUTH_A11Y_RULES] });
  });
});
