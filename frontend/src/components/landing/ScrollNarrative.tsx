import { Children, type ReactNode } from "react";
import styles from "./ScrollNarrative.module.css";

interface NarrativeStep {
  readonly id: string;
  readonly label: string;
}

interface ScrollNarrativeProps {
  readonly children: ReactNode;
  readonly steps: readonly NarrativeStep[];
}

export function ScrollNarrative({ children, steps }: Readonly<ScrollNarrativeProps>) {
  const panels = Children.toArray(children);

  if (panels.length !== steps.length) {
    throw new Error("ScrollNarrative requires one child panel for every journey step");
  }

  return (
    <div className={styles.narrative}>
      <nav className={styles.rail} aria-label="EvidenceEU journey">
        <ol className={styles.stepList}>
          {steps.map((step, index) => (
            <li className={styles.railStep} key={step.id}>
              <a className={styles.stepLink} href={`#${step.id}`}>
                <span className={styles.stepNumber} aria-hidden="true">
                  {String(index + 1).padStart(2, "0")}
                </span>
                <span>{step.label}</span>
              </a>
            </li>
          ))}
        </ol>
      </nav>

      <div className={styles.panels}>
        {steps.map((step, index) => (
          <div className={styles.panel} id={step.id} key={step.id}>
            <p className={styles.panelLabel} aria-hidden="true">
              {String(index + 1).padStart(2, "0")} · {step.label}
            </p>
            {panels[index]}
          </div>
        ))}
      </div>
    </div>
  );
}
