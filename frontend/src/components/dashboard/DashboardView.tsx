"use client";

import styles from "./DashboardView.module.css";
import { useDashboard, type DashboardViewState } from "@/hooks/useDashboard";
import { Badge, Button, Skeleton, SkeletonCard } from "@/components/atoms";

interface DashboardViewProps {
  readonly className?: string;
  readonly forcedState?: DashboardViewState;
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

export function DashboardView({ className = "", forcedState }: Readonly<DashboardViewProps>) {
  const dashboard = useDashboard({ forcedState });

  return (
    <div className={`${styles.container} ${className}`}>
      <h1 className={styles.heading}>Dashboard</h1>

      {dashboard.showSampleBanner && (
        <div className={styles.sampleBanner} role="status">
          You&apos;re viewing sample data
        </div>
      )}

      {dashboard.viewState === "loading" && (
        <div className={styles.loadingState} aria-busy="true" aria-label="Loading dashboard">
          <DashboardSkeleton />
        </div>
      )}

      {dashboard.viewState === "error" && (
        <div className={styles.errorState} role="alert">
          <p className={styles.errorText}>{dashboard.errorMessage}</p>
          <Button variant="primary" onClick={dashboard.retry}>
            Retry
          </Button>
        </div>
      )}

      {dashboard.viewState === "empty" && (
        <div className={styles.emptyState}>
          <p className={styles.emptyText}>No recent activity yet.</p>
          <a href="/upload" className={styles.emptyAction}>
            Upload your first document
          </a>
        </div>
      )}

      {dashboard.viewState === "success" && (
        <>
          <section className={styles.statusSection}>
            <h2 className={styles.sectionTitle}>System Status</h2>
            <div className={styles.statusGrid}>
              {dashboard.statusCards.map((card) => (
                <div key={card.label} className={styles.statusCard}>
                  <Badge variant={card.badgeVariant}>{card.badgeText}</Badge>
                  <span className={styles.statusLabel}>{card.label}</span>
                </div>
              ))}
            </div>
          </section>

          <section className={styles.activitySection}>
            <h2 className={styles.sectionTitle}>Recent Activity</h2>
            <ul className={styles.activityList}>
              {dashboard.activity.map((item) => (
                <li key={item.id} className={styles.activityItem}>
                  <span className={styles.action}>{item.action}</span>
                  <span className={styles.document}>{item.document}</span>
                  <span className={styles.time}>{item.time}</span>
                </li>
              ))}
            </ul>
          </section>
        </>
      )}
    </div>
  );
}
