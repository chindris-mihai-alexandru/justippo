"use client";

import styles from "./NavigationBar.module.css";
import Link from "next/link";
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
          <Link href="/" className={styles.brand} aria-label="EvidenceEU home">
            EvidenceEU
          </Link>
        </div>
        <nav className={styles.links} aria-label="Main navigation">
          <Link href="/search" className={styles.navLink}>
            Search
          </Link>
          <Link href="/chat" className={styles.navLink}>
            Chat
          </Link>
          <Link href="/upload" className={styles.navLink}>
            Upload
          </Link>
          <Link href="/translation" className={styles.navLink}>
            Translate
          </Link>
          {isAuthenticated && (
            <>
              <Link href="/dashboard" className={styles.navLink}>
                Dashboard
              </Link>
              <Link href="/exchange" className={styles.navLink}>
                Exchange
              </Link>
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
            <Link href="/login" className={styles.signInButton} data-testid="nav-btn-login">
              Sign in
            </Link>
          )}
        </div>
      </div>
    </header>
  );
}
