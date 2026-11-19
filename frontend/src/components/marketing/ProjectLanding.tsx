import { FileSearch, ShieldCheck, ServerCog, type LucideIcon } from "lucide-react";
import Image from "next/image";
import styles from "./ProjectLanding.module.css";

interface Pillar {
  readonly id: string;
  readonly title: string;
  readonly description: string;
  readonly icon: "FileSearch" | "ShieldCheck" | "ServerCog";
}

const PILLARS: readonly Pillar[] = [
  {
    id: "citations",
    title: "Answers that cite their sources",
    description:
      "Retrieval-augmented search over your documents. Every answer links back to the source passage, so nothing is taken on trust.",
    icon: "FileSearch",
  },
  {
    id: "gdpr",
    title: "GDPR by default",
    description:
      "Consent-gated, in-memory processing. Requests without explicit consent are refused, and documents are never persisted without it.",
    icon: "ShieldCheck",
  },
  {
    id: "engineering",
    title: "Built like production",
    description:
      "Unit, integration, end-to-end and security tests in CI, with Sentry and New Relic monitoring the live deployment.",
    icon: "ServerCog",
  },
];

const ICONS: Record<Pillar["icon"], LucideIcon> = { FileSearch, ShieldCheck, ServerCog };

const PIPELINE_STEPS = [
  "Browser",
  "Cloudflare Pages",
  "Proxy Worker",
  "API Worker",
  "FastAPI",
] as const;

export function ProjectLanding() {
  return (
    <div className={styles.page}>
      <header className={styles.header}>
        <span className={styles.wordmark}>Justippo</span>
        <span className={styles.wordmarkAlias}>EvidenceEU</span>
      </header>

      <main className={styles.main}>
        <section className={styles.hero} aria-labelledby="hero-headline">
          <div className={styles.badge}>
            <Image
              src="/justippo-wip-sticker-transparent.png"
              alt=""
              width={28}
              height={28}
              className={styles.badgeSticker}
            />
            <span>v2 under active reconstruction</span>
          </div>
          <h1 id="hero-headline" className={styles.headline}>
            Multilingual document intelligence for cross-border Europe
          </h1>
          <p className={styles.subheadline}>
            Search legal, administrative and HR documents across languages. Built as an M.S.
            capstone at Quantic School of Business and Technology, scored 5/5.
          </p>
          <div className={styles.ctaRow}>
            <a
              className={styles.primaryCta}
              href="https://github.com/Justippo/justippo"
              rel="noopener noreferrer"
              target="_blank"
            >
              View the source
            </a>
            <a
              className={styles.secondaryCta}
              href="https://mihai.codes/"
              rel="noopener noreferrer"
              target="_blank"
            >
              Meet the builder
            </a>
          </div>
        </section>

        <section className={styles.pillars} aria-label="What the platform does">
          {PILLARS.map((pillar) => {
            const Icon = ICONS[pillar.icon];
            return (
              <article key={pillar.id} className={styles.pillar}>
                <span className={styles.pillarIcon} aria-hidden="true">
                  <Icon size={22} strokeWidth={1.75} />
                </span>
                <h2 className={styles.pillarTitle}>{pillar.title}</h2>
                <p className={styles.pillarBody}>{pillar.description}</p>
              </article>
            );
          })}
        </section>

        <section className={styles.pipeline} aria-label="How it is deployed">
          <h2 className={styles.pipelineHeading}>How it runs</h2>
          <ol className={styles.pipelineSteps}>
            {PIPELINE_STEPS.map((step, index) => (
              <li key={step} className={styles.pipelineStep}>
                {index > 0 ? (
                  <span className={styles.pipelineArrow} aria-hidden="true">
                    →
                  </span>
                ) : null}
                <span className={styles.pipelineName}>{step}</span>
              </li>
            ))}
          </ol>
          <p className={styles.pipelineNote}>
            Cloudflare Workers with D1 and R2, a consent middleware on every request, and full
            request-path monitoring.
          </p>
        </section>
      </main>

      <footer className={styles.footer}>
        <div className={styles.footerInner}>
          <div className={styles.footerRule}>
            <p>
              Built by{" "}
              <a href="https://mihai.codes/" rel="noopener noreferrer" target="_blank">
                Mihai Chindriș
              </a>
              . The interactive product is being rebuilt; this page describes the project as shipped
              and defended.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}
