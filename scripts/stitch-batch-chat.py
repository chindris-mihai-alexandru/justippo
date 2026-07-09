#!/usr/bin/env python3
"""
EvidenceEU Stitch Batch Generator - stays in one project.
Types prompts in the chat box at the bottom.
"""

import time
import os
from playwright.sync_api import sync_playwright

OUTPUT_DIR = "docs/stitch-reference/generated"

# All prompts - each adds a screen to the same canvas
PROMPTS = [
    # === Upload Flow (15) ===
    ("screen-01-upload-idle", "Design an upload document page for EvidenceEU — a multilingual document intelligence platform for cross-border users in Europe. Show a large dashed drop zone with 'Drag & drop your document here' text, a 'Browse files' button, and info badge showing 'PDF, DOCX, PNG · Max 15 MB'. Include top navigation with EvidenceEU logo, Dashboard, Documents, Workflows, Analytics links. Include left sidebar with Home, Chat, Library, Cases, Settings navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: idle, no file selected."),
    ("screen-02-upload-dragover", "Show the dragover state with a highlighted drop zone, blue border, blue background, 'Release to upload' text, and animated border effect"),
    ("screen-03-upload-file-selected", "Show the file selected state with a card displaying document icon, filename 'contract_2026_de.pdf', file size '2.4 MB', PDF badge, progress bar at 0%, and 'Upload' and 'Cancel' buttons"),
    ("screen-04-upload-processing", "Show the processing state with a card displaying document icon, filename, spinner animation, 'Processing document... OCR extracting text' status, and progress bar at 65%"),
    ("screen-05-upload-success", "Show the success state with a card displaying green checkmark, filename, 'Upload complete!' message, document summary (pages: 12, language: German, confidence: 98.4%), and 'View Document' button"),
    ("screen-06-upload-error", "Show the error state with a card displaying red error icon, filename, 'Upload failed' message, error details 'File too large. Maximum size is 15 MB.', and 'Try Again' button"),
    ("screen-07-upload-multiple", "Show multiple files selected with a list of 3 file cards, individual progress bars, overall progress indicator, and 'Upload All' and 'Clear All' buttons"),
    ("screen-08-upload-history", "Show upload history with a table of 5 recently uploaded documents, columns for filename, date, status, actions, search filter, and pagination"),
    ("screen-09-upload-unsupported", "Show unsupported format error with a card displaying warning icon, filename 'image.jpg', error message 'Unsupported file format. Accepted: PDF, DOCX, PNG, TXT.', and 'Choose Another File' button"),
    ("screen-10-upload-quota", "Show quota exceeded with a card displaying warning icon, message 'Daily upload limit reached', quota info '18/15 documents today', and 'Upgrade Plan' button"),
    ("screen-11-upload-network-error", "Show network error with a card displaying retry icon, message 'Connection lost', error details, and 'Retry' button"),
    ("screen-12-upload-ocr", "Show OCR processing with a card displaying document icon, filename, OCR progress bar at 85%, confidence score 98.4%, extracted text preview snippet, and 'Cancel' button"),
    ("screen-13-upload-preview", "Show document preview after upload with a card displaying PDF preview thumbnail, filename, document metadata (pages, language, word count), and action buttons: 'Translate', 'Compare', 'Share'"),
    ("screen-14-upload-gdpr", "Show GDPR consent form as a modal overlay with consent checkbox, privacy policy link, data processing notice, and 'Accept & Upload' button"),
    ("screen-15-upload-batch-complete", "Show batch upload complete with a summary card displaying 3 uploaded documents with green checkmarks, individual stats, overall summary, and 'View All Documents' button"),

    # === Search Flow (11) ===
    ("screen-16-search-empty", "Design a search page with empty state. Show a large search bar with placeholder 'Search your documents...', suggestion chips, and empty state message 'Start typing to search your legal corpus'"),
    ("screen-17-search-results", "Show search results with query 'arbeitsvertrag kündigung', 5 result cards with title, snippet, source, date, relevance score, pagination, and filter sidebar"),
    ("screen-18-search-loading", "Show search loading state with spinner animation, 'Searching your legal corpus...' message, and skeleton loading cards"),
    ("screen-19-search-no-results", "Show no results state with query 'xyznonexistent', message 'No results found', and suggestions 'Try different keywords', 'Check spelling', 'Use fewer words'"),
    ("screen-20-search-error", "Show search error state with error message 'Search failed. Please try again.' and 'Retry' button"),
    ("screen-21-search-advanced-filters", "Show advanced filters with filter sidebar containing date range, language (EN/DE/FR), document type, jurisdiction, and author filters, plus 'Apply Filters' and 'Clear All' buttons"),
    ("screen-22-search-suggestions", "Show search suggestions with autocomplete dropdown displaying 5 suggestions with icons and category labels"),
    ("screen-23-search-highlighted", "Show highlighted results with 3 search results containing highlighted matching terms in snippets, source badges, and relevance scores"),
    ("screen-24-search-history", "Show search history with recent searches list (5 items) with timestamps, 'Clear History' button, and popular searches section"),
    ("screen-25-search-cross-document", "Show cross-document search with results spanning multiple documents, document tabs, page references, and context snippets"),
    ("screen-26-search-rag-streaming", "Show RAG streaming response with streaming card, typing animation, source citations, confidence indicator, and 'Stop Generation' button"),

    # === Translation Flow (13) ===
    ("screen-27-translation-ready", "Design a translation page ready to translate. Show source document panel with text, language selector dropdown (EN/DE/FR), and 'Translate' button"),
    ("screen-28-translation-progress", "Show translation in progress with source panel, target panel with partial translation, progress bar at 65%, spinner, and 'Cancel' button"),
    ("screen-29-translation-complete", "Show translation complete with side-by-side source and target panels, confidence score 94.2%, terminology glossary sidebar, and 'Export' button"),
    ("screen-30-translation-error", "Show translation error with source panel, error message 'Translation failed', error details 'Service temporarily unavailable', and 'Retry' button"),
    ("screen-31-translation-language-selection", "Show language selection modal with language grid (EN, DE, FR), source and target language selectors, and 'Start Translation' button"),
    ("screen-32-translation-glossary", "Show terminology glossary with source panel, target panel, glossary sidebar with 5 German legal terms and translations, and 'Add Term' button"),
    ("screen-33-translation-history", "Show translation history with source panel, target panel, history sidebar with 3 previous translations, timestamps, and language pairs"),
    ("screen-34-translation-quality", "Show quality metrics with source panel, target panel, quality sidebar with BLEU score 87.3, confidence 94.2%, terminology consistency 96.1%, and improvement suggestions"),
    ("screen-35-translation-export", "Show export options with source panel, target panel, export modal with PDF, DOCX, TXT, JSON options, and download buttons"),
    ("screen-36-translation-batch", "Show batch translation with list of 3 documents, source/target language pairs, individual progress bars, overall status, and 'Translate All' button"),
    ("screen-37-translation-diff", "Show side-by-side diff view with source and target panels, diff highlights (green additions, red deletions), toggle for unified/diff view, and navigation arrows"),
    ("screen-38-translation-terminology", "Show terminology validation with source panel, target panel, validation sidebar with flagged terms (red/yellow/green), and 'Approve All' button"),
    ("screen-39-translation-sharing", "Show sharing options with source panel, target panel, sharing modal with link generation, permission settings (view/comment/edit), and 'Copy Link' button"),

    # === Compare Flow (15) ===
    ("screen-40-compare-side-by-side", "Design a comparison page with side-by-side view. Show two panels: original document on left, translated document on right, language labels (EN/DE), scroll sync indicator, and diff highlights"),
    ("screen-41-compare-inline-diff", "Show inline diff view with a single panel, both documents merged, additions in green, deletions in red, and navigation arrows"),
    ("screen-42-compare-document-selector", "Show document selector with two panels, document dropdown selectors, search within documents, and compare button"),
    ("screen-43-compare-change-summary", "Show change summary with two panels, sidebar with total changes, additions, deletions, modifications, and confidence score"),
    ("screen-44-compare-terminology", "Show terminology comparison with two panels, sidebar with matched terms, unmatched terms, and glossary suggestions"),
    ("screen-45-compare-export", "Show export comparison with two panels, export modal with PDF report, side-by-side PDF, JSON diff, and unified view options"),
    ("screen-46-compare-historical", "Show historical comparison with two panels, version selector (v1, v2, v3), timeline visualization, and change tracking across versions"),
    ("screen-47-compare-quality", "Show quality assessment with two panels, quality sidebar with translation quality score, terminology consistency, style adherence, and improvement suggestions"),
    ("screen-48-compare-collaboration", "Show collaboration features with two panels, comments sidebar with 3 comments from team members, reply boxes, and resolve buttons"),
    ("screen-49-compare-merge", "Show merge view with two panels, merge controls with accept/reject buttons for each change, and merge preview"),
    ("screen-50-compare-search", "Show search within comparison with two panels, search bar with query, highlighted matches in both panels, and match navigation"),
    ("screen-51-compare-shortcuts", "Show keyboard shortcuts modal with shortcuts list (navigation, diff, export), customizable key bindings, and 'Save' button"),
    ("screen-52-compare-dark-mode", "Show dark mode comparison with two panels in dark theme, dark background (#1a1c1c), light text (#faf9f8), and muted borders"),
    ("screen-53-compare-loading", "Show loading state with two panels, skeleton loading cards, progress indicator, and 'Loading documents...' message"),
    ("screen-54-compare-error", "Show error state with two panels, error message 'Failed to load documents', error details, and 'Retry' button"),

    # === Chat Flow (15) ===
    ("screen-55-chat-logged-out", "Design a chat page for logged-out users. Show centered chat interface with 'Ask a legal question' heading, search bar with placeholder 'What would you like to know?', and public corpus badge 'Powered by EUR-Lex'. Include 'Login' button in top navigation"),
    ("screen-56-chat-conversation", "Show chat for logged-in users with message history (2 user messages, 2 AI messages), input bar with placeholder 'Ask about your documents...', and user avatar"),
    ("screen-57-chat-loading", "Show chat loading state with typing indicator (three dots animation), 'Thinking...' message, and streaming response area"),
    ("screen-58-chat-error", "Show chat error with error message 'I apologize, but I encountered an error processing your request.', retry button, and fallback suggestions"),
    ("screen-59-chat-document-context", "Show chat with document context, document attachment badge, context panel showing document metadata, and message with document reference"),
    ("screen-60-chat-search-integration", "Show chat with search integration, search results panel on right, message with search references, and 'View in Search' link"),
    ("screen-61-chat-translation-integration", "Show chat with translation integration, translation panel on right, message with translation reference, and language toggle"),
    ("screen-62-chat-history", "Show chat with conversation history, conversation list on left (3 conversations), active conversation in center, and message input"),
    ("screen-63-chat-sharing", "Show chat with sharing options, share modal, link generation, permission settings, and export options (PDF, TXT, JSON)"),
    ("screen-64-chat-feedback", "Show chat with feedback mechanism, thumbs up/down buttons on each AI message, detailed feedback modal, and 'Was this helpful?' prompt"),
    ("screen-65-chat-settings", "Show chat with settings panel, settings sidebar for model selection, temperature, max tokens, and system prompt"),
    ("screen-66-chat-typing", "Show chat with typing indicator, user typing, AI typing indicator (three dots), and timestamp"),
    ("screen-67-chat-message-actions", "Show chat with message actions, context menu on message (copy, reply, forward, delete), and action toolbar"),
    ("screen-68-chat-attachments", "Show chat with file attachments, file upload area, attached document cards, and message with attachment"),
    ("screen-69-chat-dark-mode", "Show chat in dark mode with dark background (#1a1c1c), light text (#faf9f8), and muted borders"),

    # === Exchange Flow (2) ===
    ("screen-70-exchange-create-room", "Design an exchange page to create a room. Show form with room name input, participant list, 'Create Room' button, and room settings"),
    ("screen-71-exchange-active-room", "Show exchange active room with document sharing panel, participant list, chat sidebar, and 'Send Document' button"),

    # === Matrix Login Modal (10) ===
    ("screen-72-matrix-login-default", "Design a Matrix login modal. Show modal with 'Sign in to EvidenceEU' heading, email/password inputs, 'Sign in' button, 'Create account' link, and GDPR consent checkbox"),
    ("screen-73-matrix-login-error", "Show login error modal with email/password inputs, red error message 'Invalid credentials. Please try again.', and 'Forgot password?' link"),
    ("screen-74-matrix-login-loading", "Show login loading modal with email/password inputs, spinner on 'Sign in' button, and 'Authenticating...' message"),
    ("screen-75-matrix-register", "Show registration modal with 'Create Account' heading, email/password/confirm password inputs, 'Create Account' button, and 'Already have an account? Sign in' link"),
    ("screen-76-matrix-forgot-password", "Show forgot password modal with 'Reset Password' heading, email input, 'Send Reset Link' button, and 'Back to sign in' link"),
    ("screen-77-matrix-reset-success", "Show password reset success modal with 'Check your email' heading, success message, email illustration, and 'Back to sign in' button"),
    ("screen-78-matrix-sso", "Show SSO options modal with 'Sign in to EvidenceEU' heading, SSO buttons (Google, Microsoft, GitHub), divider 'or continue with email', and email/password inputs"),
    ("screen-79-matrix-2fa", "Show 2FA modal with 'Two-Factor Authentication' heading, 6-digit code input, 'Verify' button, and 'Use backup code' link"),
    ("screen-80-matrix-gdpr-consent", "Show GDPR consent modal with 'Privacy Consent' heading, consent text, checkbox 'I agree to data processing', 'Accept' button, and 'Decline' button"),
    ("screen-81-matrix-login-mobile", "Show mobile login modal with 'Sign in to EvidenceEU' heading, email/password inputs, 'Sign in' button, and 'Create account' link"),

    # === Settings Flow (10) ===
    ("screen-82-settings-profile", "Design a settings page with profile and security. Show form with user info fields, password change section, 2FA toggle, and 'Save' button"),
    ("screen-83-settings-privacy", "Show privacy settings with GDPR consent toggles (essential, analytics, marketing), data export button, and account deletion section"),
    ("screen-84-settings-notifications", "Show notification settings with toggles (email, push, in-app), frequency settings (instant, daily, weekly), and quiet hours"),
    ("screen-85-settings-appearance", "Show appearance settings with theme selector (light/dark/auto), font size slider, language selector (EN/DE/FR), and layout options"),
    ("screen-86-settings-integrations", "Show integrations settings with connected services (Google Drive, Dropbox, OneDrive), API keys section, and webhook configuration"),
    ("screen-87-settings-billing", "Show billing settings with current plan (Free/Pro/Enterprise), usage stats, upgrade button, and payment history"),
    ("screen-88-settings-team", "Show team management settings with team members list, invite button, role selector (admin/editor/viewer), and permission matrix"),
    ("screen-89-settings-api", "Show API documentation settings with API keys list, documentation links, rate limits, and usage examples"),
    ("screen-90-settings-audit", "Show audit log settings with table containing timestamp, action, user, and details columns, search filter, and pagination"),
    ("screen-91-settings-success", "Show settings success notification with 'Settings saved successfully!' toast, green checkmark, and 'Dismiss' button"),

    # === Mobile Screens (14) ===
    ("screen-92-mobile-upload-idle", "Design a mobile upload page. Show full-width drop zone with 'Drag & drop your document here' text, 'Browse files' button, and file type info. Include bottom navigation with Home, Search, Upload, Profile icons"),
    ("screen-93-mobile-upload-file-selected", "Show mobile file selected with document card, filename, file size, progress bar at 0%, and 'Upload' button. Include bottom navigation"),
    ("screen-94-mobile-upload-processing", "Show mobile processing with document card, spinner, 'Processing...' message, and progress bar at 65%. Include bottom navigation"),
    ("screen-95-mobile-upload-success", "Show mobile success with document card, green checkmark, 'Upload complete!' message, and 'View' button. Include bottom navigation"),
    ("screen-96-mobile-upload-error", "Show mobile error with document card, red error icon, 'Upload failed' message, and 'Retry' button. Include bottom navigation"),
    ("screen-97-mobile-upload-dragover", "Show mobile dragover with highlighted drop zone, 'Release to upload' text, and blue border. Include bottom navigation"),
    ("screen-98-mobile-upload-unsupported", "Show mobile unsupported format with document card, warning icon, 'Unsupported format' message, and 'Choose Another' button. Include bottom navigation"),
    ("screen-99-mobile-search-empty", "Design a mobile search page with empty state. Show search bar with placeholder 'Search...', suggestion chips, and empty state message. Include bottom navigation"),
    ("screen-100-mobile-search-results", "Show mobile search results with search bar, query, 3 result cards, and pagination. Include bottom navigation"),
    ("screen-101-mobile-search-loading", "Show mobile search loading with search bar, spinner, and skeleton cards. Include bottom navigation"),
    ("screen-102-mobile-search-no-results", "Show mobile search no results with search bar, 'No results found' message, and suggestions. Include bottom navigation"),
    ("screen-103-mobile-search-error", "Show mobile search error with search bar, error message, and 'Retry' button. Include bottom navigation"),
    ("screen-104-mobile-exchange-create", "Design a mobile exchange page to create a room. Show form with room name input, participant list, and 'Create Room' button. Include bottom navigation"),
    ("screen-105-mobile-exchange-active", "Show mobile exchange active room with document sharing panel, participant list, and 'Send' button. Include bottom navigation"),
]

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Check which screens are already generated
    existing = set()
    for f in os.listdir(OUTPUT_DIR):
        if f.startswith("screen-") and f.endswith(".png"):
            existing.add(f.replace(".png", ""))
    
    # Filter to only generate missing screens
    to_generate = [(name, prompt) for name, prompt in PROMPTS if name not in existing]
    
    print(f"=== EvidenceEU Stitch Batch Generator ===")
    print(f"Total screens: {len(PROMPTS)}")
    print(f"Already generated: {len(existing)}")
    print(f"To generate: {len(to_generate)}")
    print()
    
    if not to_generate:
        print("All screens already generated!")
        return
    
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp("http://localhost:9222")
        page = browser.contexts[0].pages[0]
        
        print(f"Current URL: {page.url}")
        
        success = 0
        failed = []
        
        for i, (name, prompt) in enumerate(to_generate):
            print(f"\n[{i+1}/{len(to_generate)}] {name}")
            print(f"  Prompt: {prompt[:80]}...")
            
            try:
                # Find the chat input in the iframe
                editor_frame = None
                for frame in page.frames:
                    try:
                        has_ce = frame.evaluate('() => !!document.querySelector("[contenteditable]")')
                        if has_ce:
                            editor_frame = frame
                            break
                    except:
                        pass
                
                if not editor_frame:
                    print("  ❌ Chat input not found")
                    failed.append(name)
                    continue
                
                # Click and type the prompt
                editor_frame.click("[contenteditable]", timeout=3000)
                time.sleep(0.3)
                
                # Clear any existing text
                editor_frame.evaluate("""() => {
                    const el = document.querySelector('[contenteditable]');
                    if (el) {
                        el.focus();
                        el.innerHTML = '';
                    }
                }""")
                time.sleep(0.2)
                
                # Type the prompt
                editor_frame.type("[contenteditable]", prompt, delay=2)
                time.sleep(0.5)
                
                # Submit
                page.keyboard.press("Enter")
                print(f"  ✓ Submitted")
                
                # Wait for generation
                start_time = time.time()
                max_wait = 120  # 2 minutes per screen
                
                while time.time() - start_time < max_wait:
                    time.sleep(5)
                    elapsed = int(time.time() - start_time)
                    
                    try:
                        body = editor_frame.evaluate('() => document.body?.innerText || ""')
                        if "Crafting" in body or "Creating" in body or "Generating" in body:
                            print(f"  ... generating ({elapsed}s)")
                        elif elapsed > 10:
                            # Check if we're done
                            break
                    except:
                        pass
                
                # Take screenshot
                screenshot_path = f"{OUTPUT_DIR}/{name}.png"
                page.screenshot(path=screenshot_path, full_page=True)
                print(f"  ✓ Saved: {screenshot_path}")
                
                success += 1
                time.sleep(2)  # Brief pause between screens
                
            except Exception as e:
                print(f"  ❌ Error: {e}")
                failed.append(name)
        
        print(f"\n{'='*60}")
        print(f"  COMPLETE: {success}/{len(to_generate)} screens generated")
        if failed:
            print(f"  Failed: {', '.join(failed)}")
        print(f"{'='*60}")

if __name__ == "__main__":
    main()
