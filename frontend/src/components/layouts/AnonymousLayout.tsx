import styles from "./AnonymousLayout.module.css";

interface AnonymousLayoutProps {
  readonly children: React.ReactNode;
}

export function AnonymousLayout({ children }: Readonly<AnonymousLayoutProps>) {
  return (
    <div className={styles.shell}>
      <header className={styles.nav}>
        <div className={styles.navInner}>
          <a href="/" className={styles.brand} aria-label="EvidenceEU home">
            EvidenceEU
          </a>
          <nav className={styles.navLinks} aria-label="Public navigation">
            <a href="/search" className={styles.navLink}>
              Search
            </a>
            <a href="/chat" className={styles.navLink}>
              Chat
            </a>
            <a href="/public" className={styles.navLink}>
              Corpus
            </a>
          </nav>
          <a href="/login" className={styles.signInLink}>
            Sign in
          </a>
        </div>
      </header>
      <main id="main-content" className={styles.main}>
        {children}
      </main>
      <footer className={styles.footer}>
        <div className={styles.footerInner}>
          <span className={styles.footerBrand}>EvidenceEU</span>
          <nav className={styles.footerLinks} aria-label="Legal links">
            <a href="/settings/gdpr" className={styles.footerLink}>
              Privacy
            </a>
            <span className={styles.footerLink} aria-hidden="true">
              ·
            </span>
            <a href="/settings/gdpr" className={styles.footerLink}>
              Terms
            </a>
            <span className={styles.footerLink} aria-hidden="true">
              ·
            </span>
            <a href="/settings/gdpr" className={styles.footerLink}>
              GDPR
            </a>
          </nav>
          <p className={styles.footerCopy}>&copy; 2026 EvidenceEU</p>
        </div>
      </footer>
    </div>
  );
}
