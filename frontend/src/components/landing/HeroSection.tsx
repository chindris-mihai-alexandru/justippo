import styles from "./HeroSection.module.css";

interface HeroSectionProps {
  readonly headline: string;
  readonly subheadline: string;
}

export function HeroSection({ headline, subheadline }: Readonly<HeroSectionProps>) {
  return (
    <section className={styles.hero}>
      <div className={styles.content}>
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
