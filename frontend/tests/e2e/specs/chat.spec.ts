import { expect, test } from "@playwright/test";
import { LoginPage } from "../pages/login-page";

const SOURCE_URL = "https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32004L0038";

test("authenticated user can send a RAG question and receive a cited answer", async ({ page }) => {
  await page.route("**/api/v1/search/**", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "text/event-stream",
      headers: { "Cache-Control": "no-cache" },
      body: [
        "event: result",
        `data: ${JSON.stringify({
          id: "result-1",
          text: "Directive 2004/38/EC protects residence rights for EU citizens.",
          type: "world",
          chunk_id: "chunk-1",
          entities: ["EU citizens"],
          document_id: "eurlex-32004L0038",
          source_url: SOURCE_URL,
          source_title: "Directive 2004/38/EC",
          source_language: "en",
          rank: 1,
        })}`,
        "",
        "event: answer_chunk",
        `data: ${JSON.stringify({
          text: "EU citizens have residence rights under Directive 2004/38/EC.",
        })}`,
        "",
        "event: done",
        "data: [DONE]",
        "",
      ].join("\n"),
    });
  });

  const loginPage = new LoginPage(page);
  await loginPage.goto();
  await loginPage.fillForm("test@test.com", "test123");
  await loginPage.submit();
  await expect(loginPage.navLogoutBtn).toBeVisible({ timeout: 10_000 });
  await page.goto("/chat");

  await expect(page.getByTestId("chat-corpus-badge")).toHaveText("Public corpus — EUR-Lex");
  const questionInput = page.getByLabel("What would you like to know about EU law?");
  const sendButton = page.getByRole("button", { name: "Send" });
  await expect(sendButton).toBeDisabled();

  await questionInput.fill("What are the EU residence rights?");
  await expect(sendButton).toBeEnabled();
  await sendButton.click();

  await expect(page.getByText("What are the EU residence rights?")).toBeVisible();
  await expect(
    page.getByText("EU citizens have residence rights under Directive 2004/38/EC.")
  ).toBeVisible();
  await expect(page.getByRole("link", { name: "Directive 2004/38/EC" })).toHaveAttribute(
    "href",
    SOURCE_URL
  );
});
