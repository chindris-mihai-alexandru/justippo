import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { ChatView } from "./ChatView";

describe("ChatView", () => {
  it("renders heading", () => {
    render(<ChatView />);
    expect(screen.getByText("Ask a legal question")).toBeDefined();
  });

  it("renders conversation messages", () => {
    render(<ChatView />);
    expect(screen.getByLabelText("Conversation")).toBeDefined();
  });

  it("shows sign-in prompt for logged-out users", () => {
    render(<ChatView />);
    expect(screen.getByText("Sign in")).toBeDefined();
  });
});
