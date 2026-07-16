import styles from "./BottomNav.module.css";
import Link from "next/link";
import { useAuth } from "@/context/AuthContext";
import { usePrimaryNavigation } from "@/hooks/usePrimaryNavigation";

export function BottomNav() {
  const { isAuthenticated } = useAuth();
  const items = usePrimaryNavigation(isAuthenticated);

  return (
    <nav className={styles.bottomNav} aria-label="Mobile navigation">
      {items.map((item) => (
        <Link key={item.href} href={item.href} className={styles.item}>
          <span className={styles.label}>{item.label}</span>
        </Link>
      ))}
    </nav>
  );
}
