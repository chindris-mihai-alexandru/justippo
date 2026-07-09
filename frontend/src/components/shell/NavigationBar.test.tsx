import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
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
    expect(screen.getByLabelText("Main navigation")).toBeDefined();
  });
});
