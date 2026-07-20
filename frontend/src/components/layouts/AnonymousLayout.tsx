"use client";

import styles from "./AnonymousLayout.module.css";
import Link from "next/link";
import { useT } from "@/hooks/useT";

interface AnonymousLayoutProps {
  readonly children: React.ReactNode;
}

export function AnonymousLayout({ children }: Readonly<AnonymousLayoutProps>) {
  const { t } = useT();

  return (
    <div className={styles.shell}>
      <header className={styles.nav}>
        <div className={styles.navInner}>
          <Link href="/" className={styles.brand} aria-label={t("nav.logo_aria")}>
            EvidenceEU
          </Link>
          <nav className={styles.navLinks} aria-label={t("nav.public")}>
            <Link href="/search" className={styles.navLink}>
              {t("nav.search")}
            </Link>
            <Link href="/chat" className={styles.navLink}>
              {t("nav.chat")}
            </Link>
            <Link href="/public" className={styles.navLink}>
              {t("nav.corpus")}
            </Link>
          </nav>
          <Link href="/login" className={styles.signInLink}>
            {t("nav.sign_in")}
          </Link>
        </div>
      </header>
      <main id="main-content" className={styles.main}>
        {children}
      </main>
      <footer className={styles.footer}>
        <div className={styles.footerInner}>
          <span className={styles.footerBrand}>EvidenceEU</span>
          <nav className={styles.footerLinks} aria-label={t("nav.legal")}>
            <Link href="/settings/gdpr" className={styles.footerLink}>
              {t("footer.privacy")}
            </Link>
            <span className={styles.footerLink} aria-hidden="true">
              ·
            </span>
            <Link href="/settings/gdpr" className={styles.footerLink}>
              {t("footer.terms")}
            </Link>
            <span className={styles.footerLink} aria-hidden="true">
              ·
            </span>
            <Link href="/settings/gdpr" className={styles.footerLink}>
              GDPR
            </Link>
          </nav>
          <p className={styles.footerCopy}>&copy; 2026 EvidenceEU</p>
        </div>
      </footer>
    </div>
  );
}
