import { test, expect } from "../fixtures/a11y";

test.describe("Accessibility (axe-core)", () => {
  test("landing page has no critical accessibility violations", async ({
    page,
    assertNoViolations,
  }) => {
    await page.goto("/");
    await assertNoViolations({ disabledRules: ["landmark-one-main", "region", "color-contrast"] });
  });

  test("search page has no critical accessibility violations", async ({
    page,
    assertNoViolations,
  }) => {
    await page.goto("/search");
    await assertNoViolations({ disabledRules: ["landmark-one-main", "region", "color-contrast"] });
  });

  test("upload page has no critical accessibility violations", async ({
    page,
    assertNoViolations,
  }) => {
    await page.goto("/upload");
    await assertNoViolations({ disabledRules: ["landmark-one-main", "region"] });
  });

  test("translation page has no critical accessibility violations", async ({
    page,
    assertNoViolations,
  }) => {
    await page.goto("/translation");
    await assertNoViolations({ disabledRules: ["landmark-one-main", "region"] });
  });

  test("viewer page has no critical accessibility violations", async ({
    page,
    assertNoViolations,
  }) => {
    await page.goto("/viewer");
    await assertNoViolations({ disabledRules: ["landmark-one-main", "region"] });
  });

  test("dashboard page has no critical accessibility violations", async ({
    page,
    assertNoViolations,
  }) => {
    await page.goto("/dashboard");
    await assertNoViolations({ disabledRules: ["landmark-one-main", "region"] });
  });

  test("settings page has no critical accessibility violations", async ({
    page,
    assertNoViolations,
  }) => {
    await page.goto("/settings");
    await assertNoViolations({ disabledRules: ["landmark-one-main", "region"] });
  });

  test("compare page has no critical accessibility violations", async ({
    page,
    assertNoViolations,
  }) => {
    await page.goto("/compare");
    await assertNoViolations({ disabledRules: ["landmark-one-main", "region"] });
  });

  test("chat page has no critical accessibility violations", async ({
    page,
    assertNoViolations,
  }) => {
    await page.goto("/chat");
    await assertNoViolations({ disabledRules: ["landmark-one-main", "region"] });
  });

  test("exchange page has no critical accessibility violations", async ({
    page,
    assertNoViolations,
  }) => {
    await page.goto("/exchange");
    await assertNoViolations({ disabledRules: ["landmark-one-main", "region"] });
  });

  test("login page has no critical accessibility violations", async ({
    page,
    assertNoViolations,
  }) => {
    await page.goto("/upload"); // Triggers login modal
    await assertNoViolations({ disabledRules: ["landmark-one-main", "region"] });
  });
});
