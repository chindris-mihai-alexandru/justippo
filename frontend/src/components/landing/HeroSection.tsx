import Image from "next/image";
import styles from "./HeroSection.module.css";

interface HeroSectionProps {
  readonly headline: string;
  readonly subheadline: string;
  readonly primaryCta: string;
  readonly primaryHref: string;
  readonly secondaryCta: string;
  readonly secondaryHref: string;
}

export function HeroSection({
  headline,
  subheadline,
  primaryCta,
  primaryHref,
  secondaryCta,
  secondaryHref,
}: Readonly<HeroSectionProps>) {
  return (
    <section className={styles.hero} aria-label="Hero">
      <div className={styles.imageWrap}>
        <Image
          src="/assets/hero.jpg"
          alt=""
          fill
          priority
          sizes="100vw"
          className={styles.heroImage}
        />
        <div className={styles.imageOverlay} aria-hidden="true" />
      </div>
      <div className={styles.content}>
        <h1 className={styles.headline}>{headline}</h1>
        <p className={styles.subheadline}>{subheadline}</p>
        <div className={styles.cta}>
          <a href={primaryHref} className={styles.primaryCta}>
            {primaryCta}
          </a>
          <a href={secondaryHref} className={styles.secondaryCta}>
            {secondaryCta}
          </a>
        </div>
      </div>
    </section>
  );
}
