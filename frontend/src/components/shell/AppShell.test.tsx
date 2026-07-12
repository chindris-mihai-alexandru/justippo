import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { AppShell } from "./AppShell";
import { AuthProvider } from "@/context/AuthContext";

vi.mock("next/navigation", () => ({
  usePathname: () => "/dashboard",
}));

const mockUseDemo = vi.fn<
  [],
  {
    status: "healthy" | "demo-mode" | "connecting" | "error";
    isDemoMode: boolean;
    fallbackData: null;
    retry: ReturnType<typeof vi.fn>;
  }
>(() => ({
  status: "healthy" as const,
  isDemoMode: false,
  fallbackData: null,
  retry: vi.fn(),
}));

vi.mock("@/context/DemoContext", () => ({
  useDemo: () => mockUseDemo(),
}));

describe("AppShell", () => {
  beforeEach(() => {
    mockUseDemo.mockReturnValue({
      status: "healthy",
      isDemoMode: false,
      fallbackData: null,
      retry: vi.fn(),
    });
  });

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

  it("shows offline banner when viewing sample data", () => {
    mockUseDemo.mockReturnValue({
      status: "demo-mode",
      isDemoMode: true,
      fallbackData: null,
      retry: vi.fn(),
    });

    render(
      <AuthProvider>
        <AppShell>
          <p>Content</p>
        </AppShell>
      </AuthProvider>
    );

    expect(screen.getByTestId("offline-banner")).toBeDefined();
    expect(screen.getByText("You're viewing sample data.")).toBeDefined();
  });
});
