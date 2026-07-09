"use client";

import styles from "./DashboardView.module.css";
import { useHealth } from "@/hooks/useHealth";
import { Spinner, Badge } from "@/components/atoms";
import { MOCK_ACTIVITY } from "@/data/mockData";

interface DashboardViewProps {
  readonly className?: string;
}

export function DashboardView({ className = "" }: Readonly<DashboardViewProps>) {
  const { status, isDemoMode } = useHealth();

  return (
    <div className={`${styles.container} ${className}`}>
      <h1 className={styles.heading}>Dashboard</h1>

      {isDemoMode && (
        <div className={styles.demoBanner} role="alert">
          Demo mode — backend offline
        </div>
      )}

      {status === "connecting" && (
        <div className={styles.loadingState} role="status">
          <Spinner size="lg" aria-label="Loading dashboard" />
        </div>
      )}

      {(status === "healthy" || status === "demo-mode") && (
        <>
          <section className={styles.statusSection}>
            <h2 className={styles.sectionTitle}>System Status</h2>
            <div className={styles.statusGrid}>
              <div className={styles.statusCard}>
                <Badge variant={status === "healthy" ? "success" : "warning"}>
                  {status === "healthy" ? "Online" : "Demo"}
                </Badge>
                <span className={styles.statusLabel}>API</span>
              </div>
            </div>
          </section>

          <section className={styles.activitySection}>
            <h2 className={styles.sectionTitle}>Recent Activity</h2>
            {MOCK_ACTIVITY.length === 0 ? (
              <p className={styles.emptyText}>No recent activity.</p>
            ) : (
              <ul className={styles.activityList}>
                {MOCK_ACTIVITY.map((item) => (
                  <li key={item.id} className={styles.activityItem}>
                    <span className={styles.action}>{item.action}</span>
                    <span className={styles.document}>{item.document}</span>
                    <span className={styles.time}>{item.time}</span>
                  </li>
                ))}
              </ul>
            )}
          </section>
        </>
      )}
    </div>
  );
}
