import { test as base } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

type AccessibilityFixture = {
  scan: (options?: { exclude?: string[]; include?: string[]; rules?: string[] }) => Promise<any>;
  assertNoViolations: (options?: { exclude?: string[]; include?: string[]; rules?: string[] }) => Promise<void>;
};

export const test = base.extend<AccessibilityFixture>({
  scan: async ({ page }, use) => {
    await use(async (options = {}) => {
      const builder = new AxeBuilder({ page });
      if (options.exclude) builder.exclude(options.exclude);
      if (options.include) builder.include(options.include);
      if (options.rules) builder.withRules(options.rules);
      return await builder.analyze();
    });
  },
  assertNoViolations: async ({ page }, use) => {
    await use(async (options = {}) => {
      const builder = new AxeBuilder({ page });
      if (options.exclude) builder.exclude(options.exclude);
      if (options.include) builder.include(options.include);
      if (options.rules) builder.withRules(options.rules);
      const results = await builder.analyze();
      const violations = results.violations.filter((v) => v.impact !== "minor");
      if (violations.length > 0) {
        const details = violations
          .map((v) => `${v.id} (${v.impact}): ${v.description}\n  Nodes: ${v.nodes.length}`)
          .join("\n");
        throw new Error(`Accessibility violations found:\n${details}`);
      }
    });
  },
});

export { expect } from "@playwright/test";