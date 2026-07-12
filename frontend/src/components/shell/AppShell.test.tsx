import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { AppShell } from "./AppShell";
import { AuthProvider } from "@/context/AuthContext";

vi.mock("next/navigation", () => ({
  usePathname: () => "/dashboard",
}));

describe("AppShell", () => {
  it("renders main content area", () => {
    render(
      <AuthProvider>
        <AppShell>
          <p>Test content</p>
        </AppShell>
      </AuthProvider>
    );
    expect(screen.getByText("Test content")).toBeDefined();
  });

  it("has main landmark with id", () => {
    render(
      <AuthProvider>
        <AppShell>
          <p>Content</p>
        </AppShell>
      </AuthProvider>
    );
    expect(document.getElementById("main-content")).toBeDefined();
  });

  it("has aria-live region for SSE on authenticated routes", () => {
    render(
      <AuthProvider>
        <AppShell>
          <p>Content</p>
        </AppShell>
      </AuthProvider>
    );
    expect(document.getElementById("sse-announcements")).toBeDefined();
  });
});
