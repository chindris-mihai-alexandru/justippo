import { test, expect } from "@playwright/test";
import { SearchPage } from "../pages/search-page";
import { mockSearchSuccess, mockSearchError } from "../fixtures/api-mocks";
import { buildSSEStream, parseSSEStream } from "../fixtures/sse-helpers";

test.describe("Search flow", () => {
  test("renders empty state and allows searching", async ({ page }) => {
    const search = new SearchPage(page);
    await search.goto();
    await expect(
      page.getByText("Search public EU legal documents from EUR-Lex and official sources.")
    ).toBeVisible();
  });

  test("displays mocked search results", async ({ page }) => {
    await mockSearchSuccess(page);
    const search = new SearchPage(page);
    await search.goto("German residence permit extension");
    await expect(search.answerBlock).toBeVisible({ timeout: 15_000 });
    await expect(search.answerBlock).toContainText("German Residence Act");
    await expect(search.sourceCards.first()).toBeVisible();
  });

  test("shows error state and allows retry", async ({ page }) => {
    test.setTimeout(45_000);
    await mockSearchError(page);
    const search = new SearchPage(page);
    await search.goto("trigger error");
    await expect(search.errorBox).toBeVisible({ timeout: 25_000 });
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
