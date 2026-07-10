"use client";

import styles from "./MatrixLoginModal.module.css";
import { Button, Input, Spinner } from "@/components/atoms";
import { useAuth } from "@/context/AuthContext";
import { useMatrixLoginState } from "@/hooks/useMatrixLoginState";

interface MatrixLoginModalProps {
  readonly isOpen: boolean;
  readonly onClose: () => void;
}

export function MatrixLoginModal({ isOpen, onClose }: Readonly<MatrixLoginModalProps>) {
  const { login } = useAuth();
  const { status, error, submit } = useMatrixLoginState({
    onSuccess: () => {
      login();
      onClose();
    },
  });

  if (!isOpen) return null;

  return (
    <div
      className={styles.overlay}
      onClick={onClose}
      aria-modal="true"
      role="dialog"
      aria-label="Sign in to EvidenceEU"
      data-testid="matrix-login-overlay"
    >
      <div className={styles.modal} onClick={(e) => e.stopPropagation()}>
        <h2 className={styles.heading}>Sign in to EvidenceEU</h2>

        {status === "loading" && (
          <div className={styles.loadingState} role="status" data-testid="matrix-login-loading">
            <Spinner size="md" aria-label="Authenticating" />
            <p className={styles.loadingText}>Authenticating…</p>
          </div>
        )}

        {status === "error" && (
          <div className={styles.errorBanner} role="alert" data-testid="matrix-login-error">
            <p className={styles.errorText}>{error}</p>
          </div>
        )}

        {(status === "idle" || status === "error") && (
          <form
            className={styles.form}
            onSubmit={(e) => {
              e.preventDefault();
              submit();
            }}
            data-testid="matrix-login-form"
          >
            <Input
              id="matrix-email"
              type="email"
              placeholder="Email"
              aria-label="Email"
              data-testid="matrix-login-email"
            />
            <Input
              id="matrix-password"
              type="password"
              placeholder="Password"
              aria-label="Password"
              data-testid="matrix-login-password"
            />
            <Button type="submit" variant="primary" data-testid="matrix-login-submit">
              Sign in
            </Button>
          </form>
        )}

        <p className={styles.footer}>Matrix authentication (Sprint 3) — mock login for demo.</p>
      </div>
    </div>
  );
}
