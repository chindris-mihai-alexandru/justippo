# EvidenceEU — Demo Recording Technical Setup

**Issue:** #29
**Date:** 2026-06-27

---

## Recommended Recording Tool: OBS Studio

**Choice:** OBS Studio (free, open-source, cross-platform)

**Justification:**

- Full control over screen capture region, webcam overlay, and audio sources
- No recording time limits (Loom free tier: 5 min; Zoom: 40 min)
- Output format: MP4 (H.264) — universally compatible with university submission portals
- Scene-based switching: pre-configure "Browser" scene and "Slides" scene for smooth transitions
- Local recording (no cloud dependency — GDPR-safe)

**Alternative:** QuickTime (macOS only) for simplicity, but lacks webcam overlay control.

---

## Hardware Setup

| Item              | Requirement           | Notes                                 |
| ----------------- | --------------------- | ------------------------------------- |
| Screen resolution | 1920×1080 minimum     | Matches Playwright capture resolution |
| Microphone        | Headset recommended   | Avoids echo; USB headset preferred    |
| Webcam            | 720p minimum          | For team intro/outro segments         |
| Lighting          | Well-lit, face camera | ID must be readable on camera         |
| Background        | Neutral, professional | Avoid distractions                    |

---

## Browser Setup

| Setting       | Value                                  | Reason                                                  |
| ------------- | -------------------------------------- | ------------------------------------------------------- |
| Browser       | Google Chrome                          | Matches Playwright Chromium in CI; consistent rendering |
| Resolution    | 1920×1080                              | Matches OBS canvas                                      |
| Zoom level    | 100%                                   | Avoid layout shifts                                     |
| DevTools      | Closed                                 | Clean UI for recording                                  |
| Cache         | Cleared before recording               | Ensures fresh load                                      |
| Bookmarks bar | Hidden                                 | Cleaner UI                                              |
| Extensions    | Disabled (except ad blocker if needed) | Avoid unexpected popups                                 |

---

## Demo Upload File

**Source:** EUR-Lex (public domain, GDPR-safe)

**Recommended document:**

- **Title:** "Directive 2014/54/EU — Measures Facilitating the Exercise of Rights of Workers in the Context of Freedom of Movement for Workers"
- **URL:** https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32014L0054
- **Why:** Cross-border worker rights — directly relevant to EvidenceEU's use case. Available in EN, DE, FR.
- **Format:** Download the PDF version (not HTML)

**Alternative:**

- GDPR text (Regulation 2016/679) — https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32016R0679
- EU Long-Term Residents Directive (2003/109/EC) — https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32003L0109

---

## Pre-Demo Warm-Up Protocol

Per AGENTS.md Demo Pipeline section:

1. **T-30 seconds:** Hit `GET /api/v1/health/` to warm the API Worker isolate
2. **T-20 seconds:** Hit `GET /api/v1/health/pipeline` to confirm all components healthy
3. **T-10 seconds:** Navigate to `/upload` page in browser to warm frontend
4. **T-0:** Start recording

This ensures the Cloudflare Worker isolate is warm and the 2-3s Pyodide cold start does not appear in the recording.

---

## OBS Studio Configuration

### Scene 1: "Slides" (architecture, problem, lessons)

- Source: Display Capture (slide deck in fullscreen)
- Webcam: Small overlay in bottom-right corner (optional)

### Scene 2: "Browser" (live demo)

- Source: Window Capture (Chrome browser window)
- Audio: System audio (for SSE streaming sounds if any) + microphone

### Scene 3: "Team" (intro, outro)

- Source: Video Capture Device (webcam, full frame)
- Audio: Microphone

### Output Settings

- Format: MP4
- Encoder: H.264 (x264 on macOS: VideoToolbox)
- Resolution: 1920×1080
- Frame rate: 30 fps
- Bitrate: 2500 Kbps (sufficient for screen + webcam)
- Audio: AAC, 128 Kbps, 44.1 kHz

---

## Recording Day Timeline

| Time     | Action                                                  |
| -------- | ------------------------------------------------------- |
| T-30 min | Team arrives, setup hardware, test OBS                  |
| T-20 min | Download EUR-Lex PDF, clear browser cache               |
| T-15 min | Run `scripts/smoke-test.sh` to verify production health |
| T-10 min | Dry run: walk through demo-script.md without recording  |
| T-5 min  | Warm-up protocol (hit /health/ endpoints)               |
| T-2 min  | Start OBS recording (5-sec test, verify audio)          |
| T-0      | Begin recording — follow recording-plan.md              |
| T+17 min | Stop recording, review for errors                       |
| T+20 min | Re-record any failed segments if needed                 |
| T+30 min | Export MP4, upload to submission portal                 |
