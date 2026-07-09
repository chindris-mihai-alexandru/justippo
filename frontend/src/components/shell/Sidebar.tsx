"use client";

import styles from "./Sidebar.module.css";
import { useAuth } from "@/context/AuthContext";

interface SidebarProps {
  readonly isOpen: boolean;
  readonly onClose: () => void;
}

const NAV_ITEMS = [
  { href: "/", label: "Home", icon: "home" },
  { href: "/search", label: "Search", icon: "search" },
  { href: "/upload", label: "Upload", icon: "upload" },
  { href: "/translation", label: "Translate", icon: "translate" },
  { href: "/compare", label: "Compare", icon: "compare" },
] as const;

const AUTH_ITEMS = [
  { href: "/dashboard", label: "Dashboard", icon: "dashboard" },
  { href: "/exchange", label: "Exchange", icon: "exchange" },
  { href: "/settings", label: "Settings", icon: "settings" },
] as const;

export function Sidebar({ isOpen, onClose }: Readonly<SidebarProps>) {
  const { isAuthenticated } = useAuth();

  return (
    <>
      {isOpen && (
        <div
          className={styles.overlay}
          onClick={onClose}
          aria-hidden="true"
        />
      )}
      <aside
        className={`${styles.sidebar} ${isOpen ? styles.open : ""}`}
        aria-label="Sidebar navigation"
        aria-hidden={!isOpen}
      >
        <nav className={styles.nav}>
          {NAV_ITEMS.map((item) => (
            <a key={item.href} href={item.href} className={styles.link}>
              {item.label}
            </a>
          ))}
          {isAuthenticated &&
            AUTH_ITEMS.map((item) => (
              <a key={item.href} href={item.href} className={styles.link}>
                {item.label}
              </a>
            ))}
        </nav>
      </aside>
    </>
  );
}
