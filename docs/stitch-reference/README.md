# Stitch Reference — EvidenceEU Design System

> **Source of Truth (revamp):** EvidenceEU Enterprise Design System Stitch project **`16375579204261083556`** (Mihai's project, 105 screens). Use this for the UI/UX revamp — see `docs/frontend-revamp-guide.md`.
> **Legacy/Archived:** Karen's Stitch project `14853395309297419919` (88 screens, converted 2026-07-02 via HolyStitch). Kept only as a historical visual reference; **do NOT use this ID as the source for new work** — the revamp builds from `16375579204261083556`.

**Screenshots (canonical):** `generated/` directory (105 PNG files from `16375579204261083556`)

---

## What's Here

This directory contains two sets of design references:

1. **HolyStitch conversion** of Karen's legacy Stitch project `14853395309297419919` → React/Next.js (`stitch-source/`, `screenshots/`). *Archived historical reference only.*
2. **Screenshots** from the canonical EvidenceEU Enterprise Design System Stitch project `16375579204261083556` (`generated/`) — **use this for new work.**

### Files

| Directory | Contents | Purpose |
|-----------|----------|---------|
| `stitch-source/` | 86 original HTML files | **Ground truth** — pixel-accurate reference |
| `screenshots/` | 88 PNG screenshots | Visual reference from Karen's project |
| `generated/` | 105 PNG screenshots | Visual reference from EvidenceEU Enterprise Design System |
| `project-context.md` | Routing table + checklist | Component-to-screen mapping |
| `README.md` | This file | How to use the reference |

### Full stitch-to-react Output (via MCP server)

The complete conversion output is available via the `holystitch` MCP server in Zed IDE (the tool is now named **stitch-to-react**, `@stitch-to-react/mcp-server`).
To regenerate, launch the Zed IDE agent from the evidence-eu directory and ask:
```
Use the holystitch MCP server to compile Stitch project 16375579204261083556 to Next.js
```

The MCP server handles the conversion deterministically (no AI tokens).

### How to Use

1. **Open `stitch-source/*.html`** to see the intended design
2. **Find matching `<!-- ComponentName -->`** markers in the HTML
3. **Build production components** in `src/components/{domain}/` following existing patterns
4. **Reference the full output** via the `holystitch` MCP server if needed

---

## Component Categories (by Feature)

### Upload (existing)
| Screen | Source HTML | Key Components |
|--------|-------------|----------------|
| Upload / Idle | `Upload___Idle.html` | `SideNavBarShellComponent`, `TopNavBarShellComponent`, `MainContentAreaUploadIdle` |
| Upload / Dragover | `Upload___Dragover.html` | `SideNavBarUploadDragover`, `MainContentAreaUploadDragover` |
| Upload / File Selected | `Upload___File_Selected.html` | `SideNavBarSharedComponentUploadFileSelected`, `MainContentCanvasUploadFileSelected` |
| Upload / Uploading | `Upload___Uploading.html` | `SideNavBarAnchorUploadUploading`, `MainContentArea` |
| Upload / Processing OCR | `Upload___Processing_OCR.html` | `SideNavBarAuthoritySource`, `MainContentAreaUploadProcessingOCR` |
| Upload / Complete | `Upload___Complete.html` | `SideNavBarAnchorUploadComplete`, `TopNavBarAnchorUploadComplete`, `MainContentAreaUploadComplete` |
| Upload / Error | `Upload___Error__Audited_.html` | `SideNavBarAnchorUploadErrorAudited`, `TopNavBarAnchorUploadErrorAudited`, `MainContentAreaUploadErrorAudited` |

### Search (existing)
| Screen | Source HTML | Key Components |
|--------|-------------|----------------|
| Search / Empty | `Search___Empty.html` | `SideNavigationBar`, `MainContentCanvasSearchEmpty` |
| Search / Query Entered | `Search___Query_Entered.html` | `SideNavBarSearchQueryEntered`, `TopNavBarSearchQueryEntered`, `MainContentSearchQueryEntered`, `BottomNavigation` |
| Search / Streaming First Result | `Search___Streaming_First_Result.html` | `TopNavBarJSONAnchor`, `SideNavBarJSONAnchor`, `MainContentCanvasSearchStreamingFirstResult`, `MobileBottomNavigationJSONAnchorLogic` |
| Search / Results Complete | `Search___Results_Complete.html` | `TopNavBarSearchResultsComplete`, `SideNavBarHiddenOnMobile`, `MainContentAreaSearchResultsComplete`, `RightSidePanelContextInfo`, `MobileBottomNavBar` |
| Search / No Results | `Search___No_Results.html` | — |
| Search / Error | `Search___Error.html` | `TopNavBarSearchError`, `SideNavBarSearchError`, `MainContentAreaSearchError` |

### Compare (existing)
| Screen | Source HTML | Key Components |
|--------|-------------|----------------|
| Compare / Side By Side | `Compare___Side_By_Side.html` | `SideNavBarAnchor`, `MainCanvas` |
| Compare / Inline Diff | `Compare___Inline_Diff.html` | `TopNavBarCompareInlineDiff`, `SideNavBarCompareInlineDiff`, `MainContentAreaCompareInlineDiff`, `FloatingAction` |
| Compare / Source Only | `Compare___Source_Only.html` | `TopNavBarCompareSourceOnly`, `SideNavBarCompareSourceOnly`, `MainWorkspace`, `MobileNavigationBarHiddenOnDesktop` |
| Compare / Modified Block Expanded | `Compare___Modified_Block_Expanded.html` | `SideNavBarSharedComponent`, `TopNavBarSharedComponent`, `MainContentAreaCompareModifiedBlockExpanded`, `FloatingChatMiniContextUserMicroInteraction` |
| Mobile / Compare Tabs | `Mobile___Compare_Tabs.html` | `TopAppBarMobileCompareTabs`, `StickyStatsPanel`, `TabbedNavigationMobileCompareTabs`, `DiffContentArea`, `BottomNavBar` |

### Exchange (existing)
| Screen | Source HTML | Key Components |
|--------|-------------|----------------|
| Exchange / Create Room | `Exchange___Create_Room.html` | — |
| Exchange / Send Document | `Exchange___Send_Document.html` | `SidebarNavigation`, `MainContentAreaExchangeSendDocument`, `BottomNavBarMobileOnly` |

### Translation (Phase 1)
| Screen | Source HTML | Key Components |
|--------|-------------|----------------|
| Translation / Ready To Translate | `Translation___Ready_To_Translate.html` | `TopNavBarTranslationReadyToTranslate`, `SideNavBarTranslationReadyToTranslate`, `MainContentCanvasTranslationReadyToTranslate`, `FooterMetaInfo` |
| Translation / Translating | `Translation___Translating.html` | `TopNavigationBarSharedComponent`, `SideNavigationBarSharedComponent`, `MainContentAreaTranslationTranslating` |
| Translation / Complete DE to EN | `Translation___Complete_DE_to_EN.html` | `SideNavBarAuthority`, `TopNavBarAuthority`, `ContentCanvas` |
| Translation / Complete EN to FR | `Translation___Complete_EN_to_FR.html` | `TopNavBarShell`, `SideNavBarShell`, `MainContentAreaTranslationCompleteENToFR` |
| Translation / Truncated Warning | `Translation___Truncated_Warning.html` | `SideNavBarTranslationTruncatedWarning`, `MainContentAreaTranslationTruncatedWarning` |
| Translation / Failed | `Translation___Failed.html` | `SideNavBarTranslationFailed`, `MainContentAreaTranslationFailed` |
| Mobile / Translation Viewer Tabs | `Mobile___Translation_Viewer_Tabs.html` | `TopAppBarMobileTranslationViewerTabs`, `MainContentMobileTranslationViewerTabs`, `BottomNavBar` |

### Chat (Phase 2 reference)
| Screen | Source HTML | Key Components |
|--------|-------------|----------------|
| Chat / Empty - Logged In | `Chat___Empty_-_Logged_In.html` | — |
| Chat / Empty - Logged Out | `Chat___Empty_-_Logged_Out.html` | `TopNavBarChatEmptyLoggedOut`, `SideNavBar`, `MainContentCanvas` |
| Chat / With Response | `Chat___With_Response.html` | `SideNavBarLegalWorkspace`, `MainContentAreaChatWithResponse`, `BottomNavBarMobileOnly` |
| Chat / Document Upload Inline | `Chat___Document_Upload_Inline.html` | `PredictedComponent`, `MainContentCanvasChatDocumentUploadInline` |
| Mobile / Chat Empty | `Mobile___Chat_Empty.html` | `TopAppBarMobileChatEmpty`, `MainContentCanvasMobileChatEmpty`, `FloatingChatInputWrapper`, `BottomNavBar` |
| Mobile / Chat With Response | `Mobile___Chat_With_Response.html` | `TopAppBar`, `MainContentCanvasMobileChatWithResponse`, `ChatInputAreaTaskFocused`, `BottomNavBar` |

### Matrix Login (existing partial)
| Screen | Source HTML | Key Components |
|--------|-------------|----------------|
| Matrix Login Modal / Default | `Matrix_Login_Modal___Default.html` | `BlurredBackgroundWorkspaceContent`, `LoginModalOverlayMatrixLoginModalDefault` |
| Matrix Login Modal / Homeserver Entry | `Matrix_Login_Modal___Homeserver_Entry.html` | `MainContentCanvasMatrixLoginModalHomeserverEntry`, `Footer` |
| Matrix Login Modal / EvidenceEU Account | `Matrix_Login_Modal___EvidenceEU_Account.html` | `TopNavigationShellSuppressed`, `LoginContainer`, `DecorativeInfoCardsBentoStyleBackgroundContext`, `GlobalFooter` |
| Matrix Login Modal / GDPR Consent Missing | `Matrix_Login_Modal___GDPR_Consent_Missing.html` | `TopAppBarSuppression`, `GlobalFooterMatrixLoginModalGDPRConsentMissing` |
| Matrix Login Modal / Redirect Back | `Matrix_Login_Modal___Redirect_Back.html` | `SubtleBackgroundShaderAnimation`, `ContextSpecificFooterSimplifiedPerShellRules`, `SecurityInformationCardFloatingAsymmetricLayout` |
| Mobile / Matrix Login Modal | `Mobile___Matrix_Login_Modal.html` | — |
| Mobile / Matrix Login Modal (Audited) v2 | `Mobile___Matrix_Login_Modal__Audited__v2.html` | `BackgroundContentMockWorkspace`, `MatrixLoginModalOverlay` |

### Settings (Phase 2 reference)
| Screen | Source HTML | Key Components |
|--------|-------------|----------------|
| Settings / Profile & Security | `Settings___Profile___Security.html` | `TopNavBarShellSettingsProfileSecurity`, `SideNavBarShellSettingsProfileSecurity`, `MainCanvasSettingsProfileSecurity`, `ContextualFooterHelpLinkOnly` |
| Settings / Data Mapping | `Settings___Data_Mapping.html` | — |
| Settings / Accessibility & UI | `Settings___Accessibility___UI.html` | `SidebarNavigationSettingsAccessibilityUI`, `MainContentCanvasSettingsAccessibilityUI`, `VisualIdentityBackgroundElement` |
| Settings / Compliance & Governance | `Settings___Compliance___Governance.html` | — |

### Design Tokens / Reference
| Screen | Source HTML | Purpose |
|--------|-------------|---------|
| 10 Design Tokens | `10_Design_Tokens.html` | Color palette, typography, spacing |
| Core Components | `Core_Components.html` | Reusable UI primitives |
| 00 Cover + Traceability | `00_Cover___Traceability.html` | Project cover page |
| 01 Current UI Reference | `01_Current_UI_Reference.html` | Current production UI |
| Chat & Data Components | `Chat___Data_Components.html` | Chat + data display primitives |

---

## Design Tokens (from `tailwind.config.js`)

> **Token reconciliation (2026-07-12):** Canonical primary is **`#005796`**. The legacy Karen/HolyStitch value **`#1D70B8`** is repurposed as **`primary-container`** only — never as primary. See `frontend/src/styles/tokens.css`.

The Stitch design system uses:

- **Primary:** `#005796` (canonical brand blue)
- **Primary Container:** `#1d70b8` (lighter accent — NOT primary)
- **Error:** `#D4351C`
- **Success:** `#00703C`
- **Warning:** `#F47738`
- **Font:** Public Sans
- **Radius:** `0.25rem` / `0.5rem`
- **Spacing:** 4px base

---

## Next Steps

1. **Review source HTML** for each feature category
2. **Identify production components** to build in `src/components/{domain}/`
3. **Follow existing patterns** (CSS Modules, Tailwind, accessibility)
4. **Merge design tokens** from `tailwind.config.js` into `tokens.css`
5. **Delete this reference** after production components are built

---

## HolyStitch Output

Available via the `holystitch` MCP server in AdaL.
The server compiles Stitch project `16375579204261083556` to Next.js/React deterministically.
