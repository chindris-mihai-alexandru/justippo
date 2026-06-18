import { type Page, type Locator, expect } from "@playwright/test";

/**
 * Page Object: Home page (/)
 */
export class HomePage {
  readonly page: Page;
  readonly searchInput: Locator;
  readonly searchSubmit: Locator;
  readonly exampleQueries: Locator;
  readonly headline: Locator;

  constructor(page: Page) {
    this.page = page;
    this.searchInput = page.locator("#home-search-input");
    this.searchSubmit = page.locator("#home-search-submit");
    this.exampleQueries = page.locator('[data-testid="example-query"]');
    this.headline = page.locator("#hp-headline");
  }

  async goto(): Promise<void> {
    await this.page.goto("/");
  }

  async search(query: string): Promise<void> {
    await this.searchInput.fill(query);
    // Wait for React to re-render and enable the submit button before clicking.
    // On WebKit + Cloudflare Pages cold starts, the state update can lag
    // behind fill(), causing a flaky TimeoutError on the disabled button.
    await expect(this.searchSubmit).toBeEnabled();
    await this.searchSubmit.click();
  }
}
