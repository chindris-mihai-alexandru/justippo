import { Shield, Code2, Globe, type LucideIcon } from "lucide-react";
import styles from "./TrustSection.module.css";

interface TrustItem {
  readonly label: string;
  readonly description: string;
  readonly Icon: LucideIcon;
}

const TRUST_ITEMS: readonly TrustItem[] = [
  {
    label: "GDPR Compliant",
    description: "All data processed ephemerally — no disk writes, no data retention.",
    Icon: Shield,
  },
  {
    label: "Open Source",
    description: "MIT licensed and fully auditable — transparent by design.",
    Icon: Code2,
  },
  {
    label: "EU-Hosted",
    description: "Infrastructure on Cloudflare's EU data centers. Data never leaves the EU.",
    Icon: Globe,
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
              <item.Icon size="1em" strokeWidth={1.75} />
            </span>
            <h3 className={styles.cardTitle}>{item.label}</h3>
            <p className={styles.cardDescription}>{item.description}</p>
          </div>
        ))}
      </div>
    </section>
  );
}
