"use client";

import styles from "./DashboardView.module.css";
import { useDashboard, type DashboardViewState } from "@/hooks/useDashboard";
import { Badge, Button, Skeleton, SkeletonCard } from "@/components/atoms";
import { FileText, Mail, Search, Upload } from "lucide-react";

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
          <Upload aria-hidden="true" />
          <p className={styles.emptyText}>Upload your first document to get started.</p>
          <a href="/upload" className={styles.emptyAction}>
            Upload your first document
          </a>
        </div>
      )}

      {dashboard.viewState === "success" && (
        <>
          <section className={styles.statsGrid} aria-label="Workspace statistics">
            {dashboard.stats.map((stat) => (
              <div key={stat.label} className={styles.statCard}>
                <strong>{stat.value}</strong>
                <span>{stat.label}</span>
              </div>
            ))}
          </section>

          <section className={styles.quickSection}>
            <h2 className={styles.sectionTitle}>Quick actions</h2>
            <div className={styles.quickGrid}>
              <a href="/upload" className={styles.quickAction}>
                <Upload aria-hidden="true" />
                Upload document
              </a>
              <a href="/search" className={styles.quickAction}>
                <Search aria-hidden="true" />
                Search
              </a>
              <a href="/exchange" className={styles.quickAction}>
                <Mail aria-hidden="true" />
                Exchange
              </a>
            </div>
          </section>

          <section className={styles.documentsSection}>
            <h2 className={styles.sectionTitle}>Recent documents</h2>
            <div className={styles.documentGrid}>
              {dashboard.documents.map((document) => (
                <a
                  key={document.id}
                  href={`/viewer/${document.id}`}
                  className={styles.documentCard}
                >
                  <FileText aria-hidden="true" />
                  <strong>{document.name}</strong>
                  <Badge variant="info">{document.languagePair}</Badge>
                  <span>{document.date}</span>
                </a>
              ))}
            </div>
          </section>

          <section className={styles.searchesSection}>
            <h2 className={styles.sectionTitle}>Recent searches</h2>
            <ul className={styles.activityList}>
              {dashboard.searches.map((search) => (
                <li key={search.id} className={styles.activityItem}>
                  <Search aria-hidden="true" />
                  <span className={styles.document}>{search.query}</span>
                  <span className={styles.time}>{search.time}</span>
                </li>
              ))}
            </ul>
          </section>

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
