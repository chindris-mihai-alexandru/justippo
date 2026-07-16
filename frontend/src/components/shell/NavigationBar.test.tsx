import { render, screen, within } from "@testing-library/react";
import { beforeEach, describe, it, expect } from "vitest";
import { NavigationBar } from "./NavigationBar";
import { AuthProvider } from "@/context/AuthContext";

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
});
