// SPDX-License-Identifier: MIT
/**
 * NavigationBar — Persistent App Header (Sprint 1)
 *
 * Renders the sticky top navigation with:
 *  - EvidenceEU logo + wordmark
 *  - Primary nav links: Search / Upload / Exchange
 *  - Language switcher: EN / DE / FR (visual only in Sprint 1)
 *  - API liveness status dot
 *
 * Uses next/navigation `usePathname` for active-link highlighting.
 * Sprint 2: wire language switcher to i18n context.
 */

"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import { useAuth } from "@/hooks/useAuth";
import { MatrixLoginModal } from "./MatrixLoginModal";
import styles from "./NavigationBar.module.css";

const NAV_LINKS = [
  { href: "/search", label: "Search", icon: "🔍", id: "nav-search" },
  { href: "/upload", label: "Upload", icon: "📄", id: "nav-upload" },
  { href: "/viewer", label: "Viewer", icon: "👁", id: "nav-viewer" },
  { href: "/compare", label: "Compare", icon: "⇄", id: "nav-compare" },
  { href: "/exchange", label: "Exchange", icon: "🔄", id: "nav-exchange" },
] as const;

const LANGUAGES = ["EN", "DE", "FR"] as const;

export function NavigationBar() {
  const pathname = usePathname();
  const [activeLang, setActiveLang] = useState<(typeof LANGUAGES)[number]>("EN");
  const [isMobileOpen, setIsMobileOpen] = useState(false);
  const [showLoginModal, setShowLoginModal] = useState(false);
  const { isAuthenticated, session, logout } = useAuth();

  return (
    <nav className={styles["nav-shell"]} aria-label="Primary navigation">
      <div className={styles["nav-inner"]}>
        {/* ── Logo ──────────────────────────────────────────────── */}
        <Link href="/" className={styles["nav-logo"]} aria-label="EvidenceEU home" id="nav-logo">
          <span className={styles["nav-logo-mark"]} aria-hidden="true">
            EU
          </span>
          <span className={styles["nav-logo-text"]}>
            Evidence<span>EU</span>
          </span>
        </Link>

        {/* ── Primary Links ─────────────────────────────────────── */}
        <ul className={styles["nav-links"]} role="list">
          {NAV_LINKS.map(({ href, label, icon, id }) => {
            const isActive = pathname === href || pathname.startsWith(`${href}/`);
            return (
              <li key={href}>
                <Link
                  href={href}
                  id={id}
                  aria-current={isActive ? "page" : undefined}
                  className={`${styles["nav-link"]} ${isActive ? styles["nav-link--active"] : ""}`}
                >
                  <span className={styles["nav-link-icon"]} aria-hidden="true">
                    {icon}
                  </span>
                  {label}
                </Link>
              </li>
            );
          })}
        </ul>

        {/* ── Right Section ────────────────────────────────────── */}
        <div className={styles["nav-right"]}>
          {/* API liveness dot */}
          <div className={styles["nav-status"]} aria-label="API status: online">
            <span className={styles["nav-status-dot"]} aria-hidden="true" />
            <span>API</span>
          </div>

          {/* Language switcher */}
          <div
            className={styles["nav-lang-group"]}
            role="group"
            aria-label="Select interface language"
            id="nav-lang-switcher"
          >
            {LANGUAGES.map((lang) => (
              <button
                key={lang}
                id={`nav-lang-${lang.toLowerCase()}`}
                type="button"
                aria-pressed={activeLang === lang}
                aria-label={`Switch to ${lang}`}
                className={`${styles["nav-lang-btn"]} ${
                  activeLang === lang ? styles["nav-lang-btn--active"] : ""
                }`}
                onClick={() => setActiveLang(lang)}
              >
                {lang}
              </button>
            ))}
          </div>

          {/* Auth Button */}
          {isAuthenticated ? (
            <button
              id="nav-btn-logout"
              type="button"
              onClick={logout}
              className={styles["nav-auth-btn"]}
            >
              👤 {session!.displayName} · Sign out
            </button>
          ) : (
            <button
              id="nav-btn-login"
              type="button"
              onClick={() => setShowLoginModal(true)}
              className={styles["nav-auth-btn"]}
            >
              Sign in
            </button>
          )}

          {showLoginModal && (
            <MatrixLoginModal
              redirectTo={pathname}
              onClose={() => setShowLoginModal(false)}
            />
          )}

          {/* Mobile hamburger */}
          <button
            className={styles["nav-mobile-toggle"]}
            aria-label="Toggle navigation menu"
            aria-expanded={isMobileOpen}
            type="button"
            onClick={() => setIsMobileOpen(!isMobileOpen)}
          >
            {isMobileOpen ? "✕" : "☰"}
          </button>
        </div>
      </div>

      {/* ── Mobile Menu Dropdown ────────────────────────────── */}
      {isMobileOpen && (
        <div className={styles["nav-mobile-menu"]}>
          <ul className={styles["nav-mobile-links"]} role="list">
            {NAV_LINKS.map(({ href, label, icon, id }) => {
              const isActive = pathname === href || pathname.startsWith(`${href}/`);
              return (
                <li key={href}>
                  <Link
                    href={href}
                    id={`${id}-mobile`}
                    aria-current={isActive ? "page" : undefined}
                    className={`${styles["nav-link"]} ${isActive ? styles["nav-link--active"] : ""}`}
                    onClick={() => setIsMobileOpen(false)}
                  >
                    <span className={styles["nav-link-icon"]} aria-hidden="true">
                      {icon}
                    </span>
                    {label}
                  </Link>
                </li>
              );
            })}
          </ul>
        </div>
      )}
    </nav>
  );
}
