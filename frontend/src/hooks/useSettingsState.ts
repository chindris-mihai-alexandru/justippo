"use client";

import { useState, useEffect, useCallback } from "react";

const SETTINGS_KEY = "evidenceeu_settings";

interface Settings {
  readonly theme: "light" | "dark" | "system";
  readonly language: "en" | "de" | "fr";
  readonly notifications: boolean;
}

const DEFAULT_SETTINGS: Settings = {
  theme: "system",
  language: "en",
  notifications: true,
};

type SettingsStatus = "loading" | "success" | "error";

interface SettingsState {
  readonly status: SettingsStatus;
  readonly settings: Settings;
  readonly saved: boolean;
  readonly updateSettings: (partial: Partial<Settings>) => void;
  readonly save: () => void;
}

export function useSettingsState(): SettingsState {
  const [status, setStatus] = useState<SettingsStatus>("loading");
  const [settings, setSettings] = useState<Settings>(DEFAULT_SETTINGS);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    try {
      const stored = localStorage.getItem(SETTINGS_KEY);
      if (stored) {
        const parsed = JSON.parse(stored) as Partial<Settings>;
        setSettings({ ...DEFAULT_SETTINGS, ...parsed });
      }
      setStatus("success");
    } catch {
      setStatus("error");
    }
  }, []);

  const updateSettings = useCallback((partial: Partial<Settings>) => {
    setSettings((prev) => ({ ...prev, ...partial }));
    setSaved(false);
  }, []);

  const save = useCallback(() => {
    try {
      localStorage.setItem(SETTINGS_KEY, JSON.stringify(settings));
    } catch {
      // localStorage unavailable
    }
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  }, [settings]);

  return { status, settings, saved, updateSettings, save };
}
