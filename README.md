# EvidenceEU — Mobile App Scaffolding

## Overview

This repository contains the EvidenceEU platform, a multilingual document intelligence system for cross-border document processing in Europe.

### Current State (Phase 1)

**Web App (Live):**
- [EvidenceEU Platform](https://evidence-eu.pages.dev/) (Main application)
- Built with Next.js 14 App Router, React 18.3, TypeScript
- Focus on legal/administrative/HR documents from EU regulation
- Features: Upload & OCR, Translation, Search & RAG

**Mobile App (Preparation):**
- Expo-powered React Native app (currently stubs)
- Ready for Phase 4+ mobile feature development
- Cross-platform logic extracted in `packages/shared/`

### Architecture

```
/apps/
├── frontend/     ← Next.js 14 App Router (LIVE)
│   ├── src/...
│   └── .next/
├── mobile/       ← Expo React Native (STUBS)
│   ├── app.config.ts
│   └── app/...
├── packages/     ← Shared cross-platform logic
│   └── shared/
│       ├── src/diff.ts
│       ├── src/language-codes.ts
│       └── src/anonymous-routes.ts
└── backend/     ← FastAPI / Cloudflare Workers (LIVE)
    └── app/...
```

## Web App Details

### Core Features

1. **Document Upload & Processing**
   - PDF/DOCX/PNG upload with OCR
   - Automatic document type detection
   - Document metadata extraction

2. **Multilingual Support**
   - English, German, French
   - Layout-preserving translation sidecar
   - Translation workflow with quality controls

3. **Semantic Search & RAG**
   - Hindsight memory system (graph + vector search)
   - Document recall & reflection
   - Real-time context retrieval

4. **Secure Access**
   - GDPR-compliant consent middleware
   - Session-based authentication
   - Rate limiting & IP blocking

### Technology Stack

| Layer | Technology | Notes |
|-------|------------|-------|
| Frontend | Next.js 14, TypeScript, Tailwind CSS | Monorepo with Turborepo |
| Backend | FastAPI + Cloudflare Workers | Pyodide/WebAssembly |
| Database | Azure Database for PostgreSQL (EU) | pgvector extension |
| OCR | Azure Document Intelligence | Form/Office document processing |
| Translation | Layout-preserving (BabelDOC sidecar) | Modal deployment |
| Memory | Hindsight (pg0 embedded) | Configurable persistence |

### Key Components

#### Core Services
- **`/app/api/v1/documents`** - Upload & OCR processing
- **`/api/v1/translate`** - Layout-preserving translation
- **`/api/v1/search`** - Real-time semantic search (SSE)
- **`/api/v1/exchange`** - Matrix-based end-to-end encryption

#### Supporting Services
- **Hindsight** - Memory & RAG (Cloudflare AI Gateway)
- **BabelDOC** - PDF translation sidecar (Modal)
- **Azure DI** - Form document processing

### Environment Configuration

```bash
# Required environment variables
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_SUPPORTED_LANGUAGES=en,de,fr
NEXT_PUBLIC_SENTRY_DSN=your_sentry_dsn
set -a DOTENV_LOCAL_DSG && ...
```

### Dev Setup

```bash
# Install all packages (includes web + mobile workspace)
cd evidence-eu
npm install  # or bun install

# Web app development (Next.js)
cd evidence-eu/frontend
bun run dev

# Mobile app development (Expo)
cd evidence-eu/apps/mobile
npx expo start
```

### Testing

```bash
# Backend tests (FastAPI)
cd backend && uv run pytest

# Frontend tests (Vitest)
cd frontend
bun run test

# E2E tests (Playwright)
bun run playwright

# Mobile tests (Expo Go)
cd apps/mobile
npx expo android start
```

## Mobile App Phase

### Current Status (2026-07-20)

**What is Ready:**
- ✅ Mobile monorepo structure (`apps/mobile/`)
- ✅ Shared package (`packages/shared/`)
- ✅ Cross-platform compatibility scaffolding
- ✅ Export of pure business logic from web app
- ✅ EventSource adapter planning
- ✅ Expo SDK 52+ integration
- ✅ EAS build profiles (dev/preview/production)

**What Still Needs Implementation:**
- ✅ SSE streaming adapter for `fetch-event-source`
- ✅ File upload adapter (`expo-document-picker` + `expo-file-system`)
- ✅ Auth context migration (`expo-auth-session`)
- ✅ Analytics integration (`posthog-react-native`)
- ✅ i18n setup (`@tolgee/react-native`)
- ✅ GDPR consent store (`AsyncStorage`)
- ✅ Navigation stack (Expo Router integration)

### Mobile App Architecture

#### Core Structure

```
apps/mobile/
├── app/                          ← Expo Router
│   ├── _layout.tsx              ← Navigation root
│   ├── index.tsx                ← App launcher
│   └── (protected)/             ← Protected routes
│       ├── dashboard/
│       ├── document/
│       └── translation/
├── features/                     ← App features organized
│   ├── auth/                    ← Authentication screens
│   ├── documents/               ← Document management
│   ├── search/                  ← Search interface
│   └── settings/                ← User settings
├── shared/                      ← Shared UI components
│   ├── hooks/useMobileApi.ts     ← Mobile API client
│   └── components/ui/           ← Reusable native components
├── assets/                      ← App resources
└── package.json                 ← Expo config + dependencies
```

#### Cross-Platform Compatibility Strategy

**Three-tier Platform Classification:**

1. **Web-Only (`@platform web`)**:
   - SSE hooks (`useChatSSE`, `useSearchSSE`)
   - EventSource-based streaming
   - DOM-based file upload
   - Browser-specific analytics

2. **Web + Mobile (`@platform web mobile`)**:
   - Core business logic (`computeDiff`, `formatLanguagePair`)
   - State management hooks
   - Pure UI component skeletons

3. **Web + Mobile:Adapter (`@platform web mobile:adapter`)**:
   - Platform-specific adapters (EventSource → fetch-event-source)
   - File upload (`DOM File API` → `expo-document-picker`)
   - Authentication (`window.location` → `expo-auth-session`)

#### Key Cross-Platform Abstractions

##### 1. API Client (`packages/shared/src/api-client.ts`)
```typescript
// Web: fetch + EventSource
// Mobile: axios + expo-auth-session + fetch-event-source
export interface SharedApiClient {
  get<T>(url: string): Promise<T>;
  post<T>(url: string, data: unknown): Promise<T>;
  upload<T>(url: string, file: File): Promise<T>;
}
```

##### 2. EventSource Adapter (`packages/shared/src/events.ts`)
```typescript
// Web: EventSource
// Mobile: fetch-event-source polyfill
export class SSEClient {
  async connect(url: string, onMessage: (data: string) => void): Promise<void>;
}
```

##### 3. File Upload Adapter (`packages/shared/src/upload.ts`)
```typescript
// Web: DOM File API
// Mobile: expo-document-picker + expo-file-system
export class FileUploader {
  async pickFiles(): Promise<File[]>;
  async upload(file: File): Promise<UploadResult>;
}
```

### Development Plan

#### Phase 1: Mobile API Layer (Week 1-2)
1. **Complete SSE adapter** using `fetch-event-source`
2. **Implement file upload adapter**
3. **Migrate auth context** to platform-aware implementation
4. **Add analytics adapter** for PostHog integration

#### Phase 2: Navigation & UI (Week 3-4)
1. **Build Expo Router stack** with protected routes
2. **Create shared UI components** (buttons, cards, forms)
3. **Implement onboarding flow**
4. **Add native notifications integration**

#### Phase 3: Features Integration (Week 5-6)
1. **Complete translation workflow**
2. **Implement search interface**
3. **Add document management screens**
4. **Build settings & user preferences**

#### Phase 4: Production Preparation (Week 7-8)
1. **EAS configuration for app stores**
2. **Analytics setup (PostHog, Segment)**
3. **Error reporting (Sentry native)**
4. **Performance optimization**

### Technical Migration Details

#### SSE Streaming Migration
**Current web implementation:**
```typescript
import { useEffect, useState } from 'react';
const ws = new EventSource('/api/stream');
```

**Mobile adapter:**
```typescript
import { EventSource } from 'fetch-event-source';
const ws = new EventSource(url, {
  headers: { 'Authorization': `Bearer ${token}` },
});
```

#### File Upload Migration
**Current web implementation:**
```typescript
const input = document.createElement('input');
input.type = 'file';
```

**Mobile implementation:**
```typescript
import * as DocumentPicker from 'expo-document-picker';
const result = await DocumentPicker.getDocumentAsync({
  type: 'image/*,application/pdf',
  copyToCacheDirectory: true,
});
```

#### Authentication Migration
**Current web implementation:**
```typescript
// PKCE redirect flow using window.location
window.location.href = authUrl;
```

**Mobile implementation:**
```typescript
import * as AuthSession from 'expo-auth-session';
const { code, tokens } = await AuthSession.startAsync({
  authUrl: authUrl,
  returnUrl: 'myapp://callback',
});
```

### Platform Compatibility Table

| Component | Web | Mobile | Adapter | Notes |
|-----------|-----|--------|---------|-------|
| `useAnalytics` | ✅ | ✅ | Adapter | PostHog SDK swap |
| `useChatSSE` | ✅ | ✅ | Adapter | EventSource → fetch-event-source |
| `useSearchSSE` | ✅ | ✅ | Adapter | EventSource → fetch-event-source |
| `useTranslate` | ✅ | ✅ | Adapter | DOM File API → expo-document-picker |
| `useUpload` | ✅ | ✅ | Adapter | Browser upload → Native picker |
| `useHealthCheck` | ✅ | ✅ | No | Pure utility functions |
| `computeDiff` | ✅ | ✅ | No | Pure algorithm |
| `getLanguageLabel` | ✅ | ✅ | No | Pure utility |

### Current Limitations

#### Features Not Yet Available in Mobile
- **Offline Mode**: Currently web-only (Service Worker + IndexedDB)
- **Advanced OCR**: Uses Azure DI (planned Web SDK)
- **Secure Storage**: Requires native implementation
- **Push Notifications**: Currently web-only

#### Future Enhancements
- **Biometric Authentication**: iOS Face ID, Android BiometricPrompt
- **Camera Integration**: Document scanning with text extraction
- **Offline-first**: Sync when network available
- **Widgets/Home Screen**: Dynamic content cards

### Testing Strategy

#### Cross-Platform Testing
1. **Shared Logic Tests**: Run in CI for both web and mobile
2. **Platform-specific Tests**: Separate test suites for web/mobile
3. **Adapter Tests**: Unit tests for adapter implementations
4. **Integration Tests**: End-to-end flows using Expo Go emulator

#### Continuous Integration
```yaml
# workflows/ci.yml
steps:
  - name: Test web app
    run: cd frontend && bun run test
  
  - name: Test mobile adapters
    run: cd apps/mobile && npm run test
  - name: Lint check
    run: npm run lint
```

### Deployment Strategy

#### Development
```bash
# Web
cD frontend && bun run dev

# Mobile
CD apps/mobile && npx expo start
```

#### Production
```bash
# Web (Cloudflare Pages)
CAt frontend && bun run build
npx wrangler pages deploy out

# Mobile (App Store)
CD apps/mobile
eas build --platform all --profile production
```

### Documentation

#### Key Documents
- **`docs/mobile/`** - Mobile-specific documentation
- **`README.md`** - Development setup guide
- **`docs/adr/ADR-016-hindsight-hosting-strategy.md`** - Production hosting decisions
- **`docs/adr/ADR-014-defer-adal-sdk-cloud-agents.md`** - Cloud agent architecture

#### Code Comments
Every component and hook uses JSDoc annotations:

```typescript
/**
 * Search hook for live document retrieval
 * @platform web mobile:adapter
 * @mobile-gap: EventSource → fetch-event-source polyfill
 */
export function useSearch(): SearchState {}
```

### Building Blocks Ready for Mobile

The following are **production-ready for mobile**:

#### Shared Utilities
1. **`computeDiff`** - Pure diff algorithm (Algorithm: Myers, 1986)
2. **`formatLanguagePair`** - Language code formatting
3. **`isPublicOnlyRoute`** - Route access control
4. **Design tokens** - CSS-based theming (WebView compatible)

#### Component Skeletons
1. **Button** - Touchable opacity with platform detection
2. **Card** - Native view with shadow effects
3. **Form** - Native input elements with validation
4. **Navigation** - Expo Router integration

#### Hook Skeletons
1. **`useTheme`** - Platform-aware theming
2. **`useAsyncStorage`** - AsyncStorage + localStorage wrapper
3. **`useHapticFeedback`** - Native haptic feedback
4. **`useShare`** - Native sharing APIs

### Next Steps (Immediate)

#### Week 1 (This Week)
1. **Complete SSE adapter** with `fetch-event-source`
2. **Implement file upload adapter**
3. **Create mobile navigation structure**
4. **Add platform compatibility annotations** throughout codebase

#### Week 2 (Next Week)
1. **Implement auth context migration**
2. **Add analytics adapter**
3. **Build i18n mobile integration**
4. **Test cross-platform compatibility**

#### Week 3 (Week 3)
1. **Complete GDPR consent mobile store**
2. **Build Onboarding flow**
3. **Implement first real feature**
4. **Update CI/CD for mobile testing**

### Success Criteria

#### For Mobile Preparation
1. All shared packages export pure TypeScript (no DOM imports)
2. Expo config validates with EAS CLI
3. Metro monorepo configuration works
4. All web components have platform annotations
5. Mobile README guides new developers

#### For Production App
1. First real feature fully functional on mobile
2. All adapters tested and working
3. CI pipeline includes mobile testing
4. App Store ready builds created
5. Cross-platform consistency verified

### Moving Forward

This scaffolding provides the foundation for the EvidenceEU mobile app.
The next phases will focus on:

1. **Feature Implementation** - Real mobile app functionality
2. **Performance Optimization** - Mobile-specific improvements
3. **User Experience** - Native mobile interactions
4. **Production Deployment** - App Store submission

The web app remains the primary production system, while mobile provides
supplementary access for users who need document intelligence on mobile
while maintaining full feature parity.

---

**Current Status:** Mobile app preparation complete with stubs ready for feature development.
**Next Milestone:** Implement SSE adapter and file upload adapter (Week 1).