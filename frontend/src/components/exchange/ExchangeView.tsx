"use client";

import styles from "./ExchangeView.module.css";
import { Button, Spinner, Badge } from "@/components/atoms";

interface ExchangeViewProps {
  readonly className?: string;
}

const MOCK_PARTICIPANTS = [
  { id: "p1", name: "Mihai C.", role: "Owner" },
  { id: "p2", name: "Ahmed H.", role: "Member" },
] as const;

export function ExchangeView({ className = "" }: Readonly<ExchangeViewProps>) {
  // Mock — Exchange uses Matrix (Sprint 3). Show static mock room.
  const hasRoom = true;

  if (!hasRoom) {
    return (
      <div className={`${styles.container} ${className}`}>
        <div className={styles.centerState}>
          <h1 className={styles.heading}>Document Exchange</h1>
          <p className={styles.stateText}>
            No exchange room yet. Create one to securely share documents.
          </p>
          <Button variant="primary">Create Room</Button>
        </div>
      </div>
    );
  }

  return (
    <div className={`${styles.container} ${className}`}>
      <h1 className={styles.heading}>Exchange Room</h1>
      <Badge variant="success">Active</Badge>

      <section className={styles.participantsSection}>
        <h2 className={styles.sectionTitle}>Participants</h2>
        <ul className={styles.participantList}>
          {MOCK_PARTICIPANTS.map((p) => (
            <li key={p.id} className={styles.participant}>
              <span className={styles.participantName}>{p.name}</span>
              <Badge variant="default">{p.role}</Badge>
            </li>
          ))}
        </ul>
      </section>

      <p className={styles.mockNote}>
        Matrix-based exchange (Sprint 3) — mock room state for demo.
      </p>
    </div>
  );
}
