"use client";

import styles from "./AppShell.module.css";
import { NavigationBar } from "./NavigationBar";
import { Footer } from "./Footer";
import { BottomNav } from "./BottomNav";
import { useSidebarState } from "@/hooks/useSidebarState";

interface AppShellProps {
  readonly children: React.ReactNode;
}

export function AppShell({ children }: Readonly<AppShellProps>) {
  const { toggle } = useSidebarState();

  return (
    <div className={styles.shell}>
      <NavigationBar onMenuToggle={toggle} />
      <div className={styles.body}>
        <main id="main-content" className={styles.main}>
          {children}
        </main>
      </div>
      <Footer />
      <BottomNav />
      {/* aria-live region for SSE streaming updates (TRACK B will populate) */}
      <div
        aria-live="polite"
        aria-atomic="false"
        className={styles.srOnly}
        id="sse-announcements"
      />
    </div>
  );
}
