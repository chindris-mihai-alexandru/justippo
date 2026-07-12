import { test, expect } from "@playwright/test";
import { SearchPage } from "../pages/search-page";
import { mockHealthyApi } from "../fixtures/health-mock";
import { buildSSEStream, parseSSEStream } from "../fixtures/sse-helpers";

const EMPTY_STATE_TEXT =
  "Search public EU legal documents from EUR-Lex and official sources.";

const DEMO_BANNER_TEXT = "You're viewing sample data.";

/** Force demo-fallback mode so search results come from /demo-fallback.json (no live SSE). */
async function mockDemoMode(page: import("@playwright/test").Page) {
  await page.route("**/api/v1/health/**", (route) => route.abort("failed"));
}


test.describe("Search flow", () => {
  test.beforeEach(async ({ page }) => {
    await mockHealthyApi(page);
  });

  test("renders empty state and allows searching", async ({ page }) => {
    const search = new SearchPage(page);
    await search.goto();
    await expect(page.getByText(EMPTY_STATE_TEXT)).toBeVisible();
    await expect(search.searchInput).toBeVisible();
  });

  test("displays demo fallback search results", async ({ page }) => {
    test.setTimeout(45_000);
    await mockDemoMode(page);
    const search = new SearchPage(page);
    await search.goto();
    await expect(page.getByText(DEMO_BANNER_TEXT)).toBeVisible({ timeout: 20_000 });
    await search.searchInput.fill("residence permit");
    await search.searchSubmit.click();
    await expect(search.answerBlock).toBeVisible({ timeout: 15_000 });
    await expect(search.answerBlock).toContainText("AufenthG");
    await expect(search.sourceCards.first()).toBeVisible();
  });

  test("shows error state and allows retry", async ({ page }) => {
    test.setTimeout(60_000);
    await page.route("**/api/v1/search/**", (route) => route.abort("failed"));
    const search = new SearchPage(page);
    await search.goto();
    await search.searchInput.fill("trigger error");
    await search.searchSubmit.click();
    await expect(search.errorBox).toBeVisible({ timeout: 40_000 });
    await expect(search.retryButton).toBeVisible();
  });

  test("SSE stream returns typed events", () => {
    const events = [
      { type: "result" as const, data: { answer: "Hello" } },
      { type: "source" as const, data: { title: "EU Doc" } },
      { type: "done" as const },
    ];
    const stream = buildSSEStream(events);
    const parsed = parseSSEStream(stream);
    expect(parsed).toHaveLength(3);
    expect(parsed[0].type).toBe("result");
    expect(parsed[2].type).toBe("done");
  });

  test("SSE stream surfaces errors before done sentinel", () => {
    const events = [
      { type: "error" as const, data: { message: "RAG timeout" } },
      { type: "done" as const },
    ];
    const parsed = parseSSEStream(buildSSEStream(events));
    expect(parsed[0].type).toBe("error");
    expect(parsed[1].type).toBe("done");
  });
});
