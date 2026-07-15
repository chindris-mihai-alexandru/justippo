import styles from "./AnonymousLayout.module.css";
import Link from "next/link";

interface AnonymousLayoutProps {
  readonly children: React.ReactNode;
}

export function AnonymousLayout({ children }: Readonly<AnonymousLayoutProps>) {
  return (
    <div className={styles.shell}>
      <header className={styles.nav}>
        <div className={styles.navInner}>
          <Link href="/" className={styles.brand} aria-label="EvidenceEU home">
            EvidenceEU
          </Link>
          <nav className={styles.navLinks} aria-label="Public navigation">
            <Link href="/search" className={styles.navLink}>
              Search
            </Link>
            <Link href="/chat" className={styles.navLink}>
              Chat
            </Link>
            <Link href="/public" className={styles.navLink}>
              Corpus
            </Link>
          </nav>
          <Link href="/login" className={styles.signInLink}>
            Sign in
          </Link>
        </div>
      </header>
      <main id="main-content" className={styles.main}>
        {children}
      </main>
      <footer className={styles.footer}>
        <div className={styles.footerInner}>
          <span className={styles.footerBrand}>EvidenceEU</span>
          <nav className={styles.footerLinks} aria-label="Legal links">
            <Link href="/settings/gdpr" className={styles.footerLink}>
              Privacy
            </Link>
            <span className={styles.footerLink} aria-hidden="true">
              ·
            </span>
            <Link href="/settings/gdpr" className={styles.footerLink}>
              Terms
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
