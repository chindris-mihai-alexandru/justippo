import styles from "./TrustSection.module.css";

interface TrustItem {
  readonly label: string;
  readonly description: string;
  readonly icon: string;
}

const TRUST_ITEMS: readonly TrustItem[] = [
  {
    label: "GDPR Compliant",
    description: "All data processed ephemerally — no disk writes, no data retention.",
    icon: "\u{1F6E1}\u{FE0F}",
  },
  {
    label: "Open Source",
    description: "MIT licensed. Inspect, audit, and contribute on GitHub.",
    icon: "\u{1F4BB}",
  },
  {
    label: "EU-Hosted",
    description: "Infrastructure on Cloudflare's EU data centers. Data never leaves the EU.",
    icon: "\u{1F30D}",
  },
];

export function TrustSection() {
  return (
    <section className={styles.section} aria-label="Trust and compliance">
      <h2 className={styles.heading}>Built for Trust</h2>
      <div className={styles.grid}>
        {TRUST_ITEMS.map((item) => (
          <div key={item.label} className={styles.card}>
            <span className={styles.icon} aria-hidden="true">
              {item.icon}
            </span>
            <h3 className={styles.cardTitle}>{item.label}</h3>
            <p className={styles.cardDescription}>{item.description}</p>
          </div>
        ))}
      </div>
    </section>
  );
}
