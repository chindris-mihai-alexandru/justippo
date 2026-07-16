"use client";

import styles from "./NavigationBar.module.css";
import Link from "next/link";
import { useAuth } from "@/context/AuthContext";
import { Button } from "@/components/atoms";
import { Menu, User } from "lucide-react";
import { usePrimaryNavigation } from "@/hooks/usePrimaryNavigation";

interface NavigationBarProps {
  readonly onMenuToggle?: () => void;
}

export function NavigationBar({ onMenuToggle }: Readonly<NavigationBarProps>) {
  const { isAuthenticated, logout } = useAuth();
  const navigationItems = usePrimaryNavigation(isAuthenticated);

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
          {navigationItems.map((item) => (
            <Link key={item.href} href={item.href} className={styles.navLink}>
              {item.label}
            </Link>
          ))}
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
              <Link
                href="/settings"
                className={styles.accountLink}
                aria-label="Account settings"
              >
                <User size={18} aria-hidden="true" />
              </Link>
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
