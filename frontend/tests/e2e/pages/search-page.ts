import type { Page, Locator } from "@playwright/test";

/**
 * Page Object: Search page (/search)
 */
export class SearchPage {
  readonly page: Page;
  readonly answerBlock: Locator;
  readonly sourceList: Locator;
  readonly sourceCards: Locator;
  readonly errorBox: Locator;
  readonly retryButton: Locator;
  readonly resultsHeader: Locator;

  constructor(page: Page) {
    this.page = page;
    this.answerBlock = page.locator('[data-testid="search-answer"]');
    this.sourceList = page.locator('[data-testid="search-source-list"]');
    this.sourceCards = page.locator('[data-testid="search-source-card"]');
    this.errorBox = page.locator('[data-testid="search-error-box"]');
    this.retryButton = page.locator("#search-retry");
    this.resultsHeader = page.locator('[data-testid="search-results-header"]');
  }

  async goto(query?: string): Promise<void> {
    const url = query ? `/search?q=${encodeURIComponent(query)}` : "/search";
    await this.page.goto(url);
  }
}
