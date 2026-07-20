{
  "name": "EvidenceEU",
  "slug": "evidenceeu",
  "version": "1.0.0",
  "orientation": "portrait",
  "scheme": "evidenceeu",
  "platforms": ["ios", "android"],
  "newArchEnabled": true,
  "ios": {
    "bundleIdentifier": "com.evidenceeu.app",
    "supportsTablet": true
  },
  "android": {
    "package": "com.evidenceeu.app",
    "adaptiveIcon": {
      "foregroundImage": "./assets/adaptive-icon.png",
      "backgroundColor": "#005796"
    }
  },
  "plugins": [
    "expo-router",
    "expo-secure-store",
    "expo-document-picker"
  ]
}