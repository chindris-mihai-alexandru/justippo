import { fireEvent, screen, waitFor, within } from "@testing-library/react";
import { beforeEach, describe, it, expect, vi } from "vitest";
import { NavigationBar } from "./NavigationBar";
import { AuthProvider } from "@/context/AuthContext";
import { renderWithI18n as render } from "@/test-utils";

// Use the real useT hook so language switching resolves German locale text.
vi.unmock("@/hooks/useT");

function renderWithAuth() {
  return render(
    <AuthProvider>
      <NavigationBar />
    </AuthProvider>
  );
}

describe("NavigationBar", () => {
  beforeEach(() => {
    localStorage.clear();
    document.cookie = "NEXT_LOCALE=; Max-Age=0; Path=/";
    document.documentElement.lang = "en";
  });

  it("renders brand link", () => {
    renderWithAuth();
    expect(screen.getByLabelText("EvidenceEU home")).toBeDefined();
  });

  it("renders skip-to-content link", () => {
    renderWithAuth();
    expect(screen.getByText("Skip to content")).toBeDefined();
  });

  it("renders main navigation", () => {
    renderWithAuth();
    const navigation = screen.getByLabelText("Main navigation");
    expect(
      within(navigation)
        .getAllByRole("link")
        .map((link) => link.textContent)
    ).toEqual(["Search", "Chat", "Translate"]);
  });

  it("renders authenticated navigation and settings as an account utility", async () => {
    localStorage.setItem("evidenceeu_auth", "true");
    renderWithAuth();

    const navigation = screen.getByLabelText("Main navigation");
    expect(
      (await within(navigation).findAllByRole("link")).map((link) => link.textContent)
    ).toEqual(["Search", "Chat", "Translate", "Dashboard", "Exchange"]);
    expect(await screen.findByRole("link", { name: "Account settings" })).toHaveAttribute(
      "href",
      "/settings"
    );
  });

  it("changes and persists the interface language", async () => {
    localStorage.setItem("evidenceeu_auth", "true");
    renderWithAuth();

    const languageSelect = await screen.findByTestId("interface-language-select");
    fireEvent.change(languageSelect, { target: { value: "de" } });

    await waitFor(() => {
      expect(languageSelect).toHaveValue("de");
      expect(screen.getByText("Übersetzen")).toBeInTheDocument();
    });
    expect(document.documentElement.lang).toBe("de");
    expect(localStorage.getItem("evidenceeu_interface_language")).toBe("de");
    expect(document.cookie).toContain("NEXT_LOCALE=de");
  });
});
