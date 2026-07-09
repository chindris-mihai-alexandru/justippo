import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { SettingsView } from "./SettingsView";

vi.mock("@/hooks/useSettingsState", () => ({
  useSettingsState: () => ({
    status: "success",
    settings: { theme: "system", language: "en", notifications: true },
    saved: false,
    updateSettings: vi.fn(),
    save: vi.fn(),
  }),
}));

describe("SettingsView", () => {
  it("renders heading", () => {
    render(<SettingsView />);
    expect(screen.getByText("Settings")).toBeDefined();
  });

  it("renders save button", () => {
    render(<SettingsView />);
    expect(screen.getByText("Save Settings")).toBeDefined();
  });
});
