"use client";
// SPDX-License-Identifier: MIT

import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/hooks/useAuth";
import styles from "./MatrixLoginModal.module.css";

interface MatrixLoginModalProps {
  redirectTo: string;
  onClose?: () => void;
}

export function MatrixLoginModal({ redirectTo, onClose }: MatrixLoginModalProps) {
  const dialogRef = useRef<HTMLDialogElement>(null);
  const router = useRouter();
  const { login } = useAuth();

  const [homeserver, setHomeserver] = useState("matrix.org");
  const [username, setUsername] = useState("");
  const [gdprConsent, setGdprConsent] = useState(false);

  // Open the dialog natively when mounted
  useEffect(() => {
    if (dialogRef.current && !dialogRef.current.open) {
      dialogRef.current.showModal();
    }

    // Prevent scrolling on the body when modal is open
    document.body.style.overflow = "hidden";
    return () => {
      document.body.style.overflow = "unset";
    };
  }, []);

  const handleClose = () => {
    if (dialogRef.current) {
      dialogRef.current.close();
    }
    if (onClose) {
      onClose();
    } else {
      router.push("/");
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!gdprConsent) return;

    // Sprint 2: Stub login using sessionStorage
    login({
      userId: `@${username}:${homeserver}`,
      displayName: username,
      homeserver,
      accessToken: "sprint-2-demo-token",
      loggedInAt: Date.now(),
    });

    if (dialogRef.current) {
      dialogRef.current.close();
    }
    router.push(redirectTo);
  };

  return (
    <dialog
      ref={dialogRef}
      className={styles["modal-dialog"]}
      onCancel={(e) => {
        e.preventDefault();
        handleClose();
      }}
      aria-labelledby="matrix-modal-title"
      aria-modal="true"
    >
      <div className={styles["modal-content"]}>
        <div className={styles["modal-header"]}>
          <h2 id="matrix-modal-title" className={styles["modal-title"]}>
            <span aria-hidden="true">🔐</span> Sign in with Matrix
          </h2>
        </div>

        <form onSubmit={handleSubmit} method="dialog">
          <div className={styles["modal-body"]}>
            <div className={styles["form-group"]}>
              <label htmlFor="matrix-homeserver" className={styles["form-label"]}>
                Institution Homeserver
              </label>
              <input
                id="matrix-homeserver"
                type="text"
                className={styles["form-input"]}
                value={homeserver}
                onChange={(e) => setHomeserver(e.target.value)}
                placeholder="e.g., matrix.example.com"
                required
              />
            </div>

            <div className={styles["form-group"]}>
              <label htmlFor="matrix-username" className={styles["form-label"]}>
                Username
              </label>
              <input
                id="matrix-username"
                type="text"
                className={styles["form-input"]}
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="e.g., ahmed"
                required
              />
            </div>

            <div className={styles["gdpr-group"]}>
              <input
                id="matrix-gdpr-consent"
                type="checkbox"
                className={styles["gdpr-checkbox"]}
                checked={gdprConsent}
                onChange={(e) => setGdprConsent(e.target.checked)}
                required
              />
              <label htmlFor="matrix-gdpr-consent" className={styles["gdpr-label"]}>
                I consent to the processing of my data in accordance with the{" "}
                <a href="#" className={styles["gdpr-link"]}>
                  Privacy Policy
                </a>{" "}
                and GDPR Article 5.
              </label>
            </div>
          </div>

          <div className={styles["modal-actions"]}>
            <button
              id="btn-matrix-cancel"
              type="button"
              className={`${styles["btn"]} ${styles["btn-secondary"]}`}
              onClick={handleClose}
            >
              Cancel
            </button>
            <button
              id="btn-matrix-connect"
              type="submit"
              className={`${styles["btn"]} ${styles["btn-primary"]}`}
              disabled={!gdprConsent || !username.trim() || !homeserver.trim()}
            >
              Connect
            </button>
          </div>
        </form>

        <div className={styles["modal-footer"]}>
          <div className={styles["footer-item"]}>
            <span aria-hidden="true">🔒</span> E2E Encrypted via Matrix SDK
          </div>
          <div className={styles["footer-item"]}>
            <span aria-hidden="true">✅</span> GDPR compliant
          </div>
        </div>
      </div>
    </dialog>
  );
}
