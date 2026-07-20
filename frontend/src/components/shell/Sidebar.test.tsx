import { screen, within } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { AuthProvider } from "@/context/AuthContext";
import { Sidebar } from "./Sidebar";
import { renderWithI18n as render } from "@/test-utils";

function renderSidebar() {
  return render(
    <AuthProvider>
      <Sidebar isOpen onClose={vi.fn()} />
    </AuthProvider>
  );
}

describe("Sidebar", () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it("renders the canonical public navigation", () => {
    renderSidebar();

    const navigation = screen.getByLabelText("Sidebar navigation");
    expect(
      within(navigation)
        .getAllByRole("link")
        .map((link) => link.textContent)
    ).toEqual(["Search", "Chat", "Translate"]);
  });

  it("renders the canonical authenticated navigation", async () => {
    localStorage.setItem("evidenceeu_auth", "true");
    renderSidebar();

    const navigation = screen.getByLabelText("Sidebar navigation");
    expect(
      (await within(navigation).findAllByRole("link")).map((link) => link.textContent)
    ).toEqual(["Search", "Chat", "Translate", "Dashboard", "Exchange"]);
  });
});
