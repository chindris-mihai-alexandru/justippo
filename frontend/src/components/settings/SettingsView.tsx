"use client";

import styles from "./SettingsView.module.css";
import { useSettingsState } from "@/hooks/useSettingsState";
import { Button, Spinner } from "@/components/atoms";

interface SettingsViewProps {
  readonly className?: string;
}

export function SettingsView({ className = "" }: Readonly<SettingsViewProps>) {
  const { status, settings, saved, updateSettings, save } = useSettingsState();

  if (status === "loading") {
    return (
      <div className={`${styles.container} ${className}`}>
        <div className={styles.centerState} role="status">
          <Spinner size="md" aria-label="Loading settings" />
        </div>
      </div>
    );
  }

  return (
    <div className={`${styles.container} ${className}`}>
      <h1 className={styles.heading}>Settings</h1>

      {saved && (
        <div className={styles.toast} role="status">
          Settings saved.
        </div>
      )}

      <div className={styles.form}>
        <label className={styles.field}>
          Theme
          <select
            value={settings.theme}
            onChange={(e) =>
              updateSettings({ theme: e.target.value as "light" | "dark" | "system" })
            }
            className={styles.select}
          >
            <option value="system">System</option>
            <option value="light">Light</option>
            <option value="dark">Dark</option>
          </select>
        </label>

        <label className={styles.field}>
          Language
          <select
            value={settings.language}
            onChange={(e) => updateSettings({ language: e.target.value as "en" | "de" | "fr" })}
            className={styles.select}
          >
            <option value="en">English</option>
            <option value="de">German</option>
            <option value="fr">French</option>
          </select>
        </label>

        <label className={styles.field}>
          <input
            type="checkbox"
            checked={settings.notifications}
            onChange={(e) => updateSettings({ notifications: e.target.checked })}
          />
          Enable notifications
        </label>

        <Button variant="primary" onClick={save}>
          Save Settings
        </Button>
      </div>
    </div>
  );
}
