import styles from "./BottomNav.module.css";
import Link from "next/link";

const ITEMS = [
  { href: "/", label: "Home" },
  { href: "/search", label: "Search" },
  { href: "/upload", label: "Upload" },
  { href: "/translation", label: "Translate" },
  { href: "/settings", label: "Settings" },
] as const;

export function BottomNav() {
  return (
    <nav className={styles.bottomNav} aria-label="Mobile navigation">
      {ITEMS.map((item) => (
        <Link key={item.href} href={item.href} className={styles.item}>
          <span className={styles.label}>{item.label}</span>
        </Link>
      ))}
    </nav>
  );
}
