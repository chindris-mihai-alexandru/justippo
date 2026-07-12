import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { ChatView } from "./ChatView";

vi.mock("@/context/AuthContext", () => ({
  useAuth: () => ({
    isAuthenticated: true,
    isLoading: false,
    login: vi.fn(),
    logout: vi.fn(),
    loginWithCredentials: vi.fn(),
  }),
}));

describe("ChatView authenticated", () => {
  it("shows personal corpus badge when authenticated", () => {
    render(<ChatView forcedState="success" />);
    expect(screen.getByTestId("chat-corpus-badge")).toHaveTextContent("Your documents + EUR-Lex");
  });

  it("enables chat input for authenticated users", () => {
    render(<ChatView forcedState="empty" />);
    expect(
      screen.getByLabelText("What would you like to know about your documents?")
    ).not.toBeDisabled();
  });

  it("does not show sign-in prompt when authenticated", () => {
    render(<ChatView forcedState="empty" />);
    expect(screen.queryByText("Sign in")).toBeNull();
  });

  it("shows document context and an enabled send action", () => {
    render(<ChatView forcedState="success" />);
    expect(screen.getByLabelText("Document context")).toHaveTextContent("residence-permit.pdf");
    expect(screen.getByRole("button", { name: "Send" })).toBeEnabled();
  });
});
