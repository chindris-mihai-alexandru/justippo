import { ExpoConfig } from "expo/config";

const config: ExpoConfig = {
  name: "EvidenceEU",
  slug: "evidenceeu",
  version: "0.1.0",
  orientation: "portrait",
  scheme: "evidenceeu",
  userInterfaceStyle: "automatic",
  platforms: ["ios", "android", "web"],
  web: {
    bundler: "metro",
    output: "single",
  },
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
