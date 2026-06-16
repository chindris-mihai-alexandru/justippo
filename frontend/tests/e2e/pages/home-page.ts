import type { Page, Locator } from "@playwright/test";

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
    await this.searchSubmit.click();
  }
}
