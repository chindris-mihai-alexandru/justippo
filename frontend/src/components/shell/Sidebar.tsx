"use client";

import styles from "./Sidebar.module.css";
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
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/search", label: "Search", icon: Search },
  { href: "/chat", label: "Chat", icon: MessageSquare },
  { href: "/upload", label: "Upload", icon: Upload },
  { href: "/compare", label: "Compare", icon: GitCompare },
] as const;

const AUTH_ITEMS = [
  { href: "/exchange", label: "Exchange", icon: Mail },
  { href: "/settings", label: "Settings", icon: Settings },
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
        <nav className={styles.nav}>
          {NAV_ITEMS.map((item) => (
            <a key={item.href} href={item.href} className={styles.link}>
              <item.icon size={18} aria-hidden="true" />
              {item.label}
            </a>
          ))}
          {isAuthenticated &&
            AUTH_ITEMS.map((item) => (
              <a key={item.href} href={item.href} className={styles.link}>
                <item.icon size={18} aria-hidden="true" />
                {item.label}
              </a>
            ))}
        </nav>
      </aside>
    </>
  );
}
