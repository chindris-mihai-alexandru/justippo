import { ExpoConfig } from "expo/config";

const config: ExpoConfig = {
  name: "EvidenceEU",
  slug: "evidenceeu",
  version: "1.0.0",
  orientation: "portrait",
  scheme: "evidenceeu",
  platforms: ["ios", "android"],
  newArchEnabled: true,
  ios: {
    supportsTablet: true,
    bundleIdentifier: "eu.evidence.evidenceeu",
  },
  android: {
    adaptiveIcon: {
      backgroundColor: "#005796",
    },
    package: "eu.evidence.evidenceeu",
  },
  plugins: ["expo-router", "expo-secure-store"],
};

export default config;
