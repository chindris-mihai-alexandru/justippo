"use client";

import styles from "./NavigationBar.module.css";
import { useAuth } from "@/context/AuthContext";
import { Button } from "@/components/atoms";

interface NavigationBarProps {
  readonly onMenuToggle?: () => void;
}

export function NavigationBar({ onMenuToggle }: Readonly<NavigationBarProps>) {
  const { isAuthenticated, logout } = useAuth();

  return (
    <header className={styles.nav}>
      <a href="#main-content" className={styles.skipLink}>
        Skip to content
      </a>
      <div className={styles.inner}>
        <div className={styles.left}>
          <button
            type="button"
            className={styles.menuButton}
            onClick={onMenuToggle}
            aria-label="Toggle navigation menu"
          >
            <svg width={24} height={24} aria-hidden="true" viewBox="0 0 24 24">
              <path
                d="M3 6h18M3 12h18M3 18h18"
                stroke="currentColor"
                strokeWidth={2}
                strokeLinecap="round"
              />
            </svg>
          </button>
          <a href="/" className={styles.brand} aria-label="EvidenceEU home">
            EvidenceEU
          </a>
        </div>
        <nav className={styles.links} aria-label="Main navigation">
          <a href="/search" className={styles.navLink}>
            Search
          </a>
          <a href="/chat" className={styles.navLink}>
            Chat
          </a>
          <a href="/upload" className={styles.navLink}>
            Upload
          </a>
          <a href="/translation" className={styles.navLink}>
            Translate
          </a>
          {isAuthenticated && (
            <>
              <a href="/dashboard" className={styles.navLink}>
                Dashboard
              </a>
              <a href="/exchange" className={styles.navLink}>
                Exchange
              </a>
            </>
          )}
        </nav>
        <div className={styles.right}>
          {isAuthenticated ? (
            <Button variant="ghost" size="sm" onClick={logout} data-testid="nav-btn-logout">
              Sign out
            </Button>
          ) : (
            <a href="/login" className={styles.signInButton} data-testid="nav-btn-login">
              Sign in
            </a>
          )}
        </div>
      </div>
    </header>
  );
}
