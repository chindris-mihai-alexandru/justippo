import styles from "./Badge.module.css";

interface BadgeProps {
  readonly children: React.ReactNode;
  readonly variant?: "default" | "success" | "error" | "warning" | "info";
  readonly className?: string;
}

export function Badge({
  children,
  variant = "default",
  className = "",
}: Readonly<BadgeProps>) {
  return (
    <span className={`${styles.badge} ${styles[variant]} ${className}`}>
      {children}
    </span>
  );
}
