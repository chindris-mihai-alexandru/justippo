import { test as base } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

type AccessibilityFixture = {
  scan: (options?: {
    exclude?: string[];
    include?: string[];
    disabledRules?: string[];
  }) => Promise<any>;
  assertNoViolations: (options?: {
    exclude?: string[];
    include?: string[];
    disabledRules?: string[];
  }) => Promise<void>;
};

export const test = base.extend<AccessibilityFixture>({
  scan: async ({ page }, use) => {
    await use(async (options = {}) => {
      const builder = new AxeBuilder({ page });
      if (options.exclude) builder.exclude(options.exclude);
      if (options.include) builder.include(options.include);
      if (options.disabledRules) {
        options.disabledRules.forEach((rule) => builder.disableRules(rule));
      }
      return await builder.analyze();
    });
  },
  assertNoViolations: async ({ page }, use) => {
    await use(async (options = {}) => {
      const builder = new AxeBuilder({ page });
      if (options.exclude) builder.exclude(options.exclude);
      if (options.include) builder.include(options.include);
      if (options.disabledRules) {
        options.disabledRules.forEach((rule) => builder.disableRules(rule));
      }
      const results = await builder.analyze();
      // Only fail on critical and serious violations; allow minor/moderate for now
      const violations = results.violations.filter(
        (v) => v.impact === "critical" || v.impact === "serious"
      );
      if (violations.length > 0) {
        const details = violations
          .map((v) => `${v.id} (${v.impact}): ${v.description}\n  Nodes: ${v.nodes.length}`)
          .join("\n");
        throw new Error(`Critical/serious accessibility violations found:\n${details}`);
      }
    });
  },
});

export { expect } from "@playwright/test";
