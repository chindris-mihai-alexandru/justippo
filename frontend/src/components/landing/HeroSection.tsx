import styles from "./HeroSection.module.css";
import type { HealthStatus } from "@/hooks/useHealth";

interface HeroSectionProps {
  readonly headline: string;
  readonly subheadline: string;
  readonly status: HealthStatus;
}

export function HeroSection({ headline, subheadline, status }: Readonly<HeroSectionProps>) {
  return (
    <section className={styles.hero}>
      <div className={styles.content}>
        {status === "connecting" && (
          <p className={styles.statusBadge} role="status">
            Connecting to backend…
          </p>
        )}
        {status === "demo-mode" && (
          <p className={styles.demoBadge} role="status">
            Demo mode — backend offline
          </p>
        )}
        <h1 className={styles.headline}>{headline}</h1>
        <p className={styles.subheadline}>{subheadline}</p>
        <div className={styles.cta}>
          <a href="/upload" className={styles.primaryCta}>
            Upload a Document
          </a>
          <a href="/search" className={styles.secondaryCta}>
            Search Corpus
          </a>
        </div>
      </div>
    </section>
  );
}
