// SPDX-License-Identifier: MIT
/**
 * NavigationBar — Persistent App Header (Sprint 1)
 *
 * Renders the sticky top navigation with:
 *  - EvidenceEU logo + wordmark
 *  - Primary nav links: Search / Upload / Viewer / Compare / Exchange
 *  - Language switcher: EN / DE / FR (wired to Tolgee)
 *  - API liveness status dot
 *
 * Uses next/navigation `usePathname` for active-link highlighting.
 * All user-facing strings go through useT() — DRY: no direct @tolgee/react imports.
 */

"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import { useAuth } from "@/hooks/useAuth";
import { useT } from "@/hooks/useT";
import { MatrixLoginModal } from "./MatrixLoginModal";
import styles from "./NavigationBar.module.css";

const NAV_LINKS = [
  { href: "/search", icon: "🔍", id: "nav-search", key: "nav.search" },
  { href: "/upload", icon: "📄", id: "nav-upload", key: "nav.upload" },
  { href: "/viewer", icon: "👁", id: "nav-viewer", key: "nav.viewer" },
  { href: "/compare", icon: "⇄", id: "nav-compare", key: "nav.compare" },
  { href: "/exchange", icon: "🔄", id: "nav-exchange", key: "nav.exchange" },
] as const;

const LANGUAGES = ["en", "de", "fr"] as const;

const LANG_LABELS: Record<string, string> = {
  en: "nav.lang.to_en",
  de: "nav.lang.to_de",
  fr: "nav.lang.to_fr",
};

export function NavigationBar() {
  const pathname = usePathname();
  const { t, changeLanguage, language } = useT();
  const [isMobileOpen, setIsMobileOpen] = useState(false);
  const [showLoginModal, setShowLoginModal] = useState(false);
  const { isAuthenticated, session, logout } = useAuth();

  return (
    <nav className={styles["nav-shell"]} aria-label={t("nav.toggle_menu")}>
      <div className={styles["nav-inner"]}>
        {/* ── Logo ──────────────────────────────────────────────── */}
        <Link href="/" className={styles["nav-logo"]} aria-label={t("nav.logo_aria")} id="nav-logo">
          <span className={styles["nav-logo-mark"]} aria-hidden="true">
            EU
          </span>
          <span className={styles["nav-logo-text"]}>
            Evidence<span>EU</span>
          </span>
        </Link>

        {/* ── Primary Links ─────────────────────────────────────── */}
        <ul className={styles["nav-links"]} role="list">
          {NAV_LINKS.map(({ href, icon, id, key }) => {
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
                  {t(key)}
                </Link>
              </li>
            );
          })}
        </ul>

        {/* ── Right Section ────────────────────────────────────── */}
        <div className={styles["nav-right"]}>
          {/* API liveness dot */}
          <div className={styles["nav-status"]} aria-label={`${t("nav.api_status")}: online`}>
            <span className={styles["nav-status-dot"]} aria-hidden="true" />
            <span>{t("nav.api_status")}</span>
          </div>

          {/* Language switcher */}
          <div
            className={styles["nav-lang-group"]}
            role="group"
            aria-label={t("nav.lang_switch")}
            id="nav-lang-switcher"
          >
            {LANGUAGES.map((lang) => (
              <button
                key={lang}
                id={`nav-lang-${lang}`}
                type="button"
                aria-pressed={language === lang}
                aria-label={t(LANG_LABELS[lang] ?? "nav.lang.to_en")}
                className={`${styles["nav-lang-btn"]} ${
                  language === lang ? styles["nav-lang-btn--active"] : ""
                }`}
                onClick={() => changeLanguage(lang)}
              >
                {lang.toUpperCase()}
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
              👤 {session!.displayName} · {t("nav.sign_out")}
            </button>
          ) : (
            <button
              id="nav-btn-login"
              type="button"
              onClick={() => setShowLoginModal(true)}
              className={styles["nav-auth-btn"]}
            >
              {t("nav.sign_in")}
            </button>
          )}

          {showLoginModal && (
            <MatrixLoginModal redirectTo={pathname} onClose={() => setShowLoginModal(false)} />
          )}

          {/* Mobile hamburger */}
          <button
            className={styles["nav-mobile-toggle"]}
            aria-label={t("nav.toggle_menu")}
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
            {NAV_LINKS.map(({ href, icon, id, key }) => {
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
                    {t(key)}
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
