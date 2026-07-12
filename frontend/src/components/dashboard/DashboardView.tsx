"use client";

import styles from "./DashboardView.module.css";
import { useDemo } from "@/context/DemoContext";
import { Badge, Button, Skeleton, SkeletonCard } from "@/components/atoms";
import { MOCK_ACTIVITY } from "@/data/mockData";

interface DashboardViewProps {
  readonly className?: string;
}

function DashboardSkeleton() {
  return (
    <div className={styles.skeletonLayout} aria-hidden="true">
      <div className={styles.statusSection}>
        <Skeleton height="1.125rem" width="120px" />
        <div className={styles.statusGrid}>
          <SkeletonCard />
          <SkeletonCard />
        </div>
      </div>
      <div className={styles.activitySection}>
        <Skeleton height="1.125rem" width="140px" />
        <SkeletonCard />
        <SkeletonCard />
        <SkeletonCard />
      </div>
    </div>
  );
}

export function DashboardView({ className = "" }: Readonly<DashboardViewProps>) {
  const { status, isDemoMode, retry } = useDemo();

  return (
    <div className={`${styles.container} ${className}`}>
      <h1 className={styles.heading}>Dashboard</h1>

      {isDemoMode && (
        <div className={styles.demoBanner} role="alert">
          You&apos;re viewing sample data.
        </div>
      )}

      {status === "connecting" && (
        <div className={styles.loadingState} role="status">
          <DashboardSkeleton />
        </div>
      )}

      {status === "error" && (
        <div className={styles.errorState} role="alert">
          <p className={styles.errorText}>Unable to connect to the backend. Please try again.</p>
          <Button variant="primary" onClick={retry}>
            Retry Connection
          </Button>
        </div>
      )}

      {(status === "healthy" || status === "demo-mode") && (
        <>
          <section className={styles.statusSection}>
            <h2 className={styles.sectionTitle}>System Status</h2>
            <div className={styles.statusGrid}>
              <div className={styles.statusCard}>
                <Badge variant={status === "healthy" ? "success" : "warning"}>
                  {status === "healthy" ? "Online" : "Sample"}
                </Badge>
                <span className={styles.statusLabel}>API</span>
              </div>
              <div className={styles.statusCard}>
                <Badge variant="info">EN · DE · FR</Badge>
                <span className={styles.statusLabel}>Languages</span>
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
