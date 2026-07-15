"use client";

import styles from "./Sidebar.module.css";
import Link from "next/link";
import { useAuth } from "@/context/AuthContext";
import {
  GitCompare,
  LayoutDashboard,
  Mail,
  MessageSquare,
  Search,
  Settings,
  Upload,
} from "lucide-react";

interface SidebarProps {
  readonly isOpen: boolean;
  readonly onClose: () => void;
}

const NAV_ITEMS = [
  { href: "/dashboard", label: "Dashboard", icon: "dashboard" },
  { href: "/search", label: "Search", icon: "search" },
  { href: "/chat", label: "Chat", icon: "chat" },
  { href: "/upload", label: "Upload", icon: "upload" },
  { href: "/translation", label: "Translate", icon: "translate" },
  { href: "/compare", label: "Compare", icon: "compare" },
] as const;

const AUTH_ITEMS = [
  { href: "/exchange", label: "Exchange", icon: "exchange" },
  { href: "/settings", label: "Settings", icon: "settings" },
] as const;

export function Sidebar({ isOpen, onClose }: Readonly<SidebarProps>) {
  const { isAuthenticated } = useAuth();

  return (
    <>
      {isOpen && <div className={styles.overlay} onClick={onClose} aria-hidden="true" />}
      <aside
        className={`${styles.sidebar} ${isOpen ? styles.open : ""}`}
        aria-label="Sidebar navigation"
      >
        <nav className={styles.nav} aria-hidden={!isOpen}>
          {NAV_ITEMS.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className={styles.link}
              tabIndex={isOpen ? undefined : -1}
            >
              {item.label}
            </Link>
          ))}
          {isAuthenticated &&
            AUTH_ITEMS.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                className={styles.link}
                tabIndex={isOpen ? undefined : -1}
              >
                {item.label}
              </Link>
            ))}
        </nav>
      </aside>
    </>
  );
}
