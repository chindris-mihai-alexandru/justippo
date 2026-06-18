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
    // Wait for React to re-render and remove the `disabled` attribute from
    // the submit button. Uses waitForSelector with :not([disabled]) to poll
    // the DOM directly, avoiding Playwright actionability checks that time
    // out on WebKit (where the element may be resolved but considered
    // "not stable" by the rendering pipeline).
    await this.page.locator("#home-search-submit:not([disabled])").waitFor({ timeout: 30_000 });
    await this.searchSubmit.click();
  }
}
