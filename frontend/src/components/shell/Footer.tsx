import styles from "./Footer.module.css";

export function Footer() {
  return (
    <footer className={styles.footer}>
      <div className={styles.inner}>
        <p className={styles.copy}>
          &copy; 2026 EvidenceEU &mdash; Multilingual Document Intelligence
        </p>
        <nav className={styles.links} aria-label="Footer navigation">
          <a href="/settings" className={styles.link}>
            Settings
          </a>
          <a
            href="https://github.com/mchindris/evidence-eu"
            className={styles.link}
            target="_blank"
            rel="noopener noreferrer"
          >
            GitHub
          </a>
        </nav>
      </div>
    </footer>
  );
}
