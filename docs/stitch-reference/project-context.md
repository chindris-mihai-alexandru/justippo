# Stitch → React Conversion — Agent Handoff

---

## 🤖 Instructions for the AI agent reading this file

The deterministic converter has scaffolded this project from the original Stitch HTML screens.
Your job is to complete the conversion so every page renders **pixel-accurately** against its
source HTML. Work through the checklist below in order.

**Before you touch a single file:**
1. Open every source file listed in the *Source HTML Reference* section below.
2. For each page route, read the matching `stitch-source/*.html` file from top to bottom.
   This is the single source of truth — if anything in the React output conflicts with
   the source HTML, the source HTML wins.
3. Cross-check every component against its section in the source HTML before editing.
   Do not rely on the generated JSX alone — the converter is regex-based and has known
   blind spots documented in the checklist below.

**How to match a component back to its source HTML:**
Look for the `<!-- ComponentName -->` comment marker in the source HTML — the block element
immediately following that comment is the exact HTML this component should reproduce.

- **10 Design Tokens** → `stitch-source/10_Design_Tokens.html`  (route: `/`)
- **Compare / Side By Side (Audited) v3** → `stitch-source/Compare___Side_By_Side__Audited__v3.html`  (route: `/compare-side-by-side-audited-v3`)
- **Upload / Uploading** → `stitch-source/Upload___Uploading.html`  (route: `/upload-uploading`)
- **Compare / Source Only** → `stitch-source/Compare___Source_Only.html`  (route: `/compare-source-only`)
- **Chat / Empty - Logged Out** → `stitch-source/Chat___Empty_-_Logged_Out.html`  (route: `/chat-empty-logged-out`)
- **Mobile / Chat With Response** → `stitch-source/Mobile___Chat_With_Response.html`  (route: `/mobile-chat-with-response`)
- **Matrix Login Modal / EvidenceEU Account** → `stitch-source/Matrix_Login_Modal___EvidenceEU_Account.html`  (route: `/matrix-login-modal-evidenceeu-account`)
- **Translation / Complete DE to EN** → `stitch-source/Translation___Complete_DE_to_EN.html`  (route: `/translation-complete-de-to-en`)
- **Upload / Uploading (Audited)** → `stitch-source/Upload___Uploading__Audited_.html`  (route: `/upload-uploading-audited-`)
- **Mobile / Upload Idle** → `stitch-source/Mobile___Upload_Idle.html`  (route: `/mobile-upload-idle`)
- **Mobile / Upload Complete** → `stitch-source/Mobile___Upload_Complete.html`  (route: `/mobile-upload-complete`)
- **Exchange / Send Document** → `stitch-source/Exchange___Send_Document.html`  (route: `/exchange-send-document`)
- **Compare / Side By Side** → `stitch-source/Compare___Side_By_Side.html`  (route: `/compare-side-by-side`)
- **Upload / Complete** → `stitch-source/Upload___Complete.html`  (route: `/upload-complete`)
- **Search / Streaming First Result** → `stitch-source/Search___Streaming_First_Result.html`  (route: `/search-streaming-first-result`)
- **Translation / Complete EN to FR** → `stitch-source/Translation___Complete_EN_to_FR.html`  (route: `/translation-complete-en-to-fr`)
- **Mobile / Translation Viewer Tabs** → `stitch-source/Mobile___Translation_Viewer_Tabs.html`  (route: `/mobile-translation-viewer-tabs`)
- **Mobile / Chat Empty** → `stitch-source/Mobile___Chat_Empty.html`  (route: `/mobile-chat-empty`)
- **Search / Streaming First Result (Audited)** → `stitch-source/Search___Streaming_First_Result__Audited_.html`  (route: `/search-streaming-first-result-audited-`)
- **Translation / Complete DE to EN (Audited)** → `stitch-source/Translation___Complete_DE_to_EN__Audited_.html`  (route: `/translation-complete-de-to-en-audited-`)
- **Translation / Translating** → `stitch-source/Translation___Translating.html`  (route: `/translation-translating`)
- **Compare / Source Only** → `stitch-source/Compare___Source_Only.html`  (route: `/compare-source-only`)
- **Settings / Profile & Security** → `stitch-source/Settings___Profile___Security.html`  (route: `/settings-profile-security`)
- **Mobile / Compare Tabs (Audited) v3** → `stitch-source/Mobile___Compare_Tabs__Audited__v3.html`  (route: `/mobile-compare-tabs-audited-v3`)
- **Mobile / Compare Tabs (Audited) v2** → `stitch-source/Mobile___Compare_Tabs__Audited__v2.html`  (route: `/mobile-compare-tabs-audited-v2`)
- **Search / Results Complete (Audited)** → `stitch-source/Search___Results_Complete__Audited_.html`  (route: `/search-results-complete-audited-`)
- **Chat / With Response** → `stitch-source/Chat___With_Response.html`  (route: `/chat-with-response`)
- **Translation / Translating (Audited)** → `stitch-source/Translation___Translating__Audited_.html`  (route: `/translation-translating-audited-`)
- **Compare / Inline Diff (Audited)** → `stitch-source/Compare___Inline_Diff__Audited_.html`  (route: `/compare-inline-diff-audited-`)
- **Upload / Idle (Audited)** → `stitch-source/Upload___Idle__Audited_.html`  (route: `/upload-idle-audited-`)
- **Search / Error** → `stitch-source/Search___Error.html`  (route: `/search-error`)
- **Matrix Login Modal / Homeserver Entry** → `stitch-source/Matrix_Login_Modal___Homeserver_Entry.html`  (route: `/matrix-login-modal-homeserver-entry`)
- **Settings / Profile & Security (Audited)** → `stitch-source/Settings___Profile___Security__Audited_.html`  (route: `/settings-profile-security-audited-`)
- **Upload / Idle** → `stitch-source/Upload___Idle.html`  (route: `/upload-idle`)
- **Upload / Processing OCR (Audited)** → `stitch-source/Upload___Processing_OCR__Audited_.html`  (route: `/upload-processing-ocr-audited-`)
- **Mobile / Translation Viewer Tabs (Audited) v2** → `stitch-source/Mobile___Translation_Viewer_Tabs__Audited__v2.html`  (route: `/mobile-translation-viewer-tabs-audited-v2`)
- **Upload / Idle (Audited) v2** → `stitch-source/Upload___Idle__Audited__v2.html`  (route: `/upload-idle-audited-v2`)
- **Upload / Dragover** → `stitch-source/Upload___Dragover.html`  (route: `/upload-dragover`)
- **Upload / Dragover (Audited) v2** → `stitch-source/Upload___Dragover__Audited__v2.html`  (route: `/upload-dragover-audited-v2`)
- **Chat / Document Upload Inline** → `stitch-source/Chat___Document_Upload_Inline.html`  (route: `/chat-document-upload-inline`)
- **Matrix Login Modal / Audited State** → `stitch-source/Matrix_Login_Modal___Audited_State.html`  (route: `/matrix-login-modal-audited-state`)
- **Compare / Modified Block Expanded** → `stitch-source/Compare___Modified_Block_Expanded.html`  (route: `/compare-modified-block-expanded`)
- **Upload / Dragover (Audited)** → `stitch-source/Upload___Dragover__Audited_.html`  (route: `/upload-dragover-audited-`)
- **Settings / Compliance & Governance (Audited)** → `stitch-source/Settings___Compliance___Governance__Audited_.html`  (route: `/settings-compliance-governance-audited-`)
- **Upload / Error (Audited) v2** → `stitch-source/Upload___Error__Audited__v2.html`  (route: `/upload-error-audited-v2`)
- **Upload / File Selected** → `stitch-source/Upload___File_Selected.html`  (route: `/upload-file-selected`)
- **Matrix Login Modal / Audited State v2** → `stitch-source/Matrix_Login_Modal___Audited_State_v2.html`  (route: `/matrix-login-modal-audited-state-v2`)
- **Search / Query Entered** → `stitch-source/Search___Query_Entered.html`  (route: `/search-query-entered`)
- **Mobile / Matrix Login Modal (Audited) v2** → `stitch-source/Mobile___Matrix_Login_Modal__Audited__v2.html`  (route: `/mobile-matrix-login-modal-audited-v2`)
- **Matrix Login Modal / GDPR Consent Missing** → `stitch-source/Matrix_Login_Modal___GDPR_Consent_Missing.html`  (route: `/matrix-login-modal-gdpr-consent-missing`)
- **Upload / Error (Audited)** → `stitch-source/Upload___Error__Audited_.html`  (route: `/upload-error-audited-`)
- **Compare / Side By Side** → `stitch-source/Compare___Side_By_Side.html`  (route: `/compare-side-by-side`)
- **Matrix Login Modal / Redirect Back** → `stitch-source/Matrix_Login_Modal___Redirect_Back.html`  (route: `/matrix-login-modal-redirect-back`)
- **Mobile / Compare Tabs** → `stitch-source/Mobile___Compare_Tabs.html`  (route: `/mobile-compare-tabs`)
- **Upload / Processing OCR (Audited) v2** → `stitch-source/Upload___Processing_OCR__Audited__v2.html`  (route: `/upload-processing-ocr-audited-v2`)
- **Compare / Side By Side (Audited) v2** → `stitch-source/Compare___Side_By_Side__Audited__v2.html`  (route: `/compare-side-by-side-audited-v2`)
- **Settings / Data Mapping (Audited)** → `stitch-source/Settings___Data_Mapping__Audited_.html`  (route: `/settings-data-mapping-audited-`)
- **Compare / Inline Diff** → `stitch-source/Compare___Inline_Diff.html`  (route: `/compare-inline-diff`)
- **01 Current UI Reference** → `stitch-source/01_Current_UI_Reference.html`  (route: `/01-current-ui-reference`)
- **Translation / Ready To Translate (Audited)** → `stitch-source/Translation___Ready_To_Translate__Audited_.html`  (route: `/translation-ready-to-translate-audited-`)
- **Settings / Accessibility & UI** → `stitch-source/Settings___Accessibility___UI.html`  (route: `/settings-accessibility-ui`)
- **Translation / Truncated Warning (Audited)** → `stitch-source/Translation___Truncated_Warning__Audited_.html`  (route: `/translation-truncated-warning-audited-`)
- **Compare / Inline Diff (Audited) v2** → `stitch-source/Compare___Inline_Diff__Audited__v2.html`  (route: `/compare-inline-diff-audited-v2`)
- **Core Components** → `stitch-source/Core_Components.html`  (route: `/core-components`)
- **Translation / Ready To Translate** → `stitch-source/Translation___Ready_To_Translate.html`  (route: `/translation-ready-to-translate`)
- **Mobile / Search Results** → `stitch-source/Mobile___Search_Results.html`  (route: `/mobile-search-results`)
- **Upload / Processing OCR** → `stitch-source/Upload___Processing_OCR.html`  (route: `/upload-processing-ocr`)
- **Search / Results Complete** → `stitch-source/Search___Results_Complete.html`  (route: `/search-results-complete`)
- **Translation / Failed** → `stitch-source/Translation___Failed.html`  (route: `/translation-failed`)
- **Translation / Truncated Warning** → `stitch-source/Translation___Truncated_Warning.html`  (route: `/translation-truncated-warning`)
- **Search / Empty** → `stitch-source/Search___Empty.html`  (route: `/search-empty`)
- **Chat & Data Components** → `stitch-source/Chat___Data_Components.html`  (route: `/chat-data-components`)
- **Search / Query Entered (Audited)** → `stitch-source/Search___Query_Entered__Audited_.html`  (route: `/search-query-entered-audited-`)
- **Settings / Accessibility & UI (Audited)** → `stitch-source/Settings___Accessibility___UI__Audited_.html`  (route: `/settings-accessibility-ui-audited-`)
- **Matrix Login Modal / Default** → `stitch-source/Matrix_Login_Modal___Default.html`  (route: `/matrix-login-modal-default`)
- **Translation / Failed (Audited)** → `stitch-source/Translation___Failed__Audited_.html`  (route: `/translation-failed-audited-`)
- **Compare / Side By Side (Audited) v4** → `stitch-source/Compare___Side_By_Side__Audited__v4.html`  (route: `/compare-side-by-side-audited-v4`)
- **Chat / Empty - Logged In** → `stitch-source/Chat___Empty_-_Logged_In.html`  (route: `/chat-empty-logged-in`)
- **Settings / Profile & Security (Audited) v2** → `stitch-source/Settings___Profile___Security__Audited__v2.html`  (route: `/settings-profile-security-audited-v2`)
- **Search / No Results** → `stitch-source/Search___No_Results.html`  (route: `/search-no-results`)
- **Mobile / Matrix Login Modal** → `stitch-source/Mobile___Matrix_Login_Modal.html`  (route: `/mobile-matrix-login-modal`)
- **Exchange / Create Room** → `stitch-source/Exchange___Create_Room.html`  (route: `/exchange-create-room`)
- **00 Cover + Traceability** → `stitch-source/00_Cover___Traceability.html`  (route: `/00-cover-traceability`)
- **Settings / Compliance & Governance** → `stitch-source/Settings___Compliance___Governance.html`  (route: `/settings-compliance-governance`)
- **Mobile / Matrix Login Modal (Audited)** → `stitch-source/Mobile___Matrix_Login_Modal__Audited_.html`  (route: `/mobile-matrix-login-modal-audited-`)
- **Mobile / Compare Tabs (Audited)** → `stitch-source/Mobile___Compare_Tabs__Audited_.html`  (route: `/mobile-compare-tabs-audited-`)
- **Settings / Data Mapping** → `stitch-source/Settings___Data_Mapping.html`  (route: `/settings-data-mapping`)
- **Upload / Uploading (Audited) v2** → `stitch-source/Upload___Uploading__Audited__v2.html`  (route: `/upload-uploading-audited-v2`)

---

Generated: 2026-07-02T17:38:49.423Z
Output: via `holystitch` MCP server (deterministic, no AI tokens)
Framework: **nextjs** | Language: **typescript** | Screens: **88**

---

## Site Structure

| Route | File | Root Components | Source HTML |
|-------|------|-----------------|-------------|
| / | `app/page.tsx` | TopNavBar, SideNavBarHiddenOnSmallVisibleOnMD, MainContent, BottomNavBarVisibleOnMobile | `stitch-source/10_Design_Tokens.html` |
| /compare-side-by-side-audited-v3 | `app/compare-side-by-side-audited-v3/page.tsx` | SideNavBarAnchor, MainCanvas | `stitch-source/Compare___Side_By_Side__Audited__v3.html` |
| /upload-uploading | `app/upload-uploading/page.tsx` | SideNavBarAnchorUploadUploading, MainContentArea | `stitch-source/Upload___Uploading.html` |
| /compare-source-only | `app/compare-source-only/page.tsx` | SideNavBarAnchorCompareSourceOnly, TopNavBarAnchorCompareSourceOnly, MainContentCompareSourceOnly | `stitch-source/Compare___Source_Only.html` |
| /chat-empty-logged-out | `app/chat-empty-logged-out/page.tsx` | TopNavBarChatEmptyLoggedOut, SideNavBar, MainContentCanvas | `stitch-source/Chat___Empty_-_Logged_Out.html` |
| /mobile-chat-with-response | `app/mobile-chat-with-response/page.tsx` | TopAppBar, MainContentCanvasMobileChatWithResponse, ChatInputAreaTaskFocused, BottomNavBar | `stitch-source/Mobile___Chat_With_Response.html` |
| /matrix-login-modal-evidenceeu-account | `app/matrix-login-modal-evidenceeu-account/page.tsx` | TopNavigationShellSuppressed, LoginContainer, DecorativeInfoCardsBentoStyleBackgroundContext, GlobalFooter | `stitch-source/Matrix_Login_Modal___EvidenceEU_Account.html` |
| /translation-complete-de-to-en | `app/translation-complete-de-to-en/page.tsx` | SideNavBarAuthority, TopNavBarAuthority, ContentCanvas | `stitch-source/Translation___Complete_DE_to_EN.html` |
| /upload-uploading-audited- | `app/upload-uploading-audited-/page.tsx` | SideNavBarAnchorUploadUploadingAudited, MainContentArea | `stitch-source/Upload___Uploading__Audited_.html` |
| /mobile-upload-idle | `app/mobile-upload-idle/page.tsx` | TopAppBarMobileUploadIdle, WelcomeHeader, LargeTapToUploadArea, RecentUploadsSection, StatusCard, BottomNavBar | `stitch-source/Mobile___Upload_Idle.html` |
| /mobile-upload-complete | `app/mobile-upload-complete/page.tsx` | TopAppBarMobileUploadComplete, MainContentCanvasMobileUploadComplete, BottomNavBar, SuccessAnimationSubtleBackgroundEffect | `stitch-source/Mobile___Upload_Complete.html` |
| /exchange-send-document | `app/exchange-send-document/page.tsx` | SidebarNavigation, MainContentAreaExchangeSendDocument, BottomNavBarMobileOnly | `stitch-source/Exchange___Send_Document.html` |
| /compare-side-by-side | `app/compare-side-by-side/page.tsx` | SideNavBarAnchor, MainCanvas | `stitch-source/Compare___Side_By_Side.html` |
| /upload-complete | `app/upload-complete/page.tsx` | SideNavBarAnchorUploadComplete, TopNavBarAnchorUploadComplete, MainContentAreaUploadComplete | `stitch-source/Upload___Complete.html` |
| /search-streaming-first-result | `app/search-streaming-first-result/page.tsx` | TopNavBarJSONAnchor, SideNavBarJSONAnchor, MainContentCanvasSearchStreamingFirstResult, MobileBottomNavigationJSONAnchorLogic | `stitch-source/Search___Streaming_First_Result.html` |
| /translation-complete-en-to-fr | `app/translation-complete-en-to-fr/page.tsx` | TopNavBarShell, SideNavBarShell, MainContentAreaTranslationCompleteENToFR | `stitch-source/Translation___Complete_EN_to_FR.html` |
| /mobile-translation-viewer-tabs | `app/mobile-translation-viewer-tabs/page.tsx` | TopAppBarMobileTranslationViewerTabs, MainContentMobileTranslationViewerTabs, BottomNavBar | `stitch-source/Mobile___Translation_Viewer_Tabs.html` |
| /mobile-chat-empty | `app/mobile-chat-empty/page.tsx` | TopAppBarMobileChatEmpty, MainContentCanvasMobileChatEmpty, FloatingChatInputWrapper, BottomNavBar | `stitch-source/Mobile___Chat_Empty.html` |
| /search-streaming-first-result-audited- | `app/search-streaming-first-result-audited-/page.tsx` | TopNavBarSearchStreamingFirstResultAudited, SideNavBarSearchStreamingFirstResultAudited, MainContentCanvasSearchStreamingFirstResultAudited, MobileBottomNavigation | `stitch-source/Search___Streaming_First_Result__Audited_.html` |
| /translation-complete-de-to-en-audited- | `app/translation-complete-de-to-en-audited-/page.tsx` | SideNavBarAuthority, TopNavBarAuthority, ContentCanvas | `stitch-source/Translation___Complete_DE_to_EN__Audited_.html` |
| /translation-translating | `app/translation-translating/page.tsx` | TopNavigationBarSharedComponent, SideNavigationBarSharedComponent, MainContentAreaTranslationTranslating | `stitch-source/Translation___Translating.html` |
| /compare-source-only | `app/compare-source-only/page.tsx` | TopNavBarCompareSourceOnly, SideNavBarCompareSourceOnly, MainWorkspace, MobileNavigationBarHiddenOnDesktop | `stitch-source/Compare___Source_Only.html` |
| /settings-profile-security | `app/settings-profile-security/page.tsx` | TopNavBarShellSettingsProfileSecurity, SideNavBarShellSettingsProfileSecurity, MainCanvasSettingsProfileSecurity, ContextualFooterHelpLinkOnly | `stitch-source/Settings___Profile___Security.html` |
| /mobile-compare-tabs-audited-v3 | `app/mobile-compare-tabs-audited-v3/page.tsx` | TopAppBarMobileCompareTabsAuditedV3, StickyStatsPanel, TabbedNavigationMobileCompareTabsAuditedV3, DiffContentArea, BottomNavBar | `stitch-source/Mobile___Compare_Tabs__Audited__v3.html` |
| /mobile-compare-tabs-audited-v2 | `app/mobile-compare-tabs-audited-v2/page.tsx` | TopAppBarMobileCompareTabsAuditedV2, StickyStatsPanel, TabbedNavigationMobileCompareTabsAuditedV2, DiffContentArea, BottomNavBar | `stitch-source/Mobile___Compare_Tabs__Audited__v2.html` |
| /search-results-complete-audited- | `app/search-results-complete-audited-/page.tsx` | TopNavBarSearchResultsCompleteAudited, SideNavBarSearchResultsCompleteAudited, MainContentAreaSearchResultsCompleteAudited, RightSidePanel, MobileBottomNavBar | `stitch-source/Search___Results_Complete__Audited_.html` |
| /chat-with-response | `app/chat-with-response/page.tsx` | SideNavBarLegalWorkspace, MainContentAreaChatWithResponse, BottomNavBarMobileOnly | `stitch-source/Chat___With_Response.html` |
| /translation-translating-audited- | `app/translation-translating-audited-/page.tsx` | TopNavigationBarSharedComponent, SideNavigationBarSharedComponent, MainContentAreaTranslationTranslatingAudited | `stitch-source/Translation___Translating__Audited_.html` |
| /compare-inline-diff-audited- | `app/compare-inline-diff-audited-/page.tsx` | TopNavBarCompareInlineDiffAudited, SideNavBarCompareInlineDiffAudited, MainContentAreaCompareInlineDiffAudited, FloatingAction | `stitch-source/Compare___Inline_Diff__Audited_.html` |
| /upload-idle-audited- | `app/upload-idle-audited-/page.tsx` | SideNavBarShellComponent, TopNavBarShellComponent, MainContentAreaUploadIdleAudited | `stitch-source/Upload___Idle__Audited_.html` |
| /search-error | `app/search-error/page.tsx` | TopNavBarSearchError, SideNavBarSearchError, MainContentAreaSearchError | `stitch-source/Search___Error.html` |
| /matrix-login-modal-homeserver-entry | `app/matrix-login-modal-homeserver-entry/page.tsx` | MainContentCanvasMatrixLoginModalHomeserverEntry, Footer | `stitch-source/Matrix_Login_Modal___Homeserver_Entry.html` |
| /settings-profile-security-audited- | `app/settings-profile-security-audited-/page.tsx` | TopNavBarShellSettingsProfileSecurityAudited, SideNavBarShellSettingsProfileSecurityAudited, MainCanvasSettingsProfileSecurityAudited, ContextualFooterHelpLinkOnly | `stitch-source/Settings___Profile___Security__Audited_.html` |
| /upload-idle | `app/upload-idle/page.tsx` | SideNavBarShellComponent, TopNavBarShellComponent, MainContentAreaUploadIdle | `stitch-source/Upload___Idle.html` |
| /upload-processing-ocr-audited- | `app/upload-processing-ocr-audited-/page.tsx` | SideNavBarAuthoritySource, MainContentAreaUploadProcessingOCRAudited | `stitch-source/Upload___Processing_OCR__Audited_.html` |
| /mobile-translation-viewer-tabs-audited-v2 | `app/mobile-translation-viewer-tabs-audited-v2/page.tsx` | TopAppBarMobileTranslationViewerTabsAuditedV2, MainContentMobileTranslationViewerTabsAuditedV2, BottomNavBar | `stitch-source/Mobile___Translation_Viewer_Tabs__Audited__v2.html` |
| /upload-idle-audited-v2 | `app/upload-idle-audited-v2/page.tsx` | SideNavBarShellComponent, TopNavBarShellComponent, MainContentAreaUploadIdleAuditedV2 | `stitch-source/Upload___Idle__Audited__v2.html` |
| /upload-dragover | `app/upload-dragover/page.tsx` | SideNavBarUploadDragover, MainContentAreaUploadDragover | `stitch-source/Upload___Dragover.html` |
| /upload-dragover-audited-v2 | `app/upload-dragover-audited-v2/page.tsx` | SideNavBarUploadDragoverAuditedV2, MainContentAreaUploadDragoverAuditedV2 | `stitch-source/Upload___Dragover__Audited__v2.html` |
| /chat-document-upload-inline | `app/chat-document-upload-inline/page.tsx` | PredictedComponent, MainContentCanvasChatDocumentUploadInline | `stitch-source/Chat___Document_Upload_Inline.html` |
| /matrix-login-modal-audited-state | `app/matrix-login-modal-audited-state/page.tsx` | BlurredBackgroundWorkspaceContent, LoginModalOverlay | `stitch-source/Matrix_Login_Modal___Audited_State.html` |
| /compare-modified-block-expanded | `app/compare-modified-block-expanded/page.tsx` | SideNavBarSharedComponent, TopNavBarSharedComponent, MainContentAreaCompareModifiedBlockExpanded, FloatingChatMiniContextUserMicroInteraction | `stitch-source/Compare___Modified_Block_Expanded.html` |
| /upload-dragover-audited- | `app/upload-dragover-audited-/page.tsx` | SideNavBarUploadDragoverAudited, MainContentAreaUploadDragoverAudited | `stitch-source/Upload___Dragover__Audited_.html` |
| /settings-compliance-governance-audited- | `app/settings-compliance-governance-audited-/page.tsx` | TopNavBarShellSettingsComplianceGovernanceAudited, SideNavBarShellSettingsComplianceGovernanceAudited, MainCanvasSettingsComplianceGovernanceAudited | `stitch-source/Settings___Compliance___Governance__Audited_.html` |
| /upload-error-audited-v2 | `app/upload-error-audited-v2/page.tsx` | SideNavBarAnchorUploadErrorAuditedV2, TopNavBarAnchorUploadErrorAuditedV2, MainContentAreaUploadErrorAuditedV2 | `stitch-source/Upload___Error__Audited__v2.html` |
| /upload-file-selected | `app/upload-file-selected/page.tsx` | SideNavBarSharedComponentUploadFileSelected, MainContentCanvasUploadFileSelected | `stitch-source/Upload___File_Selected.html` |
| /matrix-login-modal-audited-state-v2 | `app/matrix-login-modal-audited-state-v2/page.tsx` | BlurredBackgroundWorkspaceContent, LoginModalOverlay | `stitch-source/Matrix_Login_Modal___Audited_State_v2.html` |
| /search-query-entered | `app/search-query-entered/page.tsx` | SideNavBarSearchQueryEntered, TopNavBarSearchQueryEntered, MainContentSearchQueryEntered, BottomNavigation | `stitch-source/Search___Query_Entered.html` |
| /mobile-matrix-login-modal-audited-v2 | `app/mobile-matrix-login-modal-audited-v2/page.tsx` | BackgroundContentMockWorkspace, MatrixLoginModalOverlay | `stitch-source/Mobile___Matrix_Login_Modal__Audited__v2.html` |
| /matrix-login-modal-gdpr-consent-missing | `app/matrix-login-modal-gdpr-consent-missing/page.tsx` | TopAppBarSuppression, GlobalFooterMatrixLoginModalGDPRConsentMissing | `stitch-source/Matrix_Login_Modal___GDPR_Consent_Missing.html` |
| /upload-error-audited- | `app/upload-error-audited-/page.tsx` | SideNavBarAnchorUploadErrorAudited, TopNavBarAnchorUploadErrorAudited, MainContentAreaUploadErrorAudited | `stitch-source/Upload___Error__Audited_.html` |
| /compare-side-by-side | `app/compare-side-by-side/page.tsx` | SideNavBarAnchorCompareSideBySide, TopNavBarAnchorCompareSideBySide, MainContentCanvasCompareSideBySide | `stitch-source/Compare___Side_By_Side.html` |
| /matrix-login-modal-redirect-back | `app/matrix-login-modal-redirect-back/page.tsx` | SubtleBackgroundShaderAnimation, ContextSpecificFooterSimplifiedPerShellRules, SecurityInformationCardFloatingAsymmetricLayout | `stitch-source/Matrix_Login_Modal___Redirect_Back.html` |
| /mobile-compare-tabs | `app/mobile-compare-tabs/page.tsx` | TopAppBarMobileCompareTabs, StickyStatsPanel, TabbedNavigationMobileCompareTabs, DiffContentArea, BottomNavBar | `stitch-source/Mobile___Compare_Tabs.html` |
| /upload-processing-ocr-audited-v2 | `app/upload-processing-ocr-audited-v2/page.tsx` | SideNavBarAuthoritySource, MainContentAreaUploadProcessingOCRAuditedV2 | `stitch-source/Upload___Processing_OCR__Audited__v2.html` |
| /compare-side-by-side-audited-v2 | `app/compare-side-by-side-audited-v2/page.tsx` | SideNavBarAnchor, MainCanvas | `stitch-source/Compare___Side_By_Side__Audited__v2.html` |
| /settings-data-mapping-audited- | `app/settings-data-mapping-audited-/page.tsx` | TopNavBarSettingsDataMappingAudited, SideNavBarSettingsDataMappingAudited, MainContentSettingsDataMappingAudited | `stitch-source/Settings___Data_Mapping__Audited_.html` |
| /compare-inline-diff | `app/compare-inline-diff/page.tsx` | TopNavBarCompareInlineDiff, SideNavBarCompareInlineDiff, MainContentAreaCompareInlineDiff, FloatingAction | `stitch-source/Compare___Inline_Diff.html` |
| /01-current-ui-reference | `app/01-current-ui-reference/page.tsx` | SidebarNavigation01CurrentUIReference, MainContentArea01CurrentUIReference | `stitch-source/01_Current_UI_Reference.html` |
| /translation-ready-to-translate-audited- | `app/translation-ready-to-translate-audited-/page.tsx` | TopNavBarTranslationReadyToTranslateAudited, SideNavBarTranslationReadyToTranslateAudited, MainContentCanvasTranslationReadyToTranslateAudited, FooterMetaInfo | `stitch-source/Translation___Ready_To_Translate__Audited_.html` |
| /settings-accessibility-ui | `app/settings-accessibility-ui/page.tsx` | SidebarNavigationSettingsAccessibilityUI, MainContentCanvasSettingsAccessibilityUI, VisualIdentityBackgroundElement | `stitch-source/Settings___Accessibility___UI.html` |
| /translation-truncated-warning-audited- | `app/translation-truncated-warning-audited-/page.tsx` | SideNavBarTranslationTruncatedWarningAudited, MainContentAreaTranslationTruncatedWarningAudited | `stitch-source/Translation___Truncated_Warning__Audited_.html` |
| /compare-inline-diff-audited-v2 | `app/compare-inline-diff-audited-v2/page.tsx` | TopNavBarCompareInlineDiffAuditedV2, SideNavBarCompareInlineDiffAuditedV2, MainContentAreaCompareInlineDiffAuditedV2, FloatingAction | `stitch-source/Compare___Inline_Diff__Audited__v2.html` |
| /core-components | `app/core-components/page.tsx` | TopNavBarCoreComponents, SideNavBarCoreComponents, MainCanvasCoreComponents, BottomNavBarMobileOnly | `stitch-source/Core_Components.html` |
| /translation-ready-to-translate | `app/translation-ready-to-translate/page.tsx` | TopNavBarTranslationReadyToTranslate, SideNavBarTranslationReadyToTranslate, MainContentCanvasTranslationReadyToTranslate, FooterMetaInfo | `stitch-source/Translation___Ready_To_Translate.html` |
| /mobile-search-results | `app/mobile-search-results/page.tsx` | TopAppBarMobileSearchResults, MainContentCanvasMobileSearchResults, BottomNavBar | `stitch-source/Mobile___Search_Results.html` |
| /upload-processing-ocr | `app/upload-processing-ocr/page.tsx` | SideNavBarAuthoritySource, MainContentAreaUploadProcessingOCR | `stitch-source/Upload___Processing_OCR.html` |
| /search-results-complete | `app/search-results-complete/page.tsx` | TopNavBarSearchResultsComplete, SideNavBarHiddenOnMobile, MainContentAreaSearchResultsComplete, RightSidePanelContextInfo, MobileBottomNavBar | `stitch-source/Search___Results_Complete.html` |
| /translation-failed | `app/translation-failed/page.tsx` | SideNavBarTranslationFailed, MainContentAreaTranslationFailed | `stitch-source/Translation___Failed.html` |
| /translation-truncated-warning | `app/translation-truncated-warning/page.tsx` | SideNavBarTranslationTruncatedWarning, MainContentAreaTranslationTruncatedWarning | `stitch-source/Translation___Truncated_Warning.html` |
| /search-empty | `app/search-empty/page.tsx` | SideNavigationBar, MainContentCanvasSearchEmpty | `stitch-source/Search___Empty.html` |
| /chat-data-components | `app/chat-data-components/page.tsx` | SidebarNavigationShell, MainContentCanvasChatDataComponents, ModalMatrixLoginOverlayHidden, BackgroundDecorationAtmosphericShader | `stitch-source/Chat___Data_Components.html` |
| /search-query-entered-audited- | `app/search-query-entered-audited-/page.tsx` | SideNavBarSearchQueryEnteredAudited, TopNavBarSearchQueryEnteredAudited, MainContentSearchQueryEnteredAudited, BottomNavigation | `stitch-source/Search___Query_Entered__Audited_.html` |
| /settings-accessibility-ui-audited- | `app/settings-accessibility-ui-audited-/page.tsx` | SidebarNavigationSettingsAccessibilityUIAudited, MainContentCanvasSettingsAccessibilityUIAudited, VisualIdentityBackgroundElement | `stitch-source/Settings___Accessibility___UI__Audited_.html` |
| /matrix-login-modal-default | `app/matrix-login-modal-default/page.tsx` | BlurredBackgroundWorkspaceContent, LoginModalOverlayMatrixLoginModalDefault | `stitch-source/Matrix_Login_Modal___Default.html` |
| /translation-failed-audited- | `app/translation-failed-audited-/page.tsx` | SideNavBarTranslationFailedAudited, MainContentAreaTranslationFailedAudited | `stitch-source/Translation___Failed__Audited_.html` |
| /compare-side-by-side-audited-v4 | `app/compare-side-by-side-audited-v4/page.tsx` | SideNavBarAnchor, MainCanvas | `stitch-source/Compare___Side_By_Side__Audited__v4.html` |
| /chat-empty-logged-in | `app/chat-empty-logged-in/page.tsx` | SideNavBarShellChatEmptyLoggedIn, MainContentAreaChatEmptyLoggedIn, BottomNavBarMobileOnly | `stitch-source/Chat___Empty_-_Logged_In.html` |
| /settings-profile-security-audited-v2 | `app/settings-profile-security-audited-v2/page.tsx` | TopNavBarShellSettingsProfileSecurityAuditedV2, SideNavBarShellSettingsProfileSecurityAuditedV2, MainCanvasSettingsProfileSecurityAuditedV2, ContextualFooterHelpLinkOnly | `stitch-source/Settings___Profile___Security__Audited__v2.html` |
| /search-no-results | `app/search-no-results/page.tsx` | TopNavBarSearchNoResults, SideNavBarHiddenOnSmallScreens, MainContentCanvasSearchNoResults, BottomNavBarVisibleOnlyOnMobile | `stitch-source/Search___No_Results.html` |
| /mobile-matrix-login-modal | `app/mobile-matrix-login-modal/page.tsx` | BackgroundContentMockWorkspace, MatrixLoginModalOverlay | `stitch-source/Mobile___Matrix_Login_Modal.html` |
| /exchange-create-room | `app/exchange-create-room/page.tsx` | MainWorkspaceBackgroundDocumentViewerContext, BottomNavBarPredicted | `stitch-source/Exchange___Create_Room.html` |
| /00-cover-traceability | `app/00-cover-traceability/page.tsx` | TopNavigationBarSharedComponentReference, HeroSection, VisualTraceabilitySection, ArchitecturalBoardDetails | `stitch-source/00_Cover___Traceability.html` |
| /settings-compliance-governance | `app/settings-compliance-governance/page.tsx` | TopNavBarShellSettingsComplianceGovernance, SideNavBarShellSettingsComplianceGovernance, MainCanvasSettingsComplianceGovernance | `stitch-source/Settings___Compliance___Governance.html` |
| /mobile-matrix-login-modal-audited- | `app/mobile-matrix-login-modal-audited-/page.tsx` | BackgroundContentMockWorkspace, MatrixLoginModalOverlay | `stitch-source/Mobile___Matrix_Login_Modal__Audited_.html` |
| /mobile-compare-tabs-audited- | `app/mobile-compare-tabs-audited-/page.tsx` | TopAppBarMobileCompareTabsAudited, StickyStatsPanel, TabbedNavigationMobileCompareTabsAudited, DiffContentArea, BottomNavBar | `stitch-source/Mobile___Compare_Tabs__Audited_.html` |
| /settings-data-mapping | `app/settings-data-mapping/page.tsx` | TopNavBarSettingsDataMapping, SideNavBarSettingsDataMapping, MainContentSettingsDataMapping | `stitch-source/Settings___Data_Mapping.html` |
| /upload-uploading-audited-v2 | `app/upload-uploading-audited-v2/page.tsx` | SideNavBarAnchorUploadUploadingAuditedV2, MainContentArea | `stitch-source/Upload___Uploading__Audited__v2.html` |

## Shared Components (appear on multiple pages)

These are written **once** and imported by every page that uses them.
Changes here affect all pages:

- `components/TopNavBar.tsx`
- `components/MainContent.tsx`
- `components/Section1.tsx`
- `components/Section2.tsx`
- `components/Section3.tsx`
- `components/Section4.tsx`
- `components/Section5.tsx`
- `components/SideNavBarAnchor.tsx`
- `components/MainCanvas.tsx`
- `components/TopNavBarAnchor.tsx`
- `components/SyncScrollIndicator.tsx`
- `components/ToolInfoHeader.tsx`
- `components/HeaderToggles.tsx`
- `components/StatisticsHeader.tsx`
- `components/SideBySideCanvas.tsx`
- `components/LeftPanel.tsx`
- `components/RightPanel.tsx`
- `components/FooterInteractionBar.tsx`
- `components/MainContentArea.tsx`
- `components/BadgesHeader.tsx`
- `components/Breadcrumb.tsx`
- `components/UploadSectionBentoStyleFocus.tsx`
- `components/FileUploadCard.tsx`
- `components/IconAndVisual.tsx`
- `components/Metadata.tsx`
- `components/ProgressBarIndeterminateAsRequested.tsx`
- `components/InformationalCardsContextual.tsx`
- `components/BentoGridLayout.tsx`
- `components/SideNavBar.tsx`
- `components/MainContentCanvas.tsx`
- `components/TopAppBar.tsx`
- `components/BottomNavBar.tsx`
- `components/ModalHeader.tsx`
- `components/FooterLinks.tsx`
- `components/GlobalFooter.tsx`
- `components/SideNavBarAuthority.tsx`
- `components/TopNavBarAuthority.tsx`
- `components/ContentCanvas.tsx`
- `components/SuccessToastStatusArea.tsx`
- `components/MainDualPanelViewer.tsx`
- `components/PageVisualIndicator.tsx`
- `components/SubtleBackgroundOverlayLogo.tsx`
- `components/FooterMeta.tsx`
- `components/SidebarNavigation.tsx`
- `components/Actions.tsx`
- `components/BottomNavBarMobileOnly.tsx`
- `components/ContextualBadges.tsx`
- `components/SuccessStatePanelBentoInspiredLayout.tsx`
- `components/BentoResultArea.tsx`
- `components/ResultCard1.tsx`
- `components/StreamingLoadingState.tsx`
- `components/TopNavBarShell.tsx`
- `components/SideNavBarShell.tsx`
- `components/StackedMetadataHeader.tsx`
- `components/TabbedNavigation.tsx`
- `components/TranslationViewCanvas.tsx`
- `components/EnglishTargetActive.tsx`
- `components/GermanSourceHidden.tsx`
- `components/TopNavigationBarSharedComponent.tsx`
- `components/SideNavigationBarSharedComponent.tsx`
- `components/BreadcrumbTaskInfo.tsx`
- `components/TranslationWorkspace.tsx`
- `components/LargeSpinnerStatus.tsx`
- `components/SkeletonLoaders.tsx`
- `components/FooterMetadata.tsx`
- `components/MainWorkspace.tsx`
- `components/MatrixE2EE.tsx`
- `components/ContextualFooterHelpLinkOnly.tsx`
- `components/StickyStatsPanel.tsx`
- `components/DiffContentArea.tsx`
- `components/ContextBlock.tsx`
- `components/InlineDiffBlock.tsx`
- `components/BentoCardStyle.tsx`
- `components/AnotherDiffExample.tsx`
- `components/SearchBoxAndStatus.tsx`
- `components/ResultsGrid.tsx`
- `components/ResultCard3.tsx`
- `components/Pagination.tsx`
- `components/MobileBottomNavBar.tsx`
- `components/ControlsHeader.tsx`
- `components/DiffCanvas.tsx`
- `components/MetaSection.tsx`
- `components/DocumentContentContainer.tsx`
- `components/DataTableIntegration.tsx`
- `components/FooterStatsLegend.tsx`
- `components/FloatingAction.tsx`
- `components/SideNavBarShellComponent.tsx`
- `components/TopNavBarShellComponent.tsx`
- `components/HeaderSection.tsx`
- `components/Badges.tsx`
- `components/LanguageSelectionColumn.tsx`
- `components/InfoCard.tsx`
- `components/MainUploadZoneColumn.tsx`
- `components/DragAndDropZone.tsx`
- `components/FormControlsButtons.tsx`
- `components/SecondaryDataVisualizationContextual.tsx`
- `components/Footer.tsx`
- `components/SideNavBarAuthoritySource.tsx`
- `components/TopNavBarAuthoritySource.tsx`
- `components/StatusBadgesHeader.tsx`
- `components/ProcessingCanvas.tsx`
- `components/MainCard.tsx`
- `components/CardHeader.tsx`
- `components/ProcessingVisualBody.tsx`
- `components/BackgroundMesh.tsx`
- `components/CircularSpinnerFileIcon.tsx`
- `components/InnerPulse.tsx`
- `components/FloatingDataBits.tsx`
- `components/TextFeedback.tsx`
- `components/ProgressBar.tsx`
- `components/CardFooter.tsx`
- `components/Sidebar.tsx`
- `components/MiniPreview.tsx`
- `components/DataPointsExtractedSoFar.tsx`
- `components/AlertBox.tsx`
- `components/DragOverCanvas.tsx`
- `components/StatusBadgesBar.tsx`
- `components/MainDropZone.tsx`
- `components/VisualGuidance.tsx`
- `components/FloatingInteractionIndicator.tsx`
- `components/BlurredBackgroundWorkspaceContent.tsx`
- `components/TopAppBarPlaceholderSuppressedNavInteractionAsPerTask.tsx`
- `components/MainDashboardViewDimmed.tsx`
- `components/SideNavBarPlaceholder.tsx`
- `components/DashboardContent.tsx`
- `components/MockBentoGridBackground.tsx`
- `components/LoginModalOverlay.tsx`
- `components/MatrixIdentityBrandingBackgroundAnimation.tsx`
- `components/AtmosphericShader.tsx`
- `components/ContentArea.tsx`
- `components/InformationBoxHighTrust.tsx`
- `components/ImagePlaceholder.tsx`
- `components/ActionButtons.tsx`
- `components/SecurityFooter.tsx`
- `components/SideNavBarSharedComponent.tsx`
- `components/TopNavBarSharedComponent.tsx`
- `components/Header.tsx`
- `components/WarningBannerConditional.tsx`
- `components/CentralContent.tsx`
- `components/SearchQueryContainer.tsx`
- `components/BentoGridResultsLoadingState.tsx`
- `components/PrimaryAnalysisCardLoading.tsx`
- `components/AbstractDecorativeElement.tsx`
- `components/SidePanel.tsx`
- `components/SourcesCard.tsx`
- `components/RelatedQueriesCard.tsx`
- `components/QuickActionCard.tsx`
- `components/LowerSection.tsx`
- `components/BottomNavigation.tsx`
- `components/BackgroundContentMockWorkspace.tsx`
- `components/MatrixLoginModalOverlay.tsx`
- `components/InputGroup.tsx`
- `components/BrandingHeader.tsx`
- `components/SimpleSVGRepresentationOfEUMapPins.tsx`
- `components/PinDublin.tsx`
- `components/PinFrankfurt.tsx`
- `components/PinParis.tsx`
- `components/StaticGraphicPlaceholder.tsx`
- `components/ToolbarArea.tsx`
- `components/TwoPanelDocumentViewer.tsx`
- `components/EmptyStatePlaceholderUI.tsx`
- `components/SkeletalStructure.tsx`
- `components/FooterMetaInfo.tsx`
- `components/LivePreviewPanel.tsx`
- `components/FooterComplianceInfo.tsx`
- `components/VisualIdentityBackgroundElement.tsx`
- `components/WarningBanner.tsx`
- `components/EditorView.tsx`
- `components/SourcePanelEN.tsx`
- `components/TruncationPoint.tsx`
- `components/TranslationPanelDE.tsx`
- `components/FooterStats.tsx`
- `components/ResultCard2.tsx`
- `components/ContextBar.tsx`
- `components/TwoPanelWorkspace.tsx`
- `components/ErrorStateContent.tsx`
- `components/SecondaryStatusInfo.tsx`
- `components/BottomActionBar.tsx`


## ⚠️ Structural Warnings

Address these first:

- "SideNavBarAnchor" on "Upload / Uploading" differs from the shared version (similarity 44%) — created as "SideNavBarAnchorUploadUploading". Verify both against stitch-source/.
- "TopNavBarAnchor" on "Upload / Uploading" differs from the shared version (similarity 37%) — created as "TopNavBarAnchorUploadUploading". Verify both against stitch-source/.
- "MainCanvas" on "Upload / Uploading" differs from the shared version (similarity 9%) — created as "MainCanvasUploadUploading". Verify both against stitch-source/.
- "SideNavBarAnchor" on "Compare / Source Only" differs from the shared version (similarity 50%) — created as "SideNavBarAnchorCompareSourceOnly". Verify both against stitch-source/.
- "TopNavBarAnchor" on "Compare / Source Only" differs from the shared version (similarity 31%) — created as "TopNavBarAnchorCompareSourceOnly". Verify both against stitch-source/.
- "MainContent" on "Compare / Source Only" differs from the shared version (similarity 4%) — created as "MainContentCompareSourceOnly". Verify both against stitch-source/.
- "TopNavBar" on "Chat / Empty - Logged Out" differs from the shared version (similarity 33%) — created as "TopNavBarChatEmptyLoggedOut". Verify both against stitch-source/.
- "MainContentCanvas" on "Mobile / Chat With Response" differs from the shared version (similarity 13%) — created as "MainContentCanvasMobileChatWithResponse". Verify both against stitch-source/.
- "LeftPanel" on "Translation / Complete DE to EN" differs from the shared version (similarity 14%) — created as "LeftPanelTranslationCompleteDEToEN". Verify both against stitch-source/.
- "RightPanel" on "Translation / Complete DE to EN" differs from the shared version (similarity 18%) — created as "RightPanelTranslationCompleteDEToEN". Verify both against stitch-source/.
- "SideNavBarAnchor" on "Upload / Uploading (Audited)" differs from the shared version (similarity 44%) — created as "SideNavBarAnchorUploadUploadingAudited". Verify both against stitch-source/.
- "TopNavBarAnchor" on "Upload / Uploading (Audited)" differs from the shared version (similarity 37%) — created as "TopNavBarAnchorUploadUploadingAudited". Verify both against stitch-source/.
- "MainCanvas" on "Upload / Uploading (Audited)" differs from the shared version (similarity 9%) — created as "MainCanvasUploadUploadingAudited". Verify both against stitch-source/.
- "ProgressBarIndeterminateAsRequested" on "Upload / Uploading (Audited)" differs from the shared version (similarity 48%) — created as "ProgressBarIndeterminateAsRequestedUploadUploadingAudited". Verify both against stitch-source/.
- "TopAppBar" on "Mobile / Upload Idle" differs from the shared version (similarity 61%) — created as "TopAppBarMobileUploadIdle". Verify both against stitch-source/.
- "TopAppBar" on "Mobile / Upload Complete" differs from the shared version (similarity 56%) — created as "TopAppBarMobileUploadComplete". Verify both against stitch-source/.
- "MainContentCanvas" on "Mobile / Upload Complete" differs from the shared version (similarity 9%) — created as "MainContentCanvasMobileUploadComplete". Verify both against stitch-source/.
- "MainContentArea" on "Exchange / Send Document" differs from the shared version (similarity 24%) — created as "MainContentAreaExchangeSendDocument". Verify both against stitch-source/.
- "TopNavBar" on "Exchange / Send Document" differs from the shared version (similarity 59%) — created as "TopNavBarExchangeSendDocument". Verify both against stitch-source/.
- "TopNavBarAnchor" on "Compare / Side By Side" differs from the shared version (similarity 62%) — created as "TopNavBarAnchorCompareSideBySide". Verify both against stitch-source/.
- "LeftPanel" on "Compare / Side By Side" differs from the shared version (similarity 61%) — created as "LeftPanelCompareSideBySide". Verify both against stitch-source/.
- "RightPanel" on "Compare / Side By Side" differs from the shared version (similarity 67%) — created as "RightPanelCompareSideBySide". Verify both against stitch-source/.
- "SideNavBarAnchor" on "Upload / Complete" differs from the shared version (similarity 51%) — created as "SideNavBarAnchorUploadComplete". Verify both against stitch-source/.
- "TopNavBarAnchor" on "Upload / Complete" differs from the shared version (similarity 36%) — created as "TopNavBarAnchorUploadComplete". Verify both against stitch-source/.
- "MainContentArea" on "Upload / Complete" differs from the shared version (similarity 11%) — created as "MainContentAreaUploadComplete". Verify both against stitch-source/.
- "MainContentCanvas" on "Search / Streaming First Result" differs from the shared version (similarity 12%) — created as "MainContentCanvasSearchStreamingFirstResult". Verify both against stitch-source/.
- "MainContentArea" on "Translation / Complete EN to FR" differs from the shared version (similarity 13%) — created as "MainContentAreaTranslationCompleteENToFR". Verify both against stitch-source/.
- "LeftPanel" on "Translation / Complete EN to FR" differs from the shared version (similarity 14%) — created as "LeftPanelTranslationCompleteENToFR". Verify both against stitch-source/.
- "RightPanel" on "Translation / Complete EN to FR" differs from the shared version (similarity 12%) — created as "RightPanelTranslationCompleteENToFR". Verify both against stitch-source/.
- "TopAppBar" on "Mobile / Translation Viewer Tabs" differs from the shared version (similarity 56%) — created as "TopAppBarMobileTranslationViewerTabs". Verify both against stitch-source/.
- "MainContent" on "Mobile / Translation Viewer Tabs" differs from the shared version (similarity 6%) — created as "MainContentMobileTranslationViewerTabs". Verify both against stitch-source/.
- "TopAppBar" on "Mobile / Chat Empty" differs from the shared version (similarity 54%) — created as "TopAppBarMobileChatEmpty". Verify both against stitch-source/.
- "MainContentCanvas" on "Mobile / Chat Empty" differs from the shared version (similarity 16%) — created as "MainContentCanvasMobileChatEmpty". Verify both against stitch-source/.
- Tailwind color conflict: "focus" is "#FFDD00" on an earlier screen but "#2563eb" on "Search / Streaming First Result (Audited)" — check tailwind.config.js
- "TopNavBar" on "Search / Streaming First Result (Audited)" differs from the shared version (similarity 44%) — created as "TopNavBarSearchStreamingFirstResultAudited". Verify both against stitch-source/.
- "SideNavBar" on "Search / Streaming First Result (Audited)" differs from the shared version (similarity 31%) — created as "SideNavBarSearchStreamingFirstResultAudited". Verify both against stitch-source/.
- "MainContentCanvas" on "Search / Streaming First Result (Audited)" differs from the shared version (similarity 12%) — created as "MainContentCanvasSearchStreamingFirstResultAudited". Verify both against stitch-source/.
- "ResultCard1" on "Search / Streaming First Result (Audited)" differs from the shared version (similarity 68%) — created as "ResultCard1SearchStreamingFirstResultAudited". Verify both against stitch-source/.
- "LeftPanel" on "Translation / Complete DE to EN (Audited)" differs from the shared version (similarity 14%) — created as "LeftPanelTranslationCompleteDEToENAudited". Verify both against stitch-source/.
- "RightPanel" on "Translation / Complete DE to EN (Audited)" differs from the shared version (similarity 18%) — created as "RightPanelTranslationCompleteDEToENAudited". Verify both against stitch-source/.
- "MainContentArea" on "Translation / Translating" differs from the shared version (similarity 29%) — created as "MainContentAreaTranslationTranslating". Verify both against stitch-source/.
- "LeftPanel" on "Translation / Translating" differs from the shared version (similarity 9%) — created as "LeftPanelTranslationTranslating". Verify both against stitch-source/.
- "RightPanel" on "Translation / Translating" differs from the shared version (similarity 12%) — created as "RightPanelTranslationTranslating". Verify both against stitch-source/.
- "TopNavBar" on "Compare / Source Only" differs from the shared version (similarity 38%) — created as "TopNavBarCompareSourceOnly". Verify both against stitch-source/.
- "SideNavBar" on "Compare / Source Only" differs from the shared version (similarity 30%) — created as "SideNavBarCompareSourceOnly". Verify both against stitch-source/.
- "TopNavBarShell" on "Settings / Profile & Security" differs from the shared version (similarity 28%) — created as "TopNavBarShellSettingsProfileSecurity". Verify both against stitch-source/.
- "SideNavBarShell" on "Settings / Profile & Security" differs from the shared version (similarity 22%) — created as "SideNavBarShellSettingsProfileSecurity". Verify both against stitch-source/.
- "MainCanvas" on "Settings / Profile & Security" differs from the shared version (similarity 8%) — created as "MainCanvasSettingsProfileSecurity". Verify both against stitch-source/.
- "Section1" on "Settings / Profile & Security" differs from the shared version (similarity 12%) — created as "Section1SettingsProfileSecurity". Verify both against stitch-source/.
- "Section2" on "Settings / Profile & Security" differs from the shared version (similarity 13%) — created as "Section2SettingsProfileSecurity". Verify both against stitch-source/.
- "Section3" on "Settings / Profile & Security" differs from the shared version (similarity 15%) — created as "Section3SettingsProfileSecurity". Verify both against stitch-source/.
- "TopAppBar" on "Mobile / Compare Tabs (Audited) v3" differs from the shared version (similarity 61%) — created as "TopAppBarMobileCompareTabsAuditedV3". Verify both against stitch-source/.
- "TabbedNavigation" on "Mobile / Compare Tabs (Audited) v3" differs from the shared version (similarity 20%) — created as "TabbedNavigationMobileCompareTabsAuditedV3". Verify both against stitch-source/.
- "TopAppBar" on "Mobile / Compare Tabs (Audited) v2" differs from the shared version (similarity 61%) — created as "TopAppBarMobileCompareTabsAuditedV2". Verify both against stitch-source/.
- "TabbedNavigation" on "Mobile / Compare Tabs (Audited) v2" differs from the shared version (similarity 22%) — created as "TabbedNavigationMobileCompareTabsAuditedV2". Verify both against stitch-source/.
- "TopNavBar" on "Search / Results Complete (Audited)" differs from the shared version (similarity 36%) — created as "TopNavBarSearchResultsCompleteAudited". Verify both against stitch-source/.
- "SideNavBar" on "Search / Results Complete (Audited)" differs from the shared version (similarity 28%) — created as "SideNavBarSearchResultsCompleteAudited". Verify both against stitch-source/.
- "MainContentArea" on "Search / Results Complete (Audited)" differs from the shared version (similarity 19%) — created as "MainContentAreaSearchResultsCompleteAudited". Verify both against stitch-source/.
- "MainContentArea" on "Chat / With Response" differs from the shared version (similarity 27%) — created as "MainContentAreaChatWithResponse". Verify both against stitch-source/.
- "TopAppBar" on "Chat / With Response" differs from the shared version (similarity 29%) — created as "TopAppBarChatWithResponse". Verify both against stitch-source/.
- "MainContentArea" on "Translation / Translating (Audited)" differs from the shared version (similarity 29%) — created as "MainContentAreaTranslationTranslatingAudited". Verify both against stitch-source/.
- "LeftPanel" on "Translation / Translating (Audited)" differs from the shared version (similarity 9%) — created as "LeftPanelTranslationTranslatingAudited". Verify both against stitch-source/.
- "RightPanel" on "Translation / Translating (Audited)" differs from the shared version (similarity 12%) — created as "RightPanelTranslationTranslatingAudited". Verify both against stitch-source/.
- "TopNavBar" on "Compare / Inline Diff (Audited)" differs from the shared version (similarity 29%) — created as "TopNavBarCompareInlineDiffAudited". Verify both against stitch-source/.
- "SideNavBar" on "Compare / Inline Diff (Audited)" differs from the shared version (similarity 22%) — created as "SideNavBarCompareInlineDiffAudited". Verify both against stitch-source/.
- "MainContentArea" on "Compare / Inline Diff (Audited)" differs from the shared version (similarity 36%) — created as "MainContentAreaCompareInlineDiffAudited". Verify both against stitch-source/.
- "MainContentArea" on "Upload / Idle (Audited)" differs from the shared version (similarity 11%) — created as "MainContentAreaUploadIdleAudited". Verify both against stitch-source/.
- "BentoGridLayout" on "Upload / Idle (Audited)" differs from the shared version (similarity 45%) — created as "BentoGridLayoutUploadIdleAudited". Verify both against stitch-source/.
- "TopNavBar" on "Search / Error" differs from the shared version (similarity 33%) — created as "TopNavBarSearchError". Verify both against stitch-source/.
- "SideNavBar" on "Search / Error" differs from the shared version (similarity 33%) — created as "SideNavBarSearchError". Verify both against stitch-source/.
- "MainContentArea" on "Search / Error" differs from the shared version (similarity 10%) — created as "MainContentAreaSearchError". Verify both against stitch-source/.
- "MainContentCanvas" on "Matrix Login Modal / Homeserver Entry" differs from the shared version (similarity 19%) — created as "MainContentCanvasMatrixLoginModalHomeserverEntry". Verify both against stitch-source/.
- "TopNavBarShell" on "Settings / Profile & Security (Audited)" differs from the shared version (similarity 27%) — created as "TopNavBarShellSettingsProfileSecurityAudited". Verify both against stitch-source/.
- "SideNavBarShell" on "Settings / Profile & Security (Audited)" differs from the shared version (similarity 22%) — created as "SideNavBarShellSettingsProfileSecurityAudited". Verify both against stitch-source/.
- "MainCanvas" on "Settings / Profile & Security (Audited)" differs from the shared version (similarity 8%) — created as "MainCanvasSettingsProfileSecurityAudited". Verify both against stitch-source/.
- "Section1" on "Settings / Profile & Security (Audited)" differs from the shared version (similarity 11%) — created as "Section1SettingsProfileSecurityAudited". Verify both against stitch-source/.
- "Section2" on "Settings / Profile & Security (Audited)" differs from the shared version (similarity 13%) — created as "Section2SettingsProfileSecurityAudited". Verify both against stitch-source/.
- "Section3" on "Settings / Profile & Security (Audited)" differs from the shared version (similarity 14%) — created as "Section3SettingsProfileSecurityAudited". Verify both against stitch-source/.
- "MainContentArea" on "Upload / Idle" differs from the shared version (similarity 11%) — created as "MainContentAreaUploadIdle". Verify both against stitch-source/.
- "BentoGridLayout" on "Upload / Idle" differs from the shared version (similarity 45%) — created as "BentoGridLayoutUploadIdle". Verify both against stitch-source/.
- "LanguageSelectionColumn" on "Upload / Idle" differs from the shared version (similarity 39%) — created as "LanguageSelectionColumnUploadIdle". Verify both against stitch-source/.
- "MainContentArea" on "Upload / Processing OCR (Audited)" differs from the shared version (similarity 45%) — created as "MainContentAreaUploadProcessingOCRAudited". Verify both against stitch-source/.
- "MainWorkspace" on "Upload / Processing OCR (Audited)" differs from the shared version (similarity 16%) — created as "MainWorkspaceUploadProcessingOCRAudited". Verify both against stitch-source/.
- "TopAppBar" on "Mobile / Translation Viewer Tabs (Audited) v2" differs from the shared version (similarity 42%) — created as "TopAppBarMobileTranslationViewerTabsAuditedV2". Verify both against stitch-source/.
- "MainContent" on "Mobile / Translation Viewer Tabs (Audited) v2" differs from the shared version (similarity 6%) — created as "MainContentMobileTranslationViewerTabsAuditedV2". Verify both against stitch-source/.
- "MainContentArea" on "Upload / Idle (Audited) v2" differs from the shared version (similarity 11%) — created as "MainContentAreaUploadIdleAuditedV2". Verify both against stitch-source/.
- "BentoGridLayout" on "Upload / Idle (Audited) v2" differs from the shared version (similarity 45%) — created as "BentoGridLayoutUploadIdleAuditedV2". Verify both against stitch-source/.
- "SideNavBar" on "Upload / Dragover" differs from the shared version (similarity 33%) — created as "SideNavBarUploadDragover". Verify both against stitch-source/.
- "MainContentArea" on "Upload / Dragover" differs from the shared version (similarity 42%) — created as "MainContentAreaUploadDragover". Verify both against stitch-source/.
- "TopNavBar" on "Upload / Dragover" differs from the shared version (similarity 25%) — created as "TopNavBarUploadDragover". Verify both against stitch-source/.
- "FooterMeta" on "Upload / Dragover" differs from the shared version (similarity 22%) — created as "FooterMetaUploadDragover". Verify both against stitch-source/.
- "SideNavBar" on "Upload / Dragover (Audited) v2" differs from the shared version (similarity 33%) — created as "SideNavBarUploadDragoverAuditedV2". Verify both against stitch-source/.
- "MainContentArea" on "Upload / Dragover (Audited) v2" differs from the shared version (similarity 42%) — created as "MainContentAreaUploadDragoverAuditedV2". Verify both against stitch-source/.
- "TopNavBar" on "Upload / Dragover (Audited) v2" differs from the shared version (similarity 25%) — created as "TopNavBarUploadDragoverAuditedV2". Verify both against stitch-source/.
- "FooterMeta" on "Upload / Dragover (Audited) v2" differs from the shared version (similarity 22%) — created as "FooterMetaUploadDragoverAuditedV2". Verify both against stitch-source/.
- "MainContentCanvas" on "Chat / Document Upload Inline" differs from the shared version (similarity 6%) — created as "MainContentCanvasChatDocumentUploadInline". Verify both against stitch-source/.
- "MainContentArea" on "Compare / Modified Block Expanded" differs from the shared version (similarity 29%) — created as "MainContentAreaCompareModifiedBlockExpanded". Verify both against stitch-source/.
- "BentoGridLayout" on "Compare / Modified Block Expanded" differs from the shared version (similarity 38%) — created as "BentoGridLayoutCompareModifiedBlockExpanded". Verify both against stitch-source/.
- "SideNavBar" on "Upload / Dragover (Audited)" differs from the shared version (similarity 33%) — created as "SideNavBarUploadDragoverAudited". Verify both against stitch-source/.
- "MainContentArea" on "Upload / Dragover (Audited)" differs from the shared version (similarity 42%) — created as "MainContentAreaUploadDragoverAudited". Verify both against stitch-source/.
- "TopNavBar" on "Upload / Dragover (Audited)" differs from the shared version (similarity 25%) — created as "TopNavBarUploadDragoverAudited". Verify both against stitch-source/.
- "FooterMeta" on "Upload / Dragover (Audited)" differs from the shared version (similarity 22%) — created as "FooterMetaUploadDragoverAudited". Verify both against stitch-source/.
- "TopNavBarShell" on "Settings / Compliance & Governance (Audited)" differs from the shared version (similarity 27%) — created as "TopNavBarShellSettingsComplianceGovernanceAudited". Verify both against stitch-source/.
- "SideNavBarShell" on "Settings / Compliance & Governance (Audited)" differs from the shared version (similarity 25%) — created as "SideNavBarShellSettingsComplianceGovernanceAudited". Verify both against stitch-source/.
- "MainCanvas" on "Settings / Compliance & Governance (Audited)" differs from the shared version (similarity 13%) — created as "MainCanvasSettingsComplianceGovernanceAudited". Verify both against stitch-source/.
- "HeaderSection" on "Settings / Compliance & Governance (Audited)" differs from the shared version (similarity 9%) — created as "HeaderSectionSettingsComplianceGovernanceAudited". Verify both against stitch-source/.
- "BentoGridLayout" on "Settings / Compliance & Governance (Audited)" differs from the shared version (similarity 42%) — created as "BentoGridLayoutSettingsComplianceGovernanceAudited". Verify both against stitch-source/.
- "Section1" on "Settings / Compliance & Governance (Audited)" differs from the shared version (similarity 17%) — created as "Section1SettingsComplianceGovernanceAudited". Verify both against stitch-source/.
- "Section2" on "Settings / Compliance & Governance (Audited)" differs from the shared version (similarity 12%) — created as "Section2SettingsComplianceGovernanceAudited". Verify both against stitch-source/.
- "Section3" on "Settings / Compliance & Governance (Audited)" differs from the shared version (similarity 18%) — created as "Section3SettingsComplianceGovernanceAudited". Verify both against stitch-source/.
- "SideNavBarAnchor" on "Upload / Error (Audited) v2" differs from the shared version (similarity 51%) — created as "SideNavBarAnchorUploadErrorAuditedV2". Verify both against stitch-source/.
- "TopNavBarAnchor" on "Upload / Error (Audited) v2" differs from the shared version (similarity 36%) — created as "TopNavBarAnchorUploadErrorAuditedV2". Verify both against stitch-source/.
- "MainContentArea" on "Upload / Error (Audited) v2" differs from the shared version (similarity 11%) — created as "MainContentAreaUploadErrorAuditedV2". Verify both against stitch-source/.
- "SuccessStatePanelBentoInspiredLayout" on "Upload / Error (Audited) v2" differs from the shared version (similarity 7%) — created as "SuccessStatePanelBentoInspiredLayoutUploadErrorAuditedV2". Verify both against stitch-source/.
- "SideNavBarSharedComponent" on "Upload / File Selected" differs from the shared version (similarity 36%) — created as "SideNavBarSharedComponentUploadFileSelected". Verify both against stitch-source/.
- "MainContentCanvas" on "Upload / File Selected" differs from the shared version (similarity 17%) — created as "MainContentCanvasUploadFileSelected". Verify both against stitch-source/.
- "TopNavBarSharedComponent" on "Upload / File Selected" differs from the shared version (similarity 25%) — created as "TopNavBarSharedComponentUploadFileSelected". Verify both against stitch-source/.
- "HeaderSection" on "Upload / File Selected" differs from the shared version (similarity 14%) — created as "HeaderSectionUploadFileSelected". Verify both against stitch-source/.
- "ActionButtons" on "Upload / File Selected" differs from the shared version (similarity 38%) — created as "ActionButtonsUploadFileSelected". Verify both against stitch-source/.
- "FooterMeta" on "Upload / File Selected" differs from the shared version (similarity 25%) — created as "FooterMetaUploadFileSelected". Verify both against stitch-source/.
- "ImagePlaceholder" on "Matrix Login Modal / Audited State v2" differs from the shared version (similarity 42%) — created as "ImagePlaceholderMatrixLoginModalAuditedStateV2". Verify both against stitch-source/.
- "SideNavBar" on "Search / Query Entered" differs from the shared version (similarity 29%) — created as "SideNavBarSearchQueryEntered". Verify both against stitch-source/.
- "TopNavBar" on "Search / Query Entered" differs from the shared version (similarity 18%) — created as "TopNavBarSearchQueryEntered". Verify both against stitch-source/.
- "MainContent" on "Search / Query Entered" differs from the shared version (similarity 10%) — created as "MainContentSearchQueryEntered". Verify both against stitch-source/.
- "TopAppBar" on "Mobile / Matrix Login Modal (Audited) v2" differs from the shared version (similarity 51%) — created as "TopAppBarMobileMatrixLoginModalAuditedV2". Verify both against stitch-source/.
- "Actions" on "Mobile / Matrix Login Modal (Audited) v2" differs from the shared version (similarity 32%) — created as "ActionsMobileMatrixLoginModalAuditedV2". Verify both against stitch-source/.
- "FooterMeta" on "Mobile / Matrix Login Modal (Audited) v2" differs from the shared version (similarity 13%) — created as "FooterMetaMobileMatrixLoginModalAuditedV2". Verify both against stitch-source/.
- "FooterLinks" on "Matrix Login Modal / GDPR Consent Missing" differs from the shared version (similarity 30%) — created as "FooterLinksMatrixLoginModalGDPRConsentMissing". Verify both against stitch-source/.
- "GlobalFooter" on "Matrix Login Modal / GDPR Consent Missing" differs from the shared version (similarity 36%) — created as "GlobalFooterMatrixLoginModalGDPRConsentMissing". Verify both against stitch-source/.
- "SideNavBarAnchor" on "Upload / Error (Audited)" differs from the shared version (similarity 51%) — created as "SideNavBarAnchorUploadErrorAudited". Verify both against stitch-source/.
- "TopNavBarAnchor" on "Upload / Error (Audited)" differs from the shared version (similarity 36%) — created as "TopNavBarAnchorUploadErrorAudited". Verify both against stitch-source/.
- "MainContentArea" on "Upload / Error (Audited)" differs from the shared version (similarity 11%) — created as "MainContentAreaUploadErrorAudited". Verify both against stitch-source/.
- "SuccessStatePanelBentoInspiredLayout" on "Upload / Error (Audited)" differs from the shared version (similarity 8%) — created as "SuccessStatePanelBentoInspiredLayoutUploadErrorAudited". Verify both against stitch-source/.
- "SideNavBarAnchor" on "Compare / Side By Side" differs from the shared version (similarity 47%) — created as "SideNavBarAnchorCompareSideBySide". Verify both against stitch-source/.
- "TopNavBarAnchor" on "Compare / Side By Side" differs from the shared version (similarity 37%) — created as "TopNavBarAnchorCompareSideBySide". Verify both against stitch-source/.
- "MainContentCanvas" on "Compare / Side By Side" differs from the shared version (similarity 15%) — created as "MainContentCanvasCompareSideBySide". Verify both against stitch-source/.
- "LeftPanel" on "Compare / Side By Side" differs from the shared version (similarity 22%) — created as "LeftPanelCompareSideBySide". Verify both against stitch-source/.
- "RightPanel" on "Compare / Side By Side" differs from the shared version (similarity 25%) — created as "RightPanelCompareSideBySide". Verify both against stitch-source/.
- "TopAppBar" on "Mobile / Compare Tabs" differs from the shared version (similarity 61%) — created as "TopAppBarMobileCompareTabs". Verify both against stitch-source/.
- "TabbedNavigation" on "Mobile / Compare Tabs" differs from the shared version (similarity 24%) — created as "TabbedNavigationMobileCompareTabs". Verify both against stitch-source/.
- "InlineDiffBlock" on "Mobile / Compare Tabs" differs from the shared version (similarity 44%) — created as "InlineDiffBlockMobileCompareTabs". Verify both against stitch-source/.
- "AnotherDiffExample" on "Mobile / Compare Tabs" differs from the shared version (similarity 67%) — created as "AnotherDiffExampleMobileCompareTabs". Verify both against stitch-source/.
- "MainContentArea" on "Upload / Processing OCR (Audited) v2" differs from the shared version (similarity 45%) — created as "MainContentAreaUploadProcessingOCRAuditedV2". Verify both against stitch-source/.
- "MainWorkspace" on "Upload / Processing OCR (Audited) v2" differs from the shared version (similarity 16%) — created as "MainWorkspaceUploadProcessingOCRAuditedV2". Verify both against stitch-source/.
- "TopNavBar" on "Settings / Data Mapping (Audited)" differs from the shared version (similarity 23%) — created as "TopNavBarSettingsDataMappingAudited". Verify both against stitch-source/.
- "SideNavBar" on "Settings / Data Mapping (Audited)" differs from the shared version (similarity 26%) — created as "SideNavBarSettingsDataMappingAudited". Verify both against stitch-source/.
- "MainContent" on "Settings / Data Mapping (Audited)" differs from the shared version (similarity 5%) — created as "MainContentSettingsDataMappingAudited". Verify both against stitch-source/.
- "TopNavBar" on "Compare / Inline Diff" differs from the shared version (similarity 29%) — created as "TopNavBarCompareInlineDiff". Verify both against stitch-source/.
- "SideNavBar" on "Compare / Inline Diff" differs from the shared version (similarity 22%) — created as "SideNavBarCompareInlineDiff". Verify both against stitch-source/.
- "MainContentArea" on "Compare / Inline Diff" differs from the shared version (similarity 36%) — created as "MainContentAreaCompareInlineDiff". Verify both against stitch-source/.
- "SidebarNavigation" on "01 Current UI Reference" differs from the shared version (similarity 27%) — created as "SidebarNavigation01CurrentUIReference". Verify both against stitch-source/.
- "MainContentArea" on "01 Current UI Reference" differs from the shared version (similarity 50%) — created as "MainContentArea01CurrentUIReference". Verify both against stitch-source/.
- "Section1" on "01 Current UI Reference" differs from the shared version (similarity 10%) — created as "Section101CurrentUIReference". Verify both against stitch-source/.
- "Section2" on "01 Current UI Reference" differs from the shared version (similarity 11%) — created as "Section201CurrentUIReference". Verify both against stitch-source/.
- "Section3" on "01 Current UI Reference" differs from the shared version (similarity 14%) — created as "Section301CurrentUIReference". Verify both against stitch-source/.
- "Section4" on "01 Current UI Reference" differs from the shared version (similarity 10%) — created as "Section401CurrentUIReference". Verify both against stitch-source/.
- "Section5" on "01 Current UI Reference" differs from the shared version (similarity 11%) — created as "Section501CurrentUIReference". Verify both against stitch-source/.
- "Footer" on "01 Current UI Reference" differs from the shared version (similarity 30%) — created as "Footer01CurrentUIReference". Verify both against stitch-source/.
- "TopNavBar" on "Translation / Ready To Translate (Audited)" differs from the shared version (similarity 20%) — created as "TopNavBarTranslationReadyToTranslateAudited". Verify both against stitch-source/.
- "SideNavBar" on "Translation / Ready To Translate (Audited)" differs from the shared version (similarity 24%) — created as "SideNavBarTranslationReadyToTranslateAudited". Verify both against stitch-source/.
- "MainContentCanvas" on "Translation / Ready To Translate (Audited)" differs from the shared version (similarity 13%) — created as "MainContentCanvasTranslationReadyToTranslateAudited". Verify both against stitch-source/.
- "LeftPanel" on "Translation / Ready To Translate (Audited)" differs from the shared version (similarity 12%) — created as "LeftPanelTranslationReadyToTranslateAudited". Verify both against stitch-source/.
- "RightPanel" on "Translation / Ready To Translate (Audited)" differs from the shared version (similarity 9%) — created as "RightPanelTranslationReadyToTranslateAudited". Verify both against stitch-source/.
- "SidebarNavigation" on "Settings / Accessibility & UI" differs from the shared version (similarity 23%) — created as "SidebarNavigationSettingsAccessibilityUI". Verify both against stitch-source/.
- "MainContentCanvas" on "Settings / Accessibility & UI" differs from the shared version (similarity 10%) — created as "MainContentCanvasSettingsAccessibilityUI". Verify both against stitch-source/.
- "Header" on "Settings / Accessibility & UI" differs from the shared version (similarity 2%) — created as "HeaderSettingsAccessibilityUI". Verify both against stitch-source/.
- "BentoGridLayout" on "Settings / Accessibility & UI" differs from the shared version (similarity 36%) — created as "BentoGridLayoutSettingsAccessibilityUI". Verify both against stitch-source/.
- "Section1" on "Settings / Accessibility & UI" differs from the shared version (similarity 21%) — created as "Section1SettingsAccessibilityUI". Verify both against stitch-source/.
- "Section2" on "Settings / Accessibility & UI" differs from the shared version (similarity 18%) — created as "Section2SettingsAccessibilityUI". Verify both against stitch-source/.
- "Section3" on "Settings / Accessibility & UI" differs from the shared version (similarity 15%) — created as "Section3SettingsAccessibilityUI". Verify both against stitch-source/.
- "Section4" on "Settings / Accessibility & UI" differs from the shared version (similarity 16%) — created as "Section4SettingsAccessibilityUI". Verify both against stitch-source/.
- "SideNavBar" on "Translation / Truncated Warning (Audited)" differs from the shared version (similarity 27%) — created as "SideNavBarTranslationTruncatedWarningAudited". Verify both against stitch-source/.
- "MainContentArea" on "Translation / Truncated Warning (Audited)" differs from the shared version (similarity 36%) — created as "MainContentAreaTranslationTruncatedWarningAudited". Verify both against stitch-source/.
- "TopNavBar" on "Translation / Truncated Warning (Audited)" differs from the shared version (similarity 18%) — created as "TopNavBarTranslationTruncatedWarningAudited". Verify both against stitch-source/.
- "TopNavBar" on "Compare / Inline Diff (Audited) v2" differs from the shared version (similarity 29%) — created as "TopNavBarCompareInlineDiffAuditedV2". Verify both against stitch-source/.
- "SideNavBar" on "Compare / Inline Diff (Audited) v2" differs from the shared version (similarity 22%) — created as "SideNavBarCompareInlineDiffAuditedV2". Verify both against stitch-source/.
- "MainContentArea" on "Compare / Inline Diff (Audited) v2" differs from the shared version (similarity 36%) — created as "MainContentAreaCompareInlineDiffAuditedV2". Verify both against stitch-source/.
- "TopNavBar" on "Core Components" differs from the shared version (similarity 63%) — created as "TopNavBarCoreComponents". Verify both against stitch-source/.
- "SideNavBar" on "Core Components" differs from the shared version (similarity 30%) — created as "SideNavBarCoreComponents". Verify both against stitch-source/.
- "MainCanvas" on "Core Components" differs from the shared version (similarity 5%) — created as "MainCanvasCoreComponents". Verify both against stitch-source/.
- "BentoGridLayout" on "Core Components" differs from the shared version (similarity 33%) — created as "BentoGridLayoutCoreComponents". Verify both against stitch-source/.
- "WarningBanner" on "Core Components" differs from the shared version (similarity 13%) — created as "WarningBannerCoreComponents". Verify both against stitch-source/.
- "TopNavBar" on "Translation / Ready To Translate" differs from the shared version (similarity 20%) — created as "TopNavBarTranslationReadyToTranslate". Verify both against stitch-source/.
- "SideNavBar" on "Translation / Ready To Translate" differs from the shared version (similarity 24%) — created as "SideNavBarTranslationReadyToTranslate". Verify both against stitch-source/.
- "MainContentCanvas" on "Translation / Ready To Translate" differs from the shared version (similarity 13%) — created as "MainContentCanvasTranslationReadyToTranslate". Verify both against stitch-source/.
- "LeftPanel" on "Translation / Ready To Translate" differs from the shared version (similarity 12%) — created as "LeftPanelTranslationReadyToTranslate". Verify both against stitch-source/.
- "RightPanel" on "Translation / Ready To Translate" differs from the shared version (similarity 9%) — created as "RightPanelTranslationReadyToTranslate". Verify both against stitch-source/.
- "TopAppBar" on "Mobile / Search Results" differs from the shared version (similarity 62%) — created as "TopAppBarMobileSearchResults". Verify both against stitch-source/.
- "MainContentCanvas" on "Mobile / Search Results" differs from the shared version (similarity 6%) — created as "MainContentCanvasMobileSearchResults". Verify both against stitch-source/.
- "ResultCard1" on "Mobile / Search Results" differs from the shared version (similarity 17%) — created as "ResultCard1MobileSearchResults". Verify both against stitch-source/.
- "ResultCard3" on "Mobile / Search Results" differs from the shared version (similarity 23%) — created as "ResultCard3MobileSearchResults". Verify both against stitch-source/.
- "MainContentArea" on "Upload / Processing OCR" differs from the shared version (similarity 45%) — created as "MainContentAreaUploadProcessingOCR". Verify both against stitch-source/.
- "MainWorkspace" on "Upload / Processing OCR" differs from the shared version (similarity 16%) — created as "MainWorkspaceUploadProcessingOCR". Verify both against stitch-source/.
- "TopNavBar" on "Search / Results Complete" differs from the shared version (similarity 28%) — created as "TopNavBarSearchResultsComplete". Verify both against stitch-source/.
- "MainContentArea" on "Search / Results Complete" differs from the shared version (similarity 19%) — created as "MainContentAreaSearchResultsComplete". Verify both against stitch-source/.
- "ResultsGrid" on "Search / Results Complete" differs from the shared version (similarity 44%) — created as "ResultsGridSearchResultsComplete". Verify both against stitch-source/.
- "ResultCard1" on "Search / Results Complete" differs from the shared version (similarity 25%) — created as "ResultCard1SearchResultsComplete". Verify both against stitch-source/.
- "ResultCard2" on "Search / Results Complete" differs from the shared version (similarity 19%) — created as "ResultCard2SearchResultsComplete". Verify both against stitch-source/.
- "SideNavBar" on "Translation / Failed" differs from the shared version (similarity 28%) — created as "SideNavBarTranslationFailed". Verify both against stitch-source/.
- "MainContentArea" on "Translation / Failed" differs from the shared version (similarity 38%) — created as "MainContentAreaTranslationFailed". Verify both against stitch-source/.
- "TopNavBar" on "Translation / Failed" differs from the shared version (similarity 17%) — created as "TopNavBarTranslationFailed". Verify both against stitch-source/.
- "LeftPanel" on "Translation / Failed" differs from the shared version (similarity 9%) — created as "LeftPanelTranslationFailed". Verify both against stitch-source/.
- "RightPanel" on "Translation / Failed" differs from the shared version (similarity 6%) — created as "RightPanelTranslationFailed". Verify both against stitch-source/.
- "SideNavBar" on "Translation / Truncated Warning" differs from the shared version (similarity 27%) — created as "SideNavBarTranslationTruncatedWarning". Verify both against stitch-source/.
- "MainContentArea" on "Translation / Truncated Warning" differs from the shared version (similarity 36%) — created as "MainContentAreaTranslationTruncatedWarning". Verify both against stitch-source/.
- "TopNavBar" on "Translation / Truncated Warning" differs from the shared version (similarity 18%) — created as "TopNavBarTranslationTruncatedWarning". Verify both against stitch-source/.
- "MainContentCanvas" on "Search / Empty" differs from the shared version (similarity 16%) — created as "MainContentCanvasSearchEmpty". Verify both against stitch-source/.
- "CentralContent" on "Search / Empty" differs from the shared version (similarity 5%) — created as "CentralContentSearchEmpty". Verify both against stitch-source/.
- "MainContentCanvas" on "Chat & Data Components" differs from the shared version (similarity 20%) — created as "MainContentCanvasChatDataComponents". Verify both against stitch-source/.
- "Header" on "Chat & Data Components" differs from the shared version (similarity 22%) — created as "HeaderChatDataComponents". Verify both against stitch-source/.
- Tailwind color conflict: "focus" is "#FFDD00" on an earlier screen but "#2563eb" on "Search / Query Entered (Audited)" — check tailwind.config.js
- "SideNavBar" on "Search / Query Entered (Audited)" differs from the shared version (similarity 29%) — created as "SideNavBarSearchQueryEnteredAudited". Verify both against stitch-source/.
- "TopNavBar" on "Search / Query Entered (Audited)" differs from the shared version (similarity 21%) — created as "TopNavBarSearchQueryEnteredAudited". Verify both against stitch-source/.
- "MainContent" on "Search / Query Entered (Audited)" differs from the shared version (similarity 10%) — created as "MainContentSearchQueryEnteredAudited". Verify both against stitch-source/.
- "SearchQueryContainer" on "Search / Query Entered (Audited)" differs from the shared version (similarity 67%) — created as "SearchQueryContainerSearchQueryEnteredAudited". Verify both against stitch-source/.
- "LowerSection" on "Search / Query Entered (Audited)" differs from the shared version (similarity 60%) — created as "LowerSectionSearchQueryEnteredAudited". Verify both against stitch-source/.
- "SidebarNavigation" on "Settings / Accessibility & UI (Audited)" differs from the shared version (similarity 23%) — created as "SidebarNavigationSettingsAccessibilityUIAudited". Verify both against stitch-source/.
- "MainContentCanvas" on "Settings / Accessibility & UI (Audited)" differs from the shared version (similarity 10%) — created as "MainContentCanvasSettingsAccessibilityUIAudited". Verify both against stitch-source/.
- "Header" on "Settings / Accessibility & UI (Audited)" differs from the shared version (similarity 2%) — created as "HeaderSettingsAccessibilityUIAudited". Verify both against stitch-source/.
- "BentoGridLayout" on "Settings / Accessibility & UI (Audited)" differs from the shared version (similarity 36%) — created as "BentoGridLayoutSettingsAccessibilityUIAudited". Verify both against stitch-source/.
- "Section1" on "Settings / Accessibility & UI (Audited)" differs from the shared version (similarity 21%) — created as "Section1SettingsAccessibilityUIAudited". Verify both against stitch-source/.
- "Section2" on "Settings / Accessibility & UI (Audited)" differs from the shared version (similarity 16%) — created as "Section2SettingsAccessibilityUIAudited". Verify both against stitch-source/.
- "Section3" on "Settings / Accessibility & UI (Audited)" differs from the shared version (similarity 14%) — created as "Section3SettingsAccessibilityUIAudited". Verify both against stitch-source/.
- "Section4" on "Settings / Accessibility & UI (Audited)" differs from the shared version (similarity 16%) — created as "Section4SettingsAccessibilityUIAudited". Verify both against stitch-source/.
- "LoginModalOverlay" on "Matrix Login Modal / Default" differs from the shared version (similarity 61%) — created as "LoginModalOverlayMatrixLoginModalDefault". Verify both against stitch-source/.
- "SideNavBar" on "Translation / Failed (Audited)" differs from the shared version (similarity 28%) — created as "SideNavBarTranslationFailedAudited". Verify both against stitch-source/.
- "MainContentArea" on "Translation / Failed (Audited)" differs from the shared version (similarity 38%) — created as "MainContentAreaTranslationFailedAudited". Verify both against stitch-source/.
- "TopNavBar" on "Translation / Failed (Audited)" differs from the shared version (similarity 17%) — created as "TopNavBarTranslationFailedAudited". Verify both against stitch-source/.
- "LeftPanel" on "Translation / Failed (Audited)" differs from the shared version (similarity 9%) — created as "LeftPanelTranslationFailedAudited". Verify both against stitch-source/.
- "RightPanel" on "Translation / Failed (Audited)" differs from the shared version (similarity 6%) — created as "RightPanelTranslationFailedAudited". Verify both against stitch-source/.
- "SideNavBarShell" on "Chat / Empty - Logged In" differs from the shared version (similarity 30%) — created as "SideNavBarShellChatEmptyLoggedIn". Verify both against stitch-source/.
- "MainContentArea" on "Chat / Empty - Logged In" differs from the shared version (similarity 38%) — created as "MainContentAreaChatEmptyLoggedIn". Verify both against stitch-source/.
- "TopNavBarShell" on "Chat / Empty - Logged In" differs from the shared version (similarity 26%) — created as "TopNavBarShellChatEmptyLoggedIn". Verify both against stitch-source/.
- "TopNavBarShell" on "Settings / Profile & Security (Audited) v2" differs from the shared version (similarity 27%) — created as "TopNavBarShellSettingsProfileSecurityAuditedV2". Verify both against stitch-source/.
- "SideNavBarShell" on "Settings / Profile & Security (Audited) v2" differs from the shared version (similarity 22%) — created as "SideNavBarShellSettingsProfileSecurityAuditedV2". Verify both against stitch-source/.
- "MainCanvas" on "Settings / Profile & Security (Audited) v2" differs from the shared version (similarity 8%) — created as "MainCanvasSettingsProfileSecurityAuditedV2". Verify both against stitch-source/.
- "Section1" on "Settings / Profile & Security (Audited) v2" differs from the shared version (similarity 11%) — created as "Section1SettingsProfileSecurityAuditedV2". Verify both against stitch-source/.
- "Section2" on "Settings / Profile & Security (Audited) v2" differs from the shared version (similarity 13%) — created as "Section2SettingsProfileSecurityAuditedV2". Verify both against stitch-source/.
- "Section3" on "Settings / Profile & Security (Audited) v2" differs from the shared version (similarity 14%) — created as "Section3SettingsProfileSecurityAuditedV2". Verify both against stitch-source/.
- "TopNavBar" on "Search / No Results" differs from the shared version (similarity 40%) — created as "TopNavBarSearchNoResults". Verify both against stitch-source/.
- "MainContentCanvas" on "Search / No Results" differs from the shared version (similarity 12%) — created as "MainContentCanvasSearchNoResults". Verify both against stitch-source/.
- "TopAppBar" on "Mobile / Matrix Login Modal" differs from the shared version (similarity 51%) — created as "TopAppBarMobileMatrixLoginModal". Verify both against stitch-source/.
- "BrandingHeader" on "Mobile / Matrix Login Modal" differs from the shared version (similarity 13%) — created as "BrandingHeaderMobileMatrixLoginModal". Verify both against stitch-source/.
- "Actions" on "Mobile / Matrix Login Modal" differs from the shared version (similarity 32%) — created as "ActionsMobileMatrixLoginModal". Verify both against stitch-source/.
- "FooterMeta" on "Mobile / Matrix Login Modal" differs from the shared version (similarity 19%) — created as "FooterMetaMobileMatrixLoginModal". Verify both against stitch-source/.
- "ModalHeader" on "Exchange / Create Room" differs from the shared version (similarity 4%) — created as "ModalHeaderExchangeCreateRoom". Verify both against stitch-source/.
- "TopNavBarShell" on "Settings / Compliance & Governance" differs from the shared version (similarity 27%) — created as "TopNavBarShellSettingsComplianceGovernance". Verify both against stitch-source/.
- "SideNavBarShell" on "Settings / Compliance & Governance" differs from the shared version (similarity 25%) — created as "SideNavBarShellSettingsComplianceGovernance". Verify both against stitch-source/.
- "MainCanvas" on "Settings / Compliance & Governance" differs from the shared version (similarity 13%) — created as "MainCanvasSettingsComplianceGovernance". Verify both against stitch-source/.
- "HeaderSection" on "Settings / Compliance & Governance" differs from the shared version (similarity 10%) — created as "HeaderSectionSettingsComplianceGovernance". Verify both against stitch-source/.
- "BentoGridLayout" on "Settings / Compliance & Governance" differs from the shared version (similarity 42%) — created as "BentoGridLayoutSettingsComplianceGovernance". Verify both against stitch-source/.
- "Section1" on "Settings / Compliance & Governance" differs from the shared version (similarity 17%) — created as "Section1SettingsComplianceGovernance". Verify both against stitch-source/.
- "Section2" on "Settings / Compliance & Governance" differs from the shared version (similarity 12%) — created as "Section2SettingsComplianceGovernance". Verify both against stitch-source/.
- "Section3" on "Settings / Compliance & Governance" differs from the shared version (similarity 18%) — created as "Section3SettingsComplianceGovernance". Verify both against stitch-source/.
- "TopAppBar" on "Mobile / Matrix Login Modal (Audited)" differs from the shared version (similarity 51%) — created as "TopAppBarMobileMatrixLoginModalAudited". Verify both against stitch-source/.
- "BrandingHeader" on "Mobile / Matrix Login Modal (Audited)" differs from the shared version (similarity 10%) — created as "BrandingHeaderMobileMatrixLoginModalAudited". Verify both against stitch-source/.
- "Actions" on "Mobile / Matrix Login Modal (Audited)" differs from the shared version (similarity 32%) — created as "ActionsMobileMatrixLoginModalAudited". Verify both against stitch-source/.
- "TopAppBar" on "Mobile / Compare Tabs (Audited)" differs from the shared version (similarity 61%) — created as "TopAppBarMobileCompareTabsAudited". Verify both against stitch-source/.
- "TabbedNavigation" on "Mobile / Compare Tabs (Audited)" differs from the shared version (similarity 23%) — created as "TabbedNavigationMobileCompareTabsAudited". Verify both against stitch-source/.
- "TopNavBar" on "Settings / Data Mapping" differs from the shared version (similarity 23%) — created as "TopNavBarSettingsDataMapping". Verify both against stitch-source/.
- "SideNavBar" on "Settings / Data Mapping" differs from the shared version (similarity 25%) — created as "SideNavBarSettingsDataMapping". Verify both against stitch-source/.
- "MainContent" on "Settings / Data Mapping" differs from the shared version (similarity 5%) — created as "MainContentSettingsDataMapping". Verify both against stitch-source/.
- "SideNavBarAnchor" on "Upload / Uploading (Audited) v2" differs from the shared version (similarity 44%) — created as "SideNavBarAnchorUploadUploadingAuditedV2". Verify both against stitch-source/.
- "TopNavBarAnchor" on "Upload / Uploading (Audited) v2" differs from the shared version (similarity 37%) — created as "TopNavBarAnchorUploadUploadingAuditedV2". Verify both against stitch-source/.
- "MainCanvas" on "Upload / Uploading (Audited) v2" differs from the shared version (similarity 9%) — created as "MainCanvasUploadUploadingAuditedV2". Verify both against stitch-source/.
- "Metadata" on "Upload / Uploading (Audited) v2" differs from the shared version (similarity 65%) — created as "MetadataUploadUploadingAuditedV2". Verify both against stitch-source/.
- "ProgressBarIndeterminateAsRequested" on "Upload / Uploading (Audited) v2" differs from the shared version (similarity 48%) — created as "ProgressBarIndeterminateAsRequestedUploadUploadingAuditedV2". Verify both against stitch-source/.

---

## Fix Checklist (work through in order)

### Step 1 — Verify every component matches its source HTML

Open each file in `components/` side-by-side with the corresponding section of its source
HTML (use the source map above to find it). The converter is deterministic and handles the
mechanical transforms, but the following issues require human/AI judgement:

**Unclosed tags** — the most common issue. If an HTML comment marker sat inside a nested
element, the component HTML was cut mid-element leaving unclosed tags. Every opened tag must
have a matching close. Reconstruct missing structure by reading the source HTML directly.

**Style strings** — `style="color:red"` is invalid JSX. Every `style=` attribute must be an object:
```
style="background-image: url('x'); color: red"
→  style={{backgroundImage: "url('x')", color: "red"}}
```
CSS property names must be camelCase. Values must be quoted strings.

**Multiple root elements** — if a component returns two siblings with no wrapper, add a
fragment: `return ( <> ... </> )`

**`data-alt` on `<img>`** — the converter promotes `data-alt` to a proper `alt` attribute.
If any `data-alt` remains on non-`<img>` elements (e.g. `<div>` background images), convert
to `aria-label` if meaningful, or remove if purely decorative.

**Content fidelity** — re-read each component's source HTML and confirm: headings match,
copy is verbatim, link targets are preserved, class names are complete. Pay special
attention to components flagged in ⚠️ Structural Warnings above.

### Step 2 — Run the build and fix all errors

```bash
# Use the holystitch MCP server in the Zed IDE agent to regenerate:
# Launch the Zed IDE agent and ask: "Use holystitch MCP to compile Stitch project 16375579204261083556"
# Or build manually if you have the output locally:
npm install
npm run build
```

Fix every TypeScript/JSX error before proceeding. Use `stitch-source/` as ground truth
for any structural questions.

### Step 3 — Wire up navigation routing

Stitch outputs every link as `href="#"` because it has no knowledge of the multi-page
routing. You must replace those placeholders with real routes. Here is the full route map:

| / | `app/page.tsx` | TopNavBar, SideNavBarHiddenOnSmallVisibleOnMD, MainContent, BottomNavBarVisibleOnMobile | `stitch-source/10_Design_Tokens.html` |
| /compare-side-by-side-audited-v3 | `app/compare-side-by-side-audited-v3/page.tsx` | SideNavBarAnchor, MainCanvas | `stitch-source/Compare___Side_By_Side__Audited__v3.html` |
| /upload-uploading | `app/upload-uploading/page.tsx` | SideNavBarAnchorUploadUploading, MainContentArea | `stitch-source/Upload___Uploading.html` |
| /compare-source-only | `app/compare-source-only/page.tsx` | SideNavBarAnchorCompareSourceOnly, TopNavBarAnchorCompareSourceOnly, MainContentCompareSourceOnly | `stitch-source/Compare___Source_Only.html` |
| /chat-empty-logged-out | `app/chat-empty-logged-out/page.tsx` | TopNavBarChatEmptyLoggedOut, SideNavBar, MainContentCanvas | `stitch-source/Chat___Empty_-_Logged_Out.html` |
| /mobile-chat-with-response | `app/mobile-chat-with-response/page.tsx` | TopAppBar, MainContentCanvasMobileChatWithResponse, ChatInputAreaTaskFocused, BottomNavBar | `stitch-source/Mobile___Chat_With_Response.html` |
| /matrix-login-modal-evidenceeu-account | `app/matrix-login-modal-evidenceeu-account/page.tsx` | TopNavigationShellSuppressed, LoginContainer, DecorativeInfoCardsBentoStyleBackgroundContext, GlobalFooter | `stitch-source/Matrix_Login_Modal___EvidenceEU_Account.html` |
| /translation-complete-de-to-en | `app/translation-complete-de-to-en/page.tsx` | SideNavBarAuthority, TopNavBarAuthority, ContentCanvas | `stitch-source/Translation___Complete_DE_to_EN.html` |
| /upload-uploading-audited- | `app/upload-uploading-audited-/page.tsx` | SideNavBarAnchorUploadUploadingAudited, MainContentArea | `stitch-source/Upload___Uploading__Audited_.html` |
| /mobile-upload-idle | `app/mobile-upload-idle/page.tsx` | TopAppBarMobileUploadIdle, WelcomeHeader, LargeTapToUploadArea, RecentUploadsSection, StatusCard, BottomNavBar | `stitch-source/Mobile___Upload_Idle.html` |
| /mobile-upload-complete | `app/mobile-upload-complete/page.tsx` | TopAppBarMobileUploadComplete, MainContentCanvasMobileUploadComplete, BottomNavBar, SuccessAnimationSubtleBackgroundEffect | `stitch-source/Mobile___Upload_Complete.html` |
| /exchange-send-document | `app/exchange-send-document/page.tsx` | SidebarNavigation, MainContentAreaExchangeSendDocument, BottomNavBarMobileOnly | `stitch-source/Exchange___Send_Document.html` |
| /compare-side-by-side | `app/compare-side-by-side/page.tsx` | SideNavBarAnchor, MainCanvas | `stitch-source/Compare___Side_By_Side.html` |
| /upload-complete | `app/upload-complete/page.tsx` | SideNavBarAnchorUploadComplete, TopNavBarAnchorUploadComplete, MainContentAreaUploadComplete | `stitch-source/Upload___Complete.html` |
| /search-streaming-first-result | `app/search-streaming-first-result/page.tsx` | TopNavBarJSONAnchor, SideNavBarJSONAnchor, MainContentCanvasSearchStreamingFirstResult, MobileBottomNavigationJSONAnchorLogic | `stitch-source/Search___Streaming_First_Result.html` |
| /translation-complete-en-to-fr | `app/translation-complete-en-to-fr/page.tsx` | TopNavBarShell, SideNavBarShell, MainContentAreaTranslationCompleteENToFR | `stitch-source/Translation___Complete_EN_to_FR.html` |
| /mobile-translation-viewer-tabs | `app/mobile-translation-viewer-tabs/page.tsx` | TopAppBarMobileTranslationViewerTabs, MainContentMobileTranslationViewerTabs, BottomNavBar | `stitch-source/Mobile___Translation_Viewer_Tabs.html` |
| /mobile-chat-empty | `app/mobile-chat-empty/page.tsx` | TopAppBarMobileChatEmpty, MainContentCanvasMobileChatEmpty, FloatingChatInputWrapper, BottomNavBar | `stitch-source/Mobile___Chat_Empty.html` |
| /search-streaming-first-result-audited- | `app/search-streaming-first-result-audited-/page.tsx` | TopNavBarSearchStreamingFirstResultAudited, SideNavBarSearchStreamingFirstResultAudited, MainContentCanvasSearchStreamingFirstResultAudited, MobileBottomNavigation | `stitch-source/Search___Streaming_First_Result__Audited_.html` |
| /translation-complete-de-to-en-audited- | `app/translation-complete-de-to-en-audited-/page.tsx` | SideNavBarAuthority, TopNavBarAuthority, ContentCanvas | `stitch-source/Translation___Complete_DE_to_EN__Audited_.html` |
| /translation-translating | `app/translation-translating/page.tsx` | TopNavigationBarSharedComponent, SideNavigationBarSharedComponent, MainContentAreaTranslationTranslating | `stitch-source/Translation___Translating.html` |
| /compare-source-only | `app/compare-source-only/page.tsx` | TopNavBarCompareSourceOnly, SideNavBarCompareSourceOnly, MainWorkspace, MobileNavigationBarHiddenOnDesktop | `stitch-source/Compare___Source_Only.html` |
| /settings-profile-security | `app/settings-profile-security/page.tsx` | TopNavBarShellSettingsProfileSecurity, SideNavBarShellSettingsProfileSecurity, MainCanvasSettingsProfileSecurity, ContextualFooterHelpLinkOnly | `stitch-source/Settings___Profile___Security.html` |
| /mobile-compare-tabs-audited-v3 | `app/mobile-compare-tabs-audited-v3/page.tsx` | TopAppBarMobileCompareTabsAuditedV3, StickyStatsPanel, TabbedNavigationMobileCompareTabsAuditedV3, DiffContentArea, BottomNavBar | `stitch-source/Mobile___Compare_Tabs__Audited__v3.html` |
| /mobile-compare-tabs-audited-v2 | `app/mobile-compare-tabs-audited-v2/page.tsx` | TopAppBarMobileCompareTabsAuditedV2, StickyStatsPanel, TabbedNavigationMobileCompareTabsAuditedV2, DiffContentArea, BottomNavBar | `stitch-source/Mobile___Compare_Tabs__Audited__v2.html` |
| /search-results-complete-audited- | `app/search-results-complete-audited-/page.tsx` | TopNavBarSearchResultsCompleteAudited, SideNavBarSearchResultsCompleteAudited, MainContentAreaSearchResultsCompleteAudited, RightSidePanel, MobileBottomNavBar | `stitch-source/Search___Results_Complete__Audited_.html` |
| /chat-with-response | `app/chat-with-response/page.tsx` | SideNavBarLegalWorkspace, MainContentAreaChatWithResponse, BottomNavBarMobileOnly | `stitch-source/Chat___With_Response.html` |
| /translation-translating-audited- | `app/translation-translating-audited-/page.tsx` | TopNavigationBarSharedComponent, SideNavigationBarSharedComponent, MainContentAreaTranslationTranslatingAudited | `stitch-source/Translation___Translating__Audited_.html` |
| /compare-inline-diff-audited- | `app/compare-inline-diff-audited-/page.tsx` | TopNavBarCompareInlineDiffAudited, SideNavBarCompareInlineDiffAudited, MainContentAreaCompareInlineDiffAudited, FloatingAction | `stitch-source/Compare___Inline_Diff__Audited_.html` |
| /upload-idle-audited- | `app/upload-idle-audited-/page.tsx` | SideNavBarShellComponent, TopNavBarShellComponent, MainContentAreaUploadIdleAudited | `stitch-source/Upload___Idle__Audited_.html` |
| /search-error | `app/search-error/page.tsx` | TopNavBarSearchError, SideNavBarSearchError, MainContentAreaSearchError | `stitch-source/Search___Error.html` |
| /matrix-login-modal-homeserver-entry | `app/matrix-login-modal-homeserver-entry/page.tsx` | MainContentCanvasMatrixLoginModalHomeserverEntry, Footer | `stitch-source/Matrix_Login_Modal___Homeserver_Entry.html` |
| /settings-profile-security-audited- | `app/settings-profile-security-audited-/page.tsx` | TopNavBarShellSettingsProfileSecurityAudited, SideNavBarShellSettingsProfileSecurityAudited, MainCanvasSettingsProfileSecurityAudited, ContextualFooterHelpLinkOnly | `stitch-source/Settings___Profile___Security__Audited_.html` |
| /upload-idle | `app/upload-idle/page.tsx` | SideNavBarShellComponent, TopNavBarShellComponent, MainContentAreaUploadIdle | `stitch-source/Upload___Idle.html` |
| /upload-processing-ocr-audited- | `app/upload-processing-ocr-audited-/page.tsx` | SideNavBarAuthoritySource, MainContentAreaUploadProcessingOCRAudited | `stitch-source/Upload___Processing_OCR__Audited_.html` |
| /mobile-translation-viewer-tabs-audited-v2 | `app/mobile-translation-viewer-tabs-audited-v2/page.tsx` | TopAppBarMobileTranslationViewerTabsAuditedV2, MainContentMobileTranslationViewerTabsAuditedV2, BottomNavBar | `stitch-source/Mobile___Translation_Viewer_Tabs__Audited__v2.html` |
| /upload-idle-audited-v2 | `app/upload-idle-audited-v2/page.tsx` | SideNavBarShellComponent, TopNavBarShellComponent, MainContentAreaUploadIdleAuditedV2 | `stitch-source/Upload___Idle__Audited__v2.html` |
| /upload-dragover | `app/upload-dragover/page.tsx` | SideNavBarUploadDragover, MainContentAreaUploadDragover | `stitch-source/Upload___Dragover.html` |
| /upload-dragover-audited-v2 | `app/upload-dragover-audited-v2/page.tsx` | SideNavBarUploadDragoverAuditedV2, MainContentAreaUploadDragoverAuditedV2 | `stitch-source/Upload___Dragover__Audited__v2.html` |
| /chat-document-upload-inline | `app/chat-document-upload-inline/page.tsx` | PredictedComponent, MainContentCanvasChatDocumentUploadInline | `stitch-source/Chat___Document_Upload_Inline.html` |
| /matrix-login-modal-audited-state | `app/matrix-login-modal-audited-state/page.tsx` | BlurredBackgroundWorkspaceContent, LoginModalOverlay | `stitch-source/Matrix_Login_Modal___Audited_State.html` |
| /compare-modified-block-expanded | `app/compare-modified-block-expanded/page.tsx` | SideNavBarSharedComponent, TopNavBarSharedComponent, MainContentAreaCompareModifiedBlockExpanded, FloatingChatMiniContextUserMicroInteraction | `stitch-source/Compare___Modified_Block_Expanded.html` |
| /upload-dragover-audited- | `app/upload-dragover-audited-/page.tsx` | SideNavBarUploadDragoverAudited, MainContentAreaUploadDragoverAudited | `stitch-source/Upload___Dragover__Audited_.html` |
| /settings-compliance-governance-audited- | `app/settings-compliance-governance-audited-/page.tsx` | TopNavBarShellSettingsComplianceGovernanceAudited, SideNavBarShellSettingsComplianceGovernanceAudited, MainCanvasSettingsComplianceGovernanceAudited | `stitch-source/Settings___Compliance___Governance__Audited_.html` |
| /upload-error-audited-v2 | `app/upload-error-audited-v2/page.tsx` | SideNavBarAnchorUploadErrorAuditedV2, TopNavBarAnchorUploadErrorAuditedV2, MainContentAreaUploadErrorAuditedV2 | `stitch-source/Upload___Error__Audited__v2.html` |
| /upload-file-selected | `app/upload-file-selected/page.tsx` | SideNavBarSharedComponentUploadFileSelected, MainContentCanvasUploadFileSelected | `stitch-source/Upload___File_Selected.html` |
| /matrix-login-modal-audited-state-v2 | `app/matrix-login-modal-audited-state-v2/page.tsx` | BlurredBackgroundWorkspaceContent, LoginModalOverlay | `stitch-source/Matrix_Login_Modal___Audited_State_v2.html` |
| /search-query-entered | `app/search-query-entered/page.tsx` | SideNavBarSearchQueryEntered, TopNavBarSearchQueryEntered, MainContentSearchQueryEntered, BottomNavigation | `stitch-source/Search___Query_Entered.html` |
| /mobile-matrix-login-modal-audited-v2 | `app/mobile-matrix-login-modal-audited-v2/page.tsx` | BackgroundContentMockWorkspace, MatrixLoginModalOverlay | `stitch-source/Mobile___Matrix_Login_Modal__Audited__v2.html` |
| /matrix-login-modal-gdpr-consent-missing | `app/matrix-login-modal-gdpr-consent-missing/page.tsx` | TopAppBarSuppression, GlobalFooterMatrixLoginModalGDPRConsentMissing | `stitch-source/Matrix_Login_Modal___GDPR_Consent_Missing.html` |
| /upload-error-audited- | `app/upload-error-audited-/page.tsx` | SideNavBarAnchorUploadErrorAudited, TopNavBarAnchorUploadErrorAudited, MainContentAreaUploadErrorAudited | `stitch-source/Upload___Error__Audited_.html` |
| /compare-side-by-side | `app/compare-side-by-side/page.tsx` | SideNavBarAnchorCompareSideBySide, TopNavBarAnchorCompareSideBySide, MainContentCanvasCompareSideBySide | `stitch-source/Compare___Side_By_Side.html` |
| /matrix-login-modal-redirect-back | `app/matrix-login-modal-redirect-back/page.tsx` | SubtleBackgroundShaderAnimation, ContextSpecificFooterSimplifiedPerShellRules, SecurityInformationCardFloatingAsymmetricLayout | `stitch-source/Matrix_Login_Modal___Redirect_Back.html` |
| /mobile-compare-tabs | `app/mobile-compare-tabs/page.tsx` | TopAppBarMobileCompareTabs, StickyStatsPanel, TabbedNavigationMobileCompareTabs, DiffContentArea, BottomNavBar | `stitch-source/Mobile___Compare_Tabs.html` |
| /upload-processing-ocr-audited-v2 | `app/upload-processing-ocr-audited-v2/page.tsx` | SideNavBarAuthoritySource, MainContentAreaUploadProcessingOCRAuditedV2 | `stitch-source/Upload___Processing_OCR__Audited__v2.html` |
| /compare-side-by-side-audited-v2 | `app/compare-side-by-side-audited-v2/page.tsx` | SideNavBarAnchor, MainCanvas | `stitch-source/Compare___Side_By_Side__Audited__v2.html` |
| /settings-data-mapping-audited- | `app/settings-data-mapping-audited-/page.tsx` | TopNavBarSettingsDataMappingAudited, SideNavBarSettingsDataMappingAudited, MainContentSettingsDataMappingAudited | `stitch-source/Settings___Data_Mapping__Audited_.html` |
| /compare-inline-diff | `app/compare-inline-diff/page.tsx` | TopNavBarCompareInlineDiff, SideNavBarCompareInlineDiff, MainContentAreaCompareInlineDiff, FloatingAction | `stitch-source/Compare___Inline_Diff.html` |
| /01-current-ui-reference | `app/01-current-ui-reference/page.tsx` | SidebarNavigation01CurrentUIReference, MainContentArea01CurrentUIReference | `stitch-source/01_Current_UI_Reference.html` |
| /translation-ready-to-translate-audited- | `app/translation-ready-to-translate-audited-/page.tsx` | TopNavBarTranslationReadyToTranslateAudited, SideNavBarTranslationReadyToTranslateAudited, MainContentCanvasTranslationReadyToTranslateAudited, FooterMetaInfo | `stitch-source/Translation___Ready_To_Translate__Audited_.html` |
| /settings-accessibility-ui | `app/settings-accessibility-ui/page.tsx` | SidebarNavigationSettingsAccessibilityUI, MainContentCanvasSettingsAccessibilityUI, VisualIdentityBackgroundElement | `stitch-source/Settings___Accessibility___UI.html` |
| /translation-truncated-warning-audited- | `app/translation-truncated-warning-audited-/page.tsx` | SideNavBarTranslationTruncatedWarningAudited, MainContentAreaTranslationTruncatedWarningAudited | `stitch-source/Translation___Truncated_Warning__Audited_.html` |
| /compare-inline-diff-audited-v2 | `app/compare-inline-diff-audited-v2/page.tsx` | TopNavBarCompareInlineDiffAuditedV2, SideNavBarCompareInlineDiffAuditedV2, MainContentAreaCompareInlineDiffAuditedV2, FloatingAction | `stitch-source/Compare___Inline_Diff__Audited__v2.html` |
| /core-components | `app/core-components/page.tsx` | TopNavBarCoreComponents, SideNavBarCoreComponents, MainCanvasCoreComponents, BottomNavBarMobileOnly | `stitch-source/Core_Components.html` |
| /translation-ready-to-translate | `app/translation-ready-to-translate/page.tsx` | TopNavBarTranslationReadyToTranslate, SideNavBarTranslationReadyToTranslate, MainContentCanvasTranslationReadyToTranslate, FooterMetaInfo | `stitch-source/Translation___Ready_To_Translate.html` |
| /mobile-search-results | `app/mobile-search-results/page.tsx` | TopAppBarMobileSearchResults, MainContentCanvasMobileSearchResults, BottomNavBar | `stitch-source/Mobile___Search_Results.html` |
| /upload-processing-ocr | `app/upload-processing-ocr/page.tsx` | SideNavBarAuthoritySource, MainContentAreaUploadProcessingOCR | `stitch-source/Upload___Processing_OCR.html` |
| /search-results-complete | `app/search-results-complete/page.tsx` | TopNavBarSearchResultsComplete, SideNavBarHiddenOnMobile, MainContentAreaSearchResultsComplete, RightSidePanelContextInfo, MobileBottomNavBar | `stitch-source/Search___Results_Complete.html` |
| /translation-failed | `app/translation-failed/page.tsx` | SideNavBarTranslationFailed, MainContentAreaTranslationFailed | `stitch-source/Translation___Failed.html` |
| /translation-truncated-warning | `app/translation-truncated-warning/page.tsx` | SideNavBarTranslationTruncatedWarning, MainContentAreaTranslationTruncatedWarning | `stitch-source/Translation___Truncated_Warning.html` |
| /search-empty | `app/search-empty/page.tsx` | SideNavigationBar, MainContentCanvasSearchEmpty | `stitch-source/Search___Empty.html` |
| /chat-data-components | `app/chat-data-components/page.tsx` | SidebarNavigationShell, MainContentCanvasChatDataComponents, ModalMatrixLoginOverlayHidden, BackgroundDecorationAtmosphericShader | `stitch-source/Chat___Data_Components.html` |
| /search-query-entered-audited- | `app/search-query-entered-audited-/page.tsx` | SideNavBarSearchQueryEnteredAudited, TopNavBarSearchQueryEnteredAudited, MainContentSearchQueryEnteredAudited, BottomNavigation | `stitch-source/Search___Query_Entered__Audited_.html` |
| /settings-accessibility-ui-audited- | `app/settings-accessibility-ui-audited-/page.tsx` | SidebarNavigationSettingsAccessibilityUIAudited, MainContentCanvasSettingsAccessibilityUIAudited, VisualIdentityBackgroundElement | `stitch-source/Settings___Accessibility___UI__Audited_.html` |
| /matrix-login-modal-default | `app/matrix-login-modal-default/page.tsx` | BlurredBackgroundWorkspaceContent, LoginModalOverlayMatrixLoginModalDefault | `stitch-source/Matrix_Login_Modal___Default.html` |
| /translation-failed-audited- | `app/translation-failed-audited-/page.tsx` | SideNavBarTranslationFailedAudited, MainContentAreaTranslationFailedAudited | `stitch-source/Translation___Failed__Audited_.html` |
| /compare-side-by-side-audited-v4 | `app/compare-side-by-side-audited-v4/page.tsx` | SideNavBarAnchor, MainCanvas | `stitch-source/Compare___Side_By_Side__Audited__v4.html` |
| /chat-empty-logged-in | `app/chat-empty-logged-in/page.tsx` | SideNavBarShellChatEmptyLoggedIn, MainContentAreaChatEmptyLoggedIn, BottomNavBarMobileOnly | `stitch-source/Chat___Empty_-_Logged_In.html` |
| /settings-profile-security-audited-v2 | `app/settings-profile-security-audited-v2/page.tsx` | TopNavBarShellSettingsProfileSecurityAuditedV2, SideNavBarShellSettingsProfileSecurityAuditedV2, MainCanvasSettingsProfileSecurityAuditedV2, ContextualFooterHelpLinkOnly | `stitch-source/Settings___Profile___Security__Audited__v2.html` |
| /search-no-results | `app/search-no-results/page.tsx` | TopNavBarSearchNoResults, SideNavBarHiddenOnSmallScreens, MainContentCanvasSearchNoResults, BottomNavBarVisibleOnlyOnMobile | `stitch-source/Search___No_Results.html` |
| /mobile-matrix-login-modal | `app/mobile-matrix-login-modal/page.tsx` | BackgroundContentMockWorkspace, MatrixLoginModalOverlay | `stitch-source/Mobile___Matrix_Login_Modal.html` |
| /exchange-create-room | `app/exchange-create-room/page.tsx` | MainWorkspaceBackgroundDocumentViewerContext, BottomNavBarPredicted | `stitch-source/Exchange___Create_Room.html` |
| /00-cover-traceability | `app/00-cover-traceability/page.tsx` | TopNavigationBarSharedComponentReference, HeroSection, VisualTraceabilitySection, ArchitecturalBoardDetails | `stitch-source/00_Cover___Traceability.html` |
| /settings-compliance-governance | `app/settings-compliance-governance/page.tsx` | TopNavBarShellSettingsComplianceGovernance, SideNavBarShellSettingsComplianceGovernance, MainCanvasSettingsComplianceGovernance | `stitch-source/Settings___Compliance___Governance.html` |
| /mobile-matrix-login-modal-audited- | `app/mobile-matrix-login-modal-audited-/page.tsx` | BackgroundContentMockWorkspace, MatrixLoginModalOverlay | `stitch-source/Mobile___Matrix_Login_Modal__Audited_.html` |
| /mobile-compare-tabs-audited- | `app/mobile-compare-tabs-audited-/page.tsx` | TopAppBarMobileCompareTabsAudited, StickyStatsPanel, TabbedNavigationMobileCompareTabsAudited, DiffContentArea, BottomNavBar | `stitch-source/Mobile___Compare_Tabs__Audited_.html` |
| /settings-data-mapping | `app/settings-data-mapping/page.tsx` | TopNavBarSettingsDataMapping, SideNavBarSettingsDataMapping, MainContentSettingsDataMapping | `stitch-source/Settings___Data_Mapping.html` |
| /upload-uploading-audited-v2 | `app/upload-uploading-audited-v2/page.tsx` | SideNavBarAnchorUploadUploadingAuditedV2, MainContentArea | `stitch-source/Upload___Uploading__Audited__v2.html` |

**How to do this:**

1. Open every navigation component (TopNavBar, Footer, sidebar menus, breadcrumbs, etc.).
2. For each `<a href="#">LinkText</a>` link, look at the link text and match it to a route
   in the table above (e.g. the link labelled "Changelog" → route `/changelog`).
3. Replace the `<a>` tag with Next.js `<Link>` and add the correct href:
   ```tsx
   // Before
   <a className="..." href="#">Changelog</a>
   // After
   import Link from 'next/link';
   <Link className="..." href="/changelog">Changelog</Link>
   ```
4. For each page that uses a shared NavBar, the Stitch source HTML already highlights
   the *active* nav link with a different color/weight. Add an `activeRoute` prop to
   the shared component and use Next.js `usePathname()` (or accept it as a prop from
   the page) to apply the active-state classes from the source HTML:
   ```tsx
   'use client';
   import { usePathname } from 'next/navigation';
   // …
   const pathname = usePathname();
   // then conditionally apply active className based on pathname
   ```
5. Links that have no matching route (e.g. social links, external URLs) should keep
   a meaningful `href` (Twitter → `https://twitter.com`, etc.) or stay as `href="#"`
   with a `// TODO` comment.

### Step 4 — Normalize inline font declarations

Stitch emits font-family as Tailwind arbitrary values like `font-['Inter']` or
`font-['JetBrains_Mono']`. These work but bypass your Tailwind theme config and make
future re-theming harder. Replace them with the semantic aliases already in `tailwind.config.js`.

**How to do this:**
1. Open `tailwind.config.js` and read the `fontFamily` keys in `theme.extend`.
2. Search every `.tsx` / `.jsx` file in `components/` for `font-['...']"`.
3. Replace each inline font class with the matching semantic alias. Examples:
   - `font-['Inter']` → the alias whose value array starts with `"Inter"` (e.g. `font-body`)
   - `font-['JetBrains_Mono']` or `font-['JetBrains Mono']` → the `mono` alias (e.g. `font-mono`)
4. If multiple aliases map to the same font family (e.g. `headline`, `body`, `label` all use
   Inter), pick the alias that best describes the element's role (headings → `font-headline`,
   body copy → `font-body`, labels/captions → `font-label`).
5. After replacing, run the build to confirm no class names were broken.

### Step 5 — Verify each page renders correctly

- [ ] Route `/` — `app/page.tsx`
- [ ] Route `/compare-side-by-side-audited-v3` — `app/compare-side-by-side-audited-v3/page.tsx`
- [ ] Route `/upload-uploading` — `app/upload-uploading/page.tsx`
- [ ] Route `/compare-source-only` — `app/compare-source-only/page.tsx`
- [ ] Route `/chat-empty-logged-out` — `app/chat-empty-logged-out/page.tsx`
- [ ] Route `/mobile-chat-with-response` — `app/mobile-chat-with-response/page.tsx`
- [ ] Route `/matrix-login-modal-evidenceeu-account` — `app/matrix-login-modal-evidenceeu-account/page.tsx`
- [ ] Route `/translation-complete-de-to-en` — `app/translation-complete-de-to-en/page.tsx`
- [ ] Route `/upload-uploading-audited-` — `app/upload-uploading-audited-/page.tsx`
- [ ] Route `/mobile-upload-idle` — `app/mobile-upload-idle/page.tsx`
- [ ] Route `/mobile-upload-complete` — `app/mobile-upload-complete/page.tsx`
- [ ] Route `/exchange-send-document` — `app/exchange-send-document/page.tsx`
- [ ] Route `/compare-side-by-side` — `app/compare-side-by-side/page.tsx`
- [ ] Route `/upload-complete` — `app/upload-complete/page.tsx`
- [ ] Route `/search-streaming-first-result` — `app/search-streaming-first-result/page.tsx`
- [ ] Route `/translation-complete-en-to-fr` — `app/translation-complete-en-to-fr/page.tsx`
- [ ] Route `/mobile-translation-viewer-tabs` — `app/mobile-translation-viewer-tabs/page.tsx`
- [ ] Route `/mobile-chat-empty` — `app/mobile-chat-empty/page.tsx`
- [ ] Route `/search-streaming-first-result-audited-` — `app/search-streaming-first-result-audited-/page.tsx`
- [ ] Route `/translation-complete-de-to-en-audited-` — `app/translation-complete-de-to-en-audited-/page.tsx`
- [ ] Route `/translation-translating` — `app/translation-translating/page.tsx`
- [ ] Route `/compare-source-only` — `app/compare-source-only/page.tsx`
- [ ] Route `/settings-profile-security` — `app/settings-profile-security/page.tsx`
- [ ] Route `/mobile-compare-tabs-audited-v3` — `app/mobile-compare-tabs-audited-v3/page.tsx`
- [ ] Route `/mobile-compare-tabs-audited-v2` — `app/mobile-compare-tabs-audited-v2/page.tsx`
- [ ] Route `/search-results-complete-audited-` — `app/search-results-complete-audited-/page.tsx`
- [ ] Route `/chat-with-response` — `app/chat-with-response/page.tsx`
- [ ] Route `/translation-translating-audited-` — `app/translation-translating-audited-/page.tsx`
- [ ] Route `/compare-inline-diff-audited-` — `app/compare-inline-diff-audited-/page.tsx`
- [ ] Route `/upload-idle-audited-` — `app/upload-idle-audited-/page.tsx`
- [ ] Route `/search-error` — `app/search-error/page.tsx`
- [ ] Route `/matrix-login-modal-homeserver-entry` — `app/matrix-login-modal-homeserver-entry/page.tsx`
- [ ] Route `/settings-profile-security-audited-` — `app/settings-profile-security-audited-/page.tsx`
- [ ] Route `/upload-idle` — `app/upload-idle/page.tsx`
- [ ] Route `/upload-processing-ocr-audited-` — `app/upload-processing-ocr-audited-/page.tsx`
- [ ] Route `/mobile-translation-viewer-tabs-audited-v2` — `app/mobile-translation-viewer-tabs-audited-v2/page.tsx`
- [ ] Route `/upload-idle-audited-v2` — `app/upload-idle-audited-v2/page.tsx`
- [ ] Route `/upload-dragover` — `app/upload-dragover/page.tsx`
- [ ] Route `/upload-dragover-audited-v2` — `app/upload-dragover-audited-v2/page.tsx`
- [ ] Route `/chat-document-upload-inline` — `app/chat-document-upload-inline/page.tsx`
- [ ] Route `/matrix-login-modal-audited-state` — `app/matrix-login-modal-audited-state/page.tsx`
- [ ] Route `/compare-modified-block-expanded` — `app/compare-modified-block-expanded/page.tsx`
- [ ] Route `/upload-dragover-audited-` — `app/upload-dragover-audited-/page.tsx`
- [ ] Route `/settings-compliance-governance-audited-` — `app/settings-compliance-governance-audited-/page.tsx`
- [ ] Route `/upload-error-audited-v2` — `app/upload-error-audited-v2/page.tsx`
- [ ] Route `/upload-file-selected` — `app/upload-file-selected/page.tsx`
- [ ] Route `/matrix-login-modal-audited-state-v2` — `app/matrix-login-modal-audited-state-v2/page.tsx`
- [ ] Route `/search-query-entered` — `app/search-query-entered/page.tsx`
- [ ] Route `/mobile-matrix-login-modal-audited-v2` — `app/mobile-matrix-login-modal-audited-v2/page.tsx`
- [ ] Route `/matrix-login-modal-gdpr-consent-missing` — `app/matrix-login-modal-gdpr-consent-missing/page.tsx`
- [ ] Route `/upload-error-audited-` — `app/upload-error-audited-/page.tsx`
- [ ] Route `/compare-side-by-side` — `app/compare-side-by-side/page.tsx`
- [ ] Route `/matrix-login-modal-redirect-back` — `app/matrix-login-modal-redirect-back/page.tsx`
- [ ] Route `/mobile-compare-tabs` — `app/mobile-compare-tabs/page.tsx`
- [ ] Route `/upload-processing-ocr-audited-v2` — `app/upload-processing-ocr-audited-v2/page.tsx`
- [ ] Route `/compare-side-by-side-audited-v2` — `app/compare-side-by-side-audited-v2/page.tsx`
- [ ] Route `/settings-data-mapping-audited-` — `app/settings-data-mapping-audited-/page.tsx`
- [ ] Route `/compare-inline-diff` — `app/compare-inline-diff/page.tsx`
- [ ] Route `/01-current-ui-reference` — `app/01-current-ui-reference/page.tsx`
- [ ] Route `/translation-ready-to-translate-audited-` — `app/translation-ready-to-translate-audited-/page.tsx`
- [ ] Route `/settings-accessibility-ui` — `app/settings-accessibility-ui/page.tsx`
- [ ] Route `/translation-truncated-warning-audited-` — `app/translation-truncated-warning-audited-/page.tsx`
- [ ] Route `/compare-inline-diff-audited-v2` — `app/compare-inline-diff-audited-v2/page.tsx`
- [ ] Route `/core-components` — `app/core-components/page.tsx`
- [ ] Route `/translation-ready-to-translate` — `app/translation-ready-to-translate/page.tsx`
- [ ] Route `/mobile-search-results` — `app/mobile-search-results/page.tsx`
- [ ] Route `/upload-processing-ocr` — `app/upload-processing-ocr/page.tsx`
- [ ] Route `/search-results-complete` — `app/search-results-complete/page.tsx`
- [ ] Route `/translation-failed` — `app/translation-failed/page.tsx`
- [ ] Route `/translation-truncated-warning` — `app/translation-truncated-warning/page.tsx`
- [ ] Route `/search-empty` — `app/search-empty/page.tsx`
- [ ] Route `/chat-data-components` — `app/chat-data-components/page.tsx`
- [ ] Route `/search-query-entered-audited-` — `app/search-query-entered-audited-/page.tsx`
- [ ] Route `/settings-accessibility-ui-audited-` — `app/settings-accessibility-ui-audited-/page.tsx`
- [ ] Route `/matrix-login-modal-default` — `app/matrix-login-modal-default/page.tsx`
- [ ] Route `/translation-failed-audited-` — `app/translation-failed-audited-/page.tsx`
- [ ] Route `/compare-side-by-side-audited-v4` — `app/compare-side-by-side-audited-v4/page.tsx`
- [ ] Route `/chat-empty-logged-in` — `app/chat-empty-logged-in/page.tsx`
- [ ] Route `/settings-profile-security-audited-v2` — `app/settings-profile-security-audited-v2/page.tsx`
- [ ] Route `/search-no-results` — `app/search-no-results/page.tsx`
- [ ] Route `/mobile-matrix-login-modal` — `app/mobile-matrix-login-modal/page.tsx`
- [ ] Route `/exchange-create-room` — `app/exchange-create-room/page.tsx`
- [ ] Route `/00-cover-traceability` — `app/00-cover-traceability/page.tsx`
- [ ] Route `/settings-compliance-governance` — `app/settings-compliance-governance/page.tsx`
- [ ] Route `/mobile-matrix-login-modal-audited-` — `app/mobile-matrix-login-modal-audited-/page.tsx`
- [ ] Route `/mobile-compare-tabs-audited-` — `app/mobile-compare-tabs-audited-/page.tsx`
- [ ] Route `/settings-data-mapping` — `app/settings-data-mapping/page.tsx`
- [ ] Route `/upload-uploading-audited-v2` — `app/upload-uploading-audited-v2/page.tsx`

For each route: run the dev server, open the page in a browser, and compare it visually
against the source HTML rendered directly in a browser. Fix any layout, spacing, color,
or content discrepancies by consulting the source HTML — not by guessing.

### Step 6 — Tailwind theme

Stitch theme extracted to `tailwind.config.js`. Verify colors render correctly.

⚠️ Color token conflicts detected (see warnings above). Reconcile in `tailwind.config.js` using `stitch-source/` as reference.

### Step 7 — Replace placeholder images

All `src` and `backgroundImage` URLs pointing to `lh3.googleusercontent.com` are
temporary Stitch preview links. Replace with real assets in `/public` or a CDN.

### Step 8 — Add `'use client'` where needed

Any component using `useState`, `useEffect`, event handlers (`onClick`, `onChange`, etc.) or browser APIs needs `'use client';` as its **first line**. The converter added it where events were detected — verify manually.

### Step 9 — Component props (optional polish)

All components have empty `interface ComponentNameProps {}`. After the build passes,
add typed props for configurable values: heading text, image URLs, link targets, etc.

---

## All Components (675 total)

- `components/TopNavBar.tsx`
- `components/SideNavBarHiddenOnSmallVisibleOnMD.tsx`
- `components/MainContent.tsx`
- `components/Section1.tsx`
- `components/Section2.tsx`
- `components/Section3.tsx`
- `components/Section4.tsx`
- `components/Section5.tsx`
- `components/BottomNavBarVisibleOnMobile.tsx`
- `components/SideNavBarAnchor.tsx`
- `components/MainCanvas.tsx`
- `components/TopNavBarAnchor.tsx`
- `components/SyncScrollIndicator.tsx`
- `components/ToolInfoHeader.tsx`
- `components/HeaderToggles.tsx`
- `components/StatisticsHeader.tsx`
- `components/SideBySideCanvas.tsx`
- `components/LeftPanel.tsx`
- `components/RightPanel.tsx`
- `components/FooterInteractionBar.tsx`
- `components/SideNavBarAnchorUploadUploading.tsx`
- `components/MainContentArea.tsx`
- `components/TopNavBarAnchorUploadUploading.tsx`
- `components/MainCanvasUploadUploading.tsx`
- `components/BadgesHeader.tsx`
- `components/Breadcrumb.tsx`
- `components/UploadSectionBentoStyleFocus.tsx`
- `components/FileUploadCard.tsx`
- `components/IconAndVisual.tsx`
- `components/Metadata.tsx`
- `components/ProgressBarIndeterminateAsRequested.tsx`
- `components/InformationalCardsContextual.tsx`
- `components/SideNavBarAnchorCompareSourceOnly.tsx`
- `components/TopNavBarAnchorCompareSourceOnly.tsx`
- `components/MainContentCompareSourceOnly.tsx`
- `components/BreadcrumbsNavigationContext.tsx`
- `components/BentoGridLayout.tsx`
- `components/Left.tsx`
- `components/Right.tsx`
- `components/HeaderInfo.tsx`
- `components/DocumentBody.tsx`
- `components/TopNavBarChatEmptyLoggedOut.tsx`
- `components/SideNavBar.tsx`
- `components/MainContentCanvas.tsx`
- `components/EmptyChatCenterContent.tsx`
- `components/FooterComposerArea.tsx`
- `components/TopAppBar.tsx`
- `components/MainContentCanvasMobileChatWithResponse.tsx`
- `components/StatusIndicatorMobile.tsx`
- `components/UserQuestion.tsx`
- `components/AssistantResponseProfessionalCardLayout.tsx`
- `components/KeyPoints.tsx`
- `components/SourceCitation.tsx`
- `components/ActionRow.tsx`
- `components/ChatInputAreaTaskFocused.tsx`
- `components/BottomNavBar.tsx`
- `components/TopNavigationShellSuppressed.tsx`
- `components/LoginContainer.tsx`
- `components/ModalHeader.tsx`
- `components/SecurityBadge.tsx`
- `components/Form.tsx`
- `components/MatrixID.tsx`
- `components/Password.tsx`
- `components/AccountTypeDropdown.tsx`
- `components/FooterLinks.tsx`
- `components/DecorativeInfoCardsBentoStyleBackgroundContext.tsx`
- `components/GlobalFooter.tsx`
- `components/SideNavBarAuthority.tsx`
- `components/TopNavBarAuthority.tsx`
- `components/ContentCanvas.tsx`
- `components/SuccessToastStatusArea.tsx`
- `components/MainDualPanelViewer.tsx`
- `components/LeftPanelTranslationCompleteDEToEN.tsx`
- `components/PageVisualIndicator.tsx`
- `components/RightPanelTranslationCompleteDEToEN.tsx`
- `components/SubtleBackgroundOverlayLogo.tsx`
- `components/FooterMeta.tsx`
- `components/SideNavBarAnchorUploadUploadingAudited.tsx`
- `components/TopNavBarAnchorUploadUploadingAudited.tsx`
- `components/MainCanvasUploadUploadingAudited.tsx`
- `components/ProgressBarIndeterminateAsRequestedUploadUploadingAudited.tsx`
- `components/TopAppBarMobileUploadIdle.tsx`
- `components/WelcomeHeader.tsx`
- `components/LargeTapToUploadArea.tsx`
- `components/RecentUploadsSection.tsx`
- `components/DocumentRow1.tsx`
- `components/DocumentRow2.tsx`
- `components/DocumentRow3.tsx`
- `components/StatusCard.tsx`
- `components/TopAppBarMobileUploadComplete.tsx`
- `components/MainContentCanvasMobileUploadComplete.tsx`
- `components/SuccessHeader.tsx`
- `components/DocumentBentoCard.tsx`
- `components/OCRStats.tsx`
- `components/DocumentPreviewPlaceholder.tsx`
- `components/ThumbReachablePrimaryActions.tsx`
- `components/MatrixStatusMetadata.tsx`
- `components/SuccessAnimationSubtleBackgroundEffect.tsx`
- `components/SidebarNavigation.tsx`
- `components/MainContentAreaExchangeSendDocument.tsx`
- `components/TopNavBarExchangeSendDocument.tsx`
- `components/DocumentPreviewCanvasBackgroundContext.tsx`
- `components/SuccessOverlayModalTHEMAINFOCUS.tsx`
- `components/HighConfidenceIndicator.tsx`
- `components/LinkToRoom.tsx`
- `components/Actions.tsx`
- `components/NotificationToastSecondaryFeedback.tsx`
- `components/BottomNavBarMobileOnly.tsx`
- `components/TopNavBarAnchorCompareSideBySide.tsx`
- `components/LeftPanelCompareSideBySide.tsx`
- `components/RepeatedBlocks.tsx`
- `components/RightPanelCompareSideBySide.tsx`
- `components/SideNavBarAnchorUploadComplete.tsx`
- `components/TopNavBarAnchorUploadComplete.tsx`
- `components/MainContentAreaUploadComplete.tsx`
- `components/ContextualBadges.tsx`
- `components/SuccessStatePanelBentoInspiredLayout.tsx`
- `components/MainHeaderStatusCard.tsx`
- `components/PrimarySecondaryActions.tsx`
- `components/MetricsSideGrid.tsx`
- `components/Metric.tsx`
- `components/DocumentPreviewSection.tsx`
- `components/AtmosphericCornerAccent.tsx`
- `components/TopNavBarJSONAnchor.tsx`
- `components/SideNavBarJSONAnchor.tsx`
- `components/MainContentCanvasSearchStreamingFirstResult.tsx`
- `components/QueryHeader.tsx`
- `components/BentoResultArea.tsx`
- `components/ResultCard1.tsx`
- `components/StreamingLoadingState.tsx`
- `components/ContextualToolsFloatingIfNeededButHereFixedAtBottomOfContent.tsx`
- `components/MobileBottomNavigationJSONAnchorLogic.tsx`
- `components/TopNavBarShell.tsx`
- `components/SideNavBarShell.tsx`
- `components/MainContentAreaTranslationCompleteENToFR.tsx`
- `components/BreadcrumbsUtilityRow.tsx`
- `components/BentoLayoutWorkbench.tsx`
- `components/LeftPanelTranslationCompleteENToFR.tsx`
- `components/RightPanelTranslationCompleteENToFR.tsx`
- `components/ContextBarBottom.tsx`
- `components/TopAppBarMobileTranslationViewerTabs.tsx`
- `components/MainContentMobileTranslationViewerTabs.tsx`
- `components/StackedMetadataHeader.tsx`
- `components/TabbedNavigation.tsx`
- `components/TranslationViewCanvas.tsx`
- `components/EnglishTargetActive.tsx`
- `components/GermanSourceHidden.tsx`
- `components/TopAppBarMobileChatEmpty.tsx`
- `components/MainContentCanvasMobileChatEmpty.tsx`
- `components/StatusIndicatorLoggedOut.tsx`
- `components/CenteredEmptyStateSuggestions.tsx`
- `components/SuggestedQueries.tsx`
- `components/FloatingChatInputWrapper.tsx`
- `components/TopNavBarSearchStreamingFirstResultAudited.tsx`
- `components/SideNavBarSearchStreamingFirstResultAudited.tsx`
- `components/MainContentCanvasSearchStreamingFirstResultAudited.tsx`
- `components/QueryHeaderSearchBarFix.tsx`
- `components/ResultCard1SearchStreamingFirstResultAudited.tsx`
- `components/ContextualTools.tsx`
- `components/MobileBottomNavigation.tsx`
- `components/LeftPanelTranslationCompleteDEToENAudited.tsx`
- `components/RightPanelTranslationCompleteDEToENAudited.tsx`
- `components/TopNavigationBarSharedComponent.tsx`
- `components/SideNavigationBarSharedComponent.tsx`
- `components/MainContentAreaTranslationTranslating.tsx`
- `components/BreadcrumbTaskInfo.tsx`
- `components/TranslationWorkspace.tsx`
- `components/LeftPanelTranslationTranslating.tsx`
- `components/RightPanelTranslationTranslating.tsx`
- `components/LargeSpinnerStatus.tsx`
- `components/SkeletonLoaders.tsx`
- `components/FooterMetadata.tsx`
- `components/TopNavBarCompareSourceOnly.tsx`
- `components/SideNavBarCompareSourceOnly.tsx`
- `components/MainWorkspace.tsx`
- `components/ContextHeader.tsx`
- `components/StatisticsRibbon.tsx`
- `components/DocumentCanvas.tsx`
- `components/A4Simulation.tsx`
- `components/LegalFinePrintPlaceholder.tsx`
- `components/DiffAnnotationsOnSidebarLikePositioning.tsx`
- `components/FloatingActionButton.tsx`
- `components/MobileNavigationBarHiddenOnDesktop.tsx`
- `components/TopNavBarShellSettingsProfileSecurity.tsx`
- `components/SideNavBarShellSettingsProfileSecurity.tsx`
- `components/MainCanvasSettingsProfileSecurity.tsx`
- `components/Section1SettingsProfileSecurity.tsx`
- `components/Section2SettingsProfileSecurity.tsx`
- `components/MatrixE2EE.tsx`
- `components/Section3SettingsProfileSecurity.tsx`
- `components/ContextualFooterHelpLinkOnly.tsx`
- `components/TopAppBarMobileCompareTabsAuditedV3.tsx`
- `components/StickyStatsPanel.tsx`
- `components/TabbedNavigationMobileCompareTabsAuditedV3.tsx`
- `components/DiffContentArea.tsx`
- `components/ContextBlock.tsx`
- `components/InlineDiffBlock.tsx`
- `components/BentoCardStyle.tsx`
- `components/AnotherDiffExample.tsx`
- `components/TopAppBarMobileCompareTabsAuditedV2.tsx`
- `components/TabbedNavigationMobileCompareTabsAuditedV2.tsx`
- `components/TopNavBarSearchResultsCompleteAudited.tsx`
- `components/SideNavBarSearchResultsCompleteAudited.tsx`
- `components/MainContentAreaSearchResultsCompleteAudited.tsx`
- `components/SearchBoxAndStatus.tsx`
- `components/ResultsGrid.tsx`
- `components/ResultCard1OriginalBadge.tsx`
- `components/ResultCard2TranslatedBadge.tsx`
- `components/ResultCard3.tsx`
- `components/Pagination.tsx`
- `components/RightSidePanel.tsx`
- `components/MobileBottomNavBar.tsx`
- `components/SideNavBarLegalWorkspace.tsx`
- `components/MainContentAreaChatWithResponse.tsx`
- `components/TopAppBarChatWithResponse.tsx`
- `components/ChatCanvas.tsx`
- `components/ChatHeader.tsx`
- `components/Conversation.tsx`
- `components/UserMessage.tsx`
- `components/AssistantResponse.tsx`
- `components/CitationCard.tsx`
- `components/InteractionChips.tsx`
- `components/FollowUpSuggestedQuestions.tsx`
- `components/ComposerArea.tsx`
- `components/MainContentAreaTranslationTranslatingAudited.tsx`
- `components/LeftPanelTranslationTranslatingAudited.tsx`
- `components/RightPanelTranslationTranslatingAudited.tsx`
- `components/TopNavBarCompareInlineDiffAudited.tsx`
- `components/SideNavBarCompareInlineDiffAudited.tsx`
- `components/MainContentAreaCompareInlineDiffAudited.tsx`
- `components/ControlsHeader.tsx`
- `components/DiffCanvas.tsx`
- `components/MetaSection.tsx`
- `components/DocumentContentContainer.tsx`
- `components/DataTableIntegration.tsx`
- `components/FooterStatsLegend.tsx`
- `components/FloatingAction.tsx`
- `components/SideNavBarShellComponent.tsx`
- `components/TopNavBarShellComponent.tsx`
- `components/MainContentAreaUploadIdleAudited.tsx`
- `components/HeaderSection.tsx`
- `components/Badges.tsx`
- `components/BentoGridLayoutUploadIdleAudited.tsx`
- `components/LanguageSelectionColumn.tsx`
- `components/InfoCard.tsx`
- `components/MainUploadZoneColumn.tsx`
- `components/DragAndDropZone.tsx`
- `components/FormControlsButtons.tsx`
- `components/SecondaryDataVisualizationContextual.tsx`
- `components/TopNavBarSearchError.tsx`
- `components/SideNavBarSearchError.tsx`
- `components/MainContentAreaSearchError.tsx`
- `components/SearchQueryStatusBadge.tsx`
- `components/ErrorStateContainerEnterpriseModern.tsx`
- `components/MainErrorCard.tsx`
- `components/SideInfoBentoGrid.tsx`
- `components/ResourceCard.tsx`
- `components/VisualContextPlaceholder.tsx`
- `components/SuggestedActions.tsx`
- `components/FooterStatusBar.tsx`
- `components/MainContentCanvasMatrixLoginModalHomeserverEntry.tsx`
- `components/EntryModalContainer.tsx`
- `components/BrandLogoArea.tsx`
- `components/HeaderText.tsx`
- `components/SelectionForm.tsx`
- `components/ActionGroup.tsx`
- `components/Divider.tsx`
- `components/SecondaryPath.tsx`
- `components/DecorativeInfoCardsBentoStyle.tsx`
- `components/Footer.tsx`
- `components/TopNavBarShellSettingsProfileSecurityAudited.tsx`
- `components/SideNavBarShellSettingsProfileSecurityAudited.tsx`
- `components/MainCanvasSettingsProfileSecurityAudited.tsx`
- `components/Section1SettingsProfileSecurityAudited.tsx`
- `components/Section2SettingsProfileSecurityAudited.tsx`
- `components/Section3SettingsProfileSecurityAudited.tsx`
- `components/MainContentAreaUploadIdle.tsx`
- `components/BentoGridLayoutUploadIdle.tsx`
- `components/LanguageSelectionColumnUploadIdle.tsx`
- `components/SideNavBarAuthoritySource.tsx`
- `components/MainContentAreaUploadProcessingOCRAudited.tsx`
- `components/TopNavBarAuthoritySource.tsx`
- `components/MainWorkspaceUploadProcessingOCRAudited.tsx`
- `components/StatusBadgesHeader.tsx`
- `components/ProcessingCanvas.tsx`
- `components/MainCard.tsx`
- `components/CardHeader.tsx`
- `components/ProcessingVisualBody.tsx`
- `components/BackgroundMesh.tsx`
- `components/CircularSpinnerFileIcon.tsx`
- `components/InnerPulse.tsx`
- `components/FloatingDataBits.tsx`
- `components/TextFeedback.tsx`
- `components/ProgressBar.tsx`
- `components/CardFooter.tsx`
- `components/Sidebar.tsx`
- `components/MiniPreview.tsx`
- `components/DataPointsExtractedSoFar.tsx`
- `components/AlertBox.tsx`
- `components/TopAppBarMobileTranslationViewerTabsAuditedV2.tsx`
- `components/MainContentMobileTranslationViewerTabsAuditedV2.tsx`
- `components/TabbedNavigationBottomFocused.tsx`
- `components/MainContentAreaUploadIdleAuditedV2.tsx`
- `components/BentoGridLayoutUploadIdleAuditedV2.tsx`
- `components/SideNavBarUploadDragover.tsx`
- `components/MainContentAreaUploadDragover.tsx`
- `components/TopNavBarUploadDragover.tsx`
- `components/DragOverCanvas.tsx`
- `components/StatusBadgesBar.tsx`
- `components/MainDropZone.tsx`
- `components/VisualGuidance.tsx`
- `components/FloatingInteractionIndicator.tsx`
- `components/FooterMetaUploadDragover.tsx`
- `components/SideNavBarUploadDragoverAuditedV2.tsx`
- `components/MainContentAreaUploadDragoverAuditedV2.tsx`
- `components/TopNavBarUploadDragoverAuditedV2.tsx`
- `components/FooterMetaUploadDragoverAuditedV2.tsx`
- `components/PredictedComponent.tsx`
- `components/MainContentCanvasChatDocumentUploadInline.tsx`
- `components/ChatWorkspace.tsx`
- `components/Message.tsx`
- `components/InlineUploadComponent.tsx`
- `components/DropzoneArea.tsx`
- `components/ProgressBarHidden.tsx`
- `components/ChatInputFixedBottom.tsx`
- `components/BlurredBackgroundWorkspaceContent.tsx`
- `components/TopAppBarPlaceholderSuppressedNavInteractionAsPerTask.tsx`
- `components/MainDashboardViewDimmed.tsx`
- `components/SideNavBarPlaceholder.tsx`
- `components/DashboardContent.tsx`
- `components/MockBentoGridBackground.tsx`
- `components/LoginModalOverlay.tsx`
- `components/MatrixIdentityBrandingBackgroundAnimation.tsx`
- `components/AtmosphericShader.tsx`
- `components/ContentArea.tsx`
- `components/InformationBoxHighTrust.tsx`
- `components/ImagePlaceholder.tsx`
- `components/ActionButtons.tsx`
- `components/SecurityFooter.tsx`
- `components/SideNavBarSharedComponent.tsx`
- `components/TopNavBarSharedComponent.tsx`
- `components/MainContentAreaCompareModifiedBlockExpanded.tsx`
- `components/BreadcrumbsAnnotation.tsx`
- `components/BentoGridLayoutCompareModifiedBlockExpanded.tsx`
- `components/LeftColumn.tsx`
- `components/RightColumn.tsx`
- `components/Header.tsx`
- `components/ComparisonGrid.tsx`
- `components/OriginalDE.tsx`
- `components/ProposedEN.tsx`
- `components/ActionsFooter.tsx`
- `components/FloatingChatMiniContextUserMicroInteraction.tsx`
- `components/SideNavBarUploadDragoverAudited.tsx`
- `components/MainContentAreaUploadDragoverAudited.tsx`
- `components/TopNavBarUploadDragoverAudited.tsx`
- `components/FooterMetaUploadDragoverAudited.tsx`
- `components/TopNavBarShellSettingsComplianceGovernanceAudited.tsx`
- `components/SideNavBarShellSettingsComplianceGovernanceAudited.tsx`
- `components/MainCanvasSettingsComplianceGovernanceAudited.tsx`
- `components/WarningBannerConditional.tsx`
- `components/HeaderSectionSettingsComplianceGovernanceAudited.tsx`
- `components/BentoGridLayoutSettingsComplianceGovernanceAudited.tsx`
- `components/Section1SettingsComplianceGovernanceAudited.tsx`
- `components/Section2SettingsComplianceGovernanceAudited.tsx`
- `components/Section3SettingsComplianceGovernanceAudited.tsx`
- `components/SideNavBarAnchorUploadErrorAuditedV2.tsx`
- `components/TopNavBarAnchorUploadErrorAuditedV2.tsx`
- `components/MainContentAreaUploadErrorAuditedV2.tsx`
- `components/SuccessStatePanelBentoInspiredLayoutUploadErrorAuditedV2.tsx`
- `components/SideNavBarSharedComponentUploadFileSelected.tsx`
- `components/MainContentCanvasUploadFileSelected.tsx`
- `components/TopNavBarSharedComponentUploadFileSelected.tsx`
- `components/PageContent.tsx`
- `components/Breadcrumbs.tsx`
- `components/HeaderSectionUploadFileSelected.tsx`
- `components/CentralContent.tsx`
- `components/FileCard.tsx`
- `components/ActionButtonsUploadFileSelected.tsx`
- `components/SupportingInformationBentoGridElements.tsx`
- `components/FooterMetaUploadFileSelected.tsx`
- `components/TopAppBarPlaceholder.tsx`
- `components/AuditedFix2.tsx`
- `components/SimulationOfLoginFieldsToApplyToggleConsistencyFixes.tsx`
- `components/ImagePlaceholderMatrixLoginModalAuditedStateV2.tsx`
- `components/SideNavBarSearchQueryEntered.tsx`
- `components/TopNavBarSearchQueryEntered.tsx`
- `components/MainContentSearchQueryEntered.tsx`
- `components/SearchQueryContainer.tsx`
- `components/BentoGridResultsLoadingState.tsx`
- `components/PrimaryAnalysisCardLoading.tsx`
- `components/AbstractDecorativeElement.tsx`
- `components/SidePanel.tsx`
- `components/SourcesCard.tsx`
- `components/RelatedQueriesCard.tsx`
- `components/QuickActionCard.tsx`
- `components/LowerSection.tsx`
- `components/Placeholder.tsx`
- `components/BottomNavigation.tsx`
- `components/BackgroundContentMockWorkspace.tsx`
- `components/TopAppBarMobileMatrixLoginModalAuditedV2.tsx`
- `components/MatrixLoginModalOverlay.tsx`
- `components/SecurityBannerHeader.tsx`
- `components/Branding.tsx`
- `components/InputGroup.tsx`
- `components/ActionsMobileMatrixLoginModalAuditedV2.tsx`
- `components/FooterMetaMobileMatrixLoginModalAuditedV2.tsx`
- `components/TopAppBarSuppression.tsx`
- `components/BrandAnchor.tsx`
- `components/LoginContainerLevel1Surface.tsx`
- `components/FormSection.tsx`
- `components/GDPRCONSENTERRORSTATE.tsx`
- `components/FooterLinksMatrixLoginModalGDPRConsentMissing.tsx`
- `components/GlobalFooterMatrixLoginModalGDPRConsentMissing.tsx`
- `components/SideNavBarAnchorUploadErrorAudited.tsx`
- `components/TopNavBarAnchorUploadErrorAudited.tsx`
- `components/MainContentAreaUploadErrorAudited.tsx`
- `components/SuccessStatePanelBentoInspiredLayoutUploadErrorAudited.tsx`
- `components/SideNavBarAnchorCompareSideBySide.tsx`
- `components/TopNavBarAnchorCompareSideBySide.tsx`
- `components/MainContentCanvasCompareSideBySide.tsx`
- `components/ComparisonHeader.tsx`
- `components/StatsModeSelector.tsx`
- `components/SplitPanelInterface.tsx`
- `components/LeftPanelCompareSideBySide.tsx`
- `components/RightPanelCompareSideBySide.tsx`
- `components/FooterAnnotation.tsx`
- `components/SubtleBackgroundShaderAnimation.tsx`
- `components/BrandingHeader.tsx`
- `components/IdentityVerificationGraphic.tsx`
- `components/LoadingIndicatorSection.tsx`
- `components/StatusListBentoStyleItems.tsx`
- `components/IndeterminateProgressBar.tsx`
- `components/SecurityFooterMessage.tsx`
- `components/ContextSpecificFooterSimplifiedPerShellRules.tsx`
- `components/SecurityInformationCardFloatingAsymmetricLayout.tsx`
- `components/TopAppBarMobileCompareTabs.tsx`
- `components/TabbedNavigationMobileCompareTabs.tsx`
- `components/InlineDiffBlockMobileCompareTabs.tsx`
- `components/RemovedContent.tsx`
- `components/AddedContent.tsx`
- `components/AnotherDiffExampleMobileCompareTabs.tsx`
- `components/MainContentAreaUploadProcessingOCRAuditedV2.tsx`
- `components/MainWorkspaceUploadProcessingOCRAuditedV2.tsx`
- `components/TopNavBarSettingsDataMappingAudited.tsx`
- `components/SideNavBarSettingsDataMappingAudited.tsx`
- `components/MainContentSettingsDataMappingAudited.tsx`
- `components/SimpleSVGRepresentationOfEUMapPins.tsx`
- `components/PinDublin.tsx`
- `components/PinFrankfurt.tsx`
- `components/PinParis.tsx`
- `components/StaticGraphicPlaceholder.tsx`
- `components/TopNavBarCompareInlineDiff.tsx`
- `components/SideNavBarCompareInlineDiff.tsx`
- `components/MainContentAreaCompareInlineDiff.tsx`
- `components/SidebarNavigation01CurrentUIReference.tsx`
- `components/MainContentArea01CurrentUIReference.tsx`
- `components/TopNavigationBar.tsx`
- `components/AuditBoardGrid.tsx`
- `components/GridLayout.tsx`
- `components/Section101CurrentUIReference.tsx`
- `components/Section201CurrentUIReference.tsx`
- `components/Section301CurrentUIReference.tsx`
- `components/Section401CurrentUIReference.tsx`
- `components/Section501CurrentUIReference.tsx`
- `components/Section6.tsx`
- `components/FinalAnnotation.tsx`
- `components/Footer01CurrentUIReference.tsx`
- `components/TopNavBarTranslationReadyToTranslateAudited.tsx`
- `components/SideNavBarTranslationReadyToTranslateAudited.tsx`
- `components/MainContentCanvasTranslationReadyToTranslateAudited.tsx`
- `components/ToolbarArea.tsx`
- `components/TwoPanelDocumentViewer.tsx`
- `components/LeftPanelTranslationReadyToTranslateAudited.tsx`
- `components/RightPanelTranslationReadyToTranslateAudited.tsx`
- `components/EmptyStatePlaceholderUI.tsx`
- `components/SkeletalStructure.tsx`
- `components/FooterMetaInfo.tsx`
- `components/SidebarNavigationSettingsAccessibilityUI.tsx`
- `components/MainContentCanvasSettingsAccessibilityUI.tsx`
- `components/HeaderSettingsAccessibilityUI.tsx`
- `components/BentoGridLayoutSettingsAccessibilityUI.tsx`
- `components/Section1SettingsAccessibilityUI.tsx`
- `components/Section2SettingsAccessibilityUI.tsx`
- `components/Section3SettingsAccessibilityUI.tsx`
- `components/Section4SettingsAccessibilityUI.tsx`
- `components/LivePreviewPanel.tsx`
- `components/FooterComplianceInfo.tsx`
- `components/VisualIdentityBackgroundElement.tsx`
- `components/SideNavBarTranslationTruncatedWarningAudited.tsx`
- `components/MainContentAreaTranslationTruncatedWarningAudited.tsx`
- `components/TopNavBarTranslationTruncatedWarningAudited.tsx`
- `components/WarningBanner.tsx`
- `components/EditorView.tsx`
- `components/SourcePanelEN.tsx`
- `components/TruncationPoint.tsx`
- `components/TranslationPanelDE.tsx`
- `components/FooterStats.tsx`
- `components/TopNavBarCompareInlineDiffAuditedV2.tsx`
- `components/SideNavBarCompareInlineDiffAuditedV2.tsx`
- `components/MainContentAreaCompareInlineDiffAuditedV2.tsx`
- `components/TopNavBarCoreComponents.tsx`
- `components/SideNavBarCoreComponents.tsx`
- `components/MainCanvasCoreComponents.tsx`
- `components/BentoGridLayoutCoreComponents.tsx`
- `components/ButtonsControlsSection.tsx`
- `components/FeedbackAlertsSection.tsx`
- `components/SuccessBanner.tsx`
- `components/WarningBannerCoreComponents.tsx`
- `components/ErrorBanner.tsx`
- `components/FormInputsSection.tsx`
- `components/BadgesIndicatorsSection.tsx`
- `components/HighDensityTableExample.tsx`
- `components/TopNavBarTranslationReadyToTranslate.tsx`
- `components/SideNavBarTranslationReadyToTranslate.tsx`
- `components/MainContentCanvasTranslationReadyToTranslate.tsx`
- `components/LeftPanelTranslationReadyToTranslate.tsx`
- `components/RightPanelTranslationReadyToTranslate.tsx`
- `components/TopAppBarMobileSearchResults.tsx`
- `components/MainContentCanvasMobileSearchResults.tsx`
- `components/SearchInputContext.tsx`
- `components/SearchInsightsSummarySection.tsx`
- `components/SearchResultsList.tsx`
- `components/ResultCard1MobileSearchResults.tsx`
- `components/ResultCard2.tsx`
- `components/ImageAssetInjection.tsx`
- `components/ResultCard3MobileSearchResults.tsx`
- `components/ResultCard4HighDensity.tsx`
- `components/PaginationLoadMore.tsx`
- `components/MainContentAreaUploadProcessingOCR.tsx`
- `components/MainWorkspaceUploadProcessingOCR.tsx`
- `components/TopNavBarSearchResultsComplete.tsx`
- `components/SideNavBarHiddenOnMobile.tsx`
- `components/MainContentAreaSearchResultsComplete.tsx`
- `components/ResultsGridSearchResultsComplete.tsx`
- `components/ResultCard1SearchResultsComplete.tsx`
- `components/ResultCard2SearchResultsComplete.tsx`
- `components/ResultCard4.tsx`
- `components/RightSidePanelContextInfo.tsx`
- `components/SideNavBarTranslationFailed.tsx`
- `components/MainContentAreaTranslationFailed.tsx`
- `components/TopNavBarTranslationFailed.tsx`
- `components/ContextBar.tsx`
- `components/TwoPanelWorkspace.tsx`
- `components/LeftPanelTranslationFailed.tsx`
- `components/RightPanelTranslationFailed.tsx`
- `components/ErrorStateContent.tsx`
- `components/SecondaryStatusInfo.tsx`
- `components/BottomActionBar.tsx`
- `components/SideNavBarTranslationTruncatedWarning.tsx`
- `components/MainContentAreaTranslationTruncatedWarning.tsx`
- `components/TopNavBarTranslationTruncatedWarning.tsx`
- `components/SideNavigationBar.tsx`
- `components/MainContentCanvasSearchEmpty.tsx`
- `components/TopBar.tsx`
- `components/EmptyStateSearchUI.tsx`
- `components/AnnotationBox.tsx`
- `components/CentralContentSearchEmpty.tsx`
- `components/SearchComposerContainer.tsx`
- `components/SuggestedFiltersBentoGridFragments.tsx`
- `components/FooterTechnicalDataLowFiTouch.tsx`
- `components/SidebarNavigationShell.tsx`
- `components/MainContentCanvasChatDataComponents.tsx`
- `components/HeaderChatDataComponents.tsx`
- `components/DynamicLayout.tsx`
- `components/ChatPanelLeft.tsx`
- `components/AIMessageWithCitationResults.tsx`
- `components/CitationSnippet.tsx`
- `components/ResultCard.tsx`
- `components/UserMessageWithAttachment.tsx`
- `components/AttachmentPreview.tsx`
- `components/ChatInputArea.tsx`
- `components/DocumentSidePanelRight.tsx`
- `components/FakeDocumentRender.tsx`
- `components/DocumentContextMetadataPanel.tsx`
- `components/MobileNavigationShell.tsx`
- `components/ModalMatrixLoginOverlayHidden.tsx`
- `components/BackgroundDecorationAtmosphericShader.tsx`
- `components/UsingAPlaceholder.tsx`
- `components/SideNavBarSearchQueryEnteredAudited.tsx`
- `components/TopNavBarSearchQueryEnteredAudited.tsx`
- `components/MainContentSearchQueryEnteredAudited.tsx`
- `components/SearchQueryContainerSearchQueryEnteredAudited.tsx`
- `components/LowerSectionSearchQueryEnteredAudited.tsx`
- `components/SidebarNavigationSettingsAccessibilityUIAudited.tsx`
- `components/MainContentCanvasSettingsAccessibilityUIAudited.tsx`
- `components/HeaderSettingsAccessibilityUIAudited.tsx`
- `components/BentoGridLayoutSettingsAccessibilityUIAudited.tsx`
- `components/Section1SettingsAccessibilityUIAudited.tsx`
- `components/Section2SettingsAccessibilityUIAudited.tsx`
- `components/Section3SettingsAccessibilityUIAudited.tsx`
- `components/Section4SettingsAccessibilityUIAudited.tsx`
- `components/LoginModalOverlayMatrixLoginModalDefault.tsx`
- `components/SideNavBarTranslationFailedAudited.tsx`
- `components/MainContentAreaTranslationFailedAudited.tsx`
- `components/TopNavBarTranslationFailedAudited.tsx`
- `components/LeftPanelTranslationFailedAudited.tsx`
- `components/RightPanelTranslationFailedAudited.tsx`
- `components/SideNavBarShellChatEmptyLoggedIn.tsx`
- `components/MainContentAreaChatEmptyLoggedIn.tsx`
- `components/TopNavBarShellChatEmptyLoggedIn.tsx`
- `components/ChatAreaScrollable.tsx`
- `components/EmptyStateCenterContent.tsx`
- `components/ExamplePromptsBentoLiteStyle.tsx`
- `components/Annotation.tsx`
- `components/ComposerAreaFixedBottom.tsx`
- `components/StatusBadgeIndicator.tsx`
- `components/ComposerMainBox.tsx`
- `components/TopNavBarShellSettingsProfileSecurityAuditedV2.tsx`
- `components/SideNavBarShellSettingsProfileSecurityAuditedV2.tsx`
- `components/MainCanvasSettingsProfileSecurityAuditedV2.tsx`
- `components/Section1SettingsProfileSecurityAuditedV2.tsx`
- `components/Section2SettingsProfileSecurityAuditedV2.tsx`
- `components/Section3SettingsProfileSecurityAuditedV2.tsx`
- `components/TopNavBarSearchNoResults.tsx`
- `components/SideNavBarHiddenOnSmallScreens.tsx`
- `components/MainContentCanvasSearchNoResults.tsx`
- `components/SearchHeader.tsx`
- `components/EmptyStateContent.tsx`
- `components/EmptyStateIllustration.tsx`
- `components/AnimatedAtmosphereViaInlineSVGPulse.tsx`
- `components/SuggestionCard1.tsx`
- `components/SuggestionCard2.tsx`
- `components/ContextInformation.tsx`
- `components/BottomNavBarVisibleOnlyOnMobile.tsx`
- `components/TopAppBarMobileMatrixLoginModal.tsx`
- `components/BrandingHeaderMobileMatrixLoginModal.tsx`
- `components/ActionsMobileMatrixLoginModal.tsx`
- `components/FooterMetaMobileMatrixLoginModal.tsx`
- `components/MainWorkspaceBackgroundDocumentViewerContext.tsx`
- `components/PredictedSideNavBarLockedIdentity.tsx`
- `components/MainContentCanvasTheDocumentViewerBeingOverlaid.tsx`
- `components/TopNavBarPredicted.tsx`
- `components/MockDocumentViewerContentBlurredBackgroundEffect.tsx`
- `components/MODALOVERLAY.tsx`
- `components/ModalHeaderExchangeCreateRoom.tsx`
- `components/ModalBodyForm.tsx`
- `components/RecipientMatrixID.tsx`
- `components/RoomTitle.tsx`
- `components/SecurityConfiguration.tsx`
- `components/AdvancedToggle.tsx`
- `components/ModalFooter.tsx`
- `components/BottomNavBarPredicted.tsx`
- `components/TopNavigationBarSharedComponentReference.tsx`
- `components/HeroSection.tsx`
- `components/VisualTraceabilitySection.tsx`
- `components/TraceabilityFlowchart.tsx`
- `components/Step1.tsx`
- `components/Step2.tsx`
- `components/Step3.tsx`
- `components/Step4.tsx`
- `components/Step5.tsx`
- `components/Step6.tsx`
- `components/DashboardPreviewBentoGrid.tsx`
- `components/ArchitecturalBoardDetails.tsx`
- `components/TopNavBarShellSettingsComplianceGovernance.tsx`
- `components/SideNavBarShellSettingsComplianceGovernance.tsx`
- `components/MainCanvasSettingsComplianceGovernance.tsx`
- `components/HeaderSectionSettingsComplianceGovernance.tsx`
- `components/BentoGridLayoutSettingsComplianceGovernance.tsx`
- `components/Section1SettingsComplianceGovernance.tsx`
- `components/Section2SettingsComplianceGovernance.tsx`
- `components/Section3SettingsComplianceGovernance.tsx`
- `components/TopAppBarMobileMatrixLoginModalAudited.tsx`
- `components/BrandingHeaderMobileMatrixLoginModalAudited.tsx`
- `components/ActionsMobileMatrixLoginModalAudited.tsx`
- `components/TopAppBarMobileCompareTabsAudited.tsx`
- `components/TabbedNavigationMobileCompareTabsAudited.tsx`
- `components/TopNavBarSettingsDataMapping.tsx`
- `components/SideNavBarSettingsDataMapping.tsx`
- `components/MainContentSettingsDataMapping.tsx`
- `components/SideNavBarAnchorUploadUploadingAuditedV2.tsx`
- `components/TopNavBarAnchorUploadUploadingAuditedV2.tsx`
- `components/MainCanvasUploadUploadingAuditedV2.tsx`
- `components/MetadataUploadUploadingAuditedV2.tsx`
- `components/ProgressBarIndeterminateAsRequestedUploadUploadingAuditedV2.tsx`

---

## Source HTML Reference Files

**Always open these when reconstructing broken JSX. They are the ground truth.**

- `stitch-source/10_Design_Tokens.html`
- `stitch-source/Compare___Side_By_Side__Audited__v3.html`
- `stitch-source/Upload___Uploading.html`
- `stitch-source/Compare___Source_Only.html`
- `stitch-source/Chat___Empty_-_Logged_Out.html`
- `stitch-source/Mobile___Chat_With_Response.html`
- `stitch-source/Matrix_Login_Modal___EvidenceEU_Account.html`
- `stitch-source/Translation___Complete_DE_to_EN.html`
- `stitch-source/Upload___Uploading__Audited_.html`
- `stitch-source/Mobile___Upload_Idle.html`
- `stitch-source/Mobile___Upload_Complete.html`
- `stitch-source/Exchange___Send_Document.html`
- `stitch-source/Compare___Side_By_Side.html`
- `stitch-source/Upload___Complete.html`
- `stitch-source/Search___Streaming_First_Result.html`
- `stitch-source/Translation___Complete_EN_to_FR.html`
- `stitch-source/Mobile___Translation_Viewer_Tabs.html`
- `stitch-source/Mobile___Chat_Empty.html`
- `stitch-source/Search___Streaming_First_Result__Audited_.html`
- `stitch-source/Translation___Complete_DE_to_EN__Audited_.html`
- `stitch-source/Translation___Translating.html`
- `stitch-source/Compare___Source_Only.html`
- `stitch-source/Settings___Profile___Security.html`
- `stitch-source/Mobile___Compare_Tabs__Audited__v3.html`
- `stitch-source/Mobile___Compare_Tabs__Audited__v2.html`
- `stitch-source/Search___Results_Complete__Audited_.html`
- `stitch-source/Chat___With_Response.html`
- `stitch-source/Translation___Translating__Audited_.html`
- `stitch-source/Compare___Inline_Diff__Audited_.html`
- `stitch-source/Upload___Idle__Audited_.html`
- `stitch-source/Search___Error.html`
- `stitch-source/Matrix_Login_Modal___Homeserver_Entry.html`
- `stitch-source/Settings___Profile___Security__Audited_.html`
- `stitch-source/Upload___Idle.html`
- `stitch-source/Upload___Processing_OCR__Audited_.html`
- `stitch-source/Mobile___Translation_Viewer_Tabs__Audited__v2.html`
- `stitch-source/Upload___Idle__Audited__v2.html`
- `stitch-source/Upload___Dragover.html`
- `stitch-source/Upload___Dragover__Audited__v2.html`
- `stitch-source/Chat___Document_Upload_Inline.html`
- `stitch-source/Matrix_Login_Modal___Audited_State.html`
- `stitch-source/Compare___Modified_Block_Expanded.html`
- `stitch-source/Upload___Dragover__Audited_.html`
- `stitch-source/Settings___Compliance___Governance__Audited_.html`
- `stitch-source/Upload___Error__Audited__v2.html`
- `stitch-source/Upload___File_Selected.html`
- `stitch-source/Matrix_Login_Modal___Audited_State_v2.html`
- `stitch-source/Search___Query_Entered.html`
- `stitch-source/Mobile___Matrix_Login_Modal__Audited__v2.html`
- `stitch-source/Matrix_Login_Modal___GDPR_Consent_Missing.html`
- `stitch-source/Upload___Error__Audited_.html`
- `stitch-source/Compare___Side_By_Side.html`
- `stitch-source/Matrix_Login_Modal___Redirect_Back.html`
- `stitch-source/Mobile___Compare_Tabs.html`
- `stitch-source/Upload___Processing_OCR__Audited__v2.html`
- `stitch-source/Compare___Side_By_Side__Audited__v2.html`
- `stitch-source/Settings___Data_Mapping__Audited_.html`
- `stitch-source/Compare___Inline_Diff.html`
- `stitch-source/01_Current_UI_Reference.html`
- `stitch-source/Translation___Ready_To_Translate__Audited_.html`
- `stitch-source/Settings___Accessibility___UI.html`
- `stitch-source/Translation___Truncated_Warning__Audited_.html`
- `stitch-source/Compare___Inline_Diff__Audited__v2.html`
- `stitch-source/Core_Components.html`
- `stitch-source/Translation___Ready_To_Translate.html`
- `stitch-source/Mobile___Search_Results.html`
- `stitch-source/Upload___Processing_OCR.html`
- `stitch-source/Search___Results_Complete.html`
- `stitch-source/Translation___Failed.html`
- `stitch-source/Translation___Truncated_Warning.html`
- `stitch-source/Search___Empty.html`
- `stitch-source/Chat___Data_Components.html`
- `stitch-source/Search___Query_Entered__Audited_.html`
- `stitch-source/Settings___Accessibility___UI__Audited_.html`
- `stitch-source/Matrix_Login_Modal___Default.html`
- `stitch-source/Translation___Failed__Audited_.html`
- `stitch-source/Compare___Side_By_Side__Audited__v4.html`
- `stitch-source/Chat___Empty_-_Logged_In.html`
- `stitch-source/Settings___Profile___Security__Audited__v2.html`
- `stitch-source/Search___No_Results.html`
- `stitch-source/Mobile___Matrix_Login_Modal.html`
- `stitch-source/Exchange___Create_Room.html`
- `stitch-source/00_Cover___Traceability.html`
- `stitch-source/Settings___Compliance___Governance.html`
- `stitch-source/Mobile___Matrix_Login_Modal__Audited_.html`
- `stitch-source/Mobile___Compare_Tabs__Audited_.html`
- `stitch-source/Settings___Data_Mapping.html`
- `stitch-source/Upload___Uploading__Audited__v2.html`
