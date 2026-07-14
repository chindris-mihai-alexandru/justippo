import { describe, expect, it } from "vitest";
import { buildCitationGatewayHref, trustedCitationUrl } from "./useCitationAccess";

describe("citation URL helpers", () => {
  it("accepts official EUR-Lex HTTPS URLs", () => {
    const source = "https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32004L0038";
    expect(trustedCitationUrl(source)).toBe(source);
  });

  it("rejects non-EU and credential-bearing URLs", () => {
    expect(trustedCitationUrl("https://example.com/document")).toBeNull();
    expect(trustedCitationUrl("https://user@eur-lex.europa.eu/document")).toBeNull();
    expect(trustedCitationUrl("http://eur-lex.europa.eu/document")).toBeNull();
  });

  it("builds a same-origin citation gateway path", () => {
    const href = buildCitationGatewayHref(
      "https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32004L0038",
      "Directive 2004/38/EC"
    );
    expect(href).toMatch(/^\/citation\?/);
    expect(new URLSearchParams(href.split("?")[1]).get("title")).toBe("Directive 2004/38/EC");
  });
});
