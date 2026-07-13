"use client";

import styles from "./NavigationBar.module.css";
import { useAuth } from "@/context/AuthContext";
import { Button } from "@/components/atoms";
import { Menu, User } from "lucide-react";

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
            <Menu size={24} aria-hidden="true" />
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
          {isAuthenticated && (
            <>
              <label className={styles.languageLabel}>
                <span className={styles.srOnly}>Interface language</span>
                <select
                  aria-label="Interface language"
                  defaultValue="en"
                  className={styles.languageSelect}
                >
                  <option value="en">EN</option>
                  <option value="de">DE</option>
                  <option value="fr">FR</option>
                </select>
              </label>
              <span className={styles.avatar} role="img" aria-label="Signed-in user">
                <User size={18} aria-hidden="true" />
              </span>
            </>
          )}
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
