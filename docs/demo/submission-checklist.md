# EvidenceEU — Demo Video Submission Checklist

**Issue:** #29
**Date:** 2026-06-27

---

## Pre-Submission Checklist

### Content Requirements

- [ ] Video duration is 15–20 minutes (not shorter, not longer)
- [ ] All required team members visible on camera with valid ID (Mihai, Karen, Ahmed)
- [ ] Problem statement clearly articulated (40M+ cross-border migrants)
- [ ] Architecture overview shown (diagram + ADR highlights)
- [ ] Live workflow demonstrated: upload → OCR → translate → viewer
- [ ] German search query shown via SSE streaming
- [ ] Document comparison (/compare) shown
- [ ] Testing evidence shown (CI badges, test counts, coverage)
- [ ] Security evidence shown (33 injection tests, GDPR 8/8, 451 demo)
- [ ] Performance evidence shown (k6/Locust, p95 latency)
- [ ] Lessons learned segment included

### Technical Requirements

- [ ] Video format: MP4 (H.264)
- [ ] Resolution: 1920×1080 minimum
- [ ] Audio: clear, no echo, no background noise
- [ ] No credentials or API tokens visible on screen
- [ ] No real user documents shown (only EUR-Lex public domain PDFs)
- [ ] Screen text is readable at 1080p

### Submission Requirements

- [ ] Video uploaded to submission portal (or shared drive)
- [ ] Access permissions validated (instructor/grader can view)
- [ ] Video link added to `docs/design-and-testing.md` §1 Executive Summary
- [ ] Video link added to GitHub Release v1.0.0 notes
- [ ] ClickUp task `869dexb3w` marked complete with video link

### Post-Submission

- [ ] Verify video plays correctly on a different device
- [ ] Verify video link is accessible without login (if shared via link)
- [ ] Notify team that submission is complete

---

## Rubric Alignment

| Rubric Criterion   | Where in Video           | Evidence                                               |
| ------------------ | ------------------------ | ------------------------------------------------------ |
| Problem statement  | 01:00–02:30              | 40M migrants, broken tools, 3-pillar solution          |
| Technical solution | 02:30–04:00              | Architecture diagram, ADRs, edge-native stack          |
| Live demo          | 04:00–11:30              | Upload, OCR, translate, viewer, search, compare        |
| Testing/quality    | 11:30–14:30              | CI, 460 tests, 92% coverage, 33 security, GDPR 8/8, k6 |
| Team contribution  | 00:00–01:00, 16:00–17:00 | All members on camera, roles described                 |
| Reflection         | 14:30–16:00              | Pyodide constraints, AGPL, ß/SS, Phase 2 vision        |
