import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { MatrixLoginModal } from "./MatrixLoginModal";
import { AuthProvider } from "@/context/AuthContext";

describe("MatrixLoginModal", () => {
  it("does not render when closed", () => {
    const { container } = render(
      <AuthProvider>
        <MatrixLoginModal isOpen={false} onClose={() => {}} />
      </AuthProvider>
    );
    expect(container.querySelector("[role='dialog']")).toBeNull();
  });

  it("renders dialog when open", () => {
    render(
      <AuthProvider>
        <MatrixLoginModal isOpen={true} onClose={() => {}} />
      </AuthProvider>
    );
    expect(screen.getByRole("dialog")).toBeDefined();
  });

  it("shows sign in heading", () => {
    render(
      <AuthProvider>
        <MatrixLoginModal isOpen={true} onClose={() => {}} />
      </AuthProvider>
    );
    expect(screen.getByText("Sign in to EvidenceEU")).toBeDefined();
  });
});
