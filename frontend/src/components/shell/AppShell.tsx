"use client";

import { usePathname } from "next/navigation";
import styles from "./AppShell.module.css";
import { NavigationBar } from "./NavigationBar";
import { Footer } from "./Footer";
import { BottomNav } from "./BottomNav";
import { AnonymousLayout } from "@/components/layouts";
import { isAnonymousRoute } from "@/lib/anonymous-routes";
import { useSidebarState } from "@/hooks/useSidebarState";

interface AppShellProps {
  readonly children: React.ReactNode;
}

export function AppShell({ children }: Readonly<AppShellProps>) {
  const pathname = usePathname();
  const { toggle } = useSidebarState();

  if (isAnonymousRoute(pathname)) {
    return <AnonymousLayout>{children}</AnonymousLayout>;
  }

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
