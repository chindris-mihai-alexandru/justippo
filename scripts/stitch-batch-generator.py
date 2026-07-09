#!/usr/bin/env python3
"""
EvidenceEU Stitch Batch Generator
Generates all 88 screens via Playwright + CDP.
"""

import time
import sys
from playwright.sync_api import sync_playwright

CDP_URL = "http://localhost:9222"
STITCH_URL = "https://stitch.withgoogle.com"
OUTPUT_DIR = "docs/stitch-reference/generated"

PROMPTS = {
    # === Upload Flow (15) ===
    "upload-idle": "Design an upload document page for EvidenceEU — a multilingual document intelligence platform for cross-border users in Europe. Show a large dashed drop zone with 'Drag & drop your document here' text, a 'Browse files' button, and info badge showing 'PDF, DOCX, PNG · Max 15 MB'. Include top navigation with EvidenceEU logo, Dashboard, Documents, Workflows, Analytics links. Include left sidebar with Home, Chat, Library, Cases, Settings navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: idle, no file selected.",
    "upload-dragover": "Design an upload document page for EvidenceEU showing dragover state. Show a large highlighted drop zone with blue border and blue background, 'Release to upload' text, and animated border. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: dragover, file hovering.",
    "upload-file-selected": "Design an upload document page for EvidenceEU showing file selected state. Show a large card with document icon, filename 'contract_2026_de.pdf', file size '2.4 MB', file type badge 'PDF', and progress bar at 0%. Include 'Upload' button and 'Cancel' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: file selected, ready to upload.",
    "upload-processing": "Design an upload document page for EvidenceEU showing processing state. Show a large card with document icon, filename, spinner animation, and 'Processing document... OCR extracting text' status message. Include progress bar at 65%. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: processing.",
    "upload-success": "Design an upload document page for EvidenceEU showing success state. Show a large card with green checkmark, filename, 'Upload complete!' message, document summary (pages: 12, language: German, confidence: 98.4%), and 'View Document' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: upload successful.",
    "upload-error": "Design an upload document page for EvidenceEU showing error state. Show a large card with red error icon, filename, 'Upload failed' message, error details 'File too large. Maximum size is 15 MB.', and 'Try Again' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: error.",
    "upload-multiple": "Design an upload document page for EvidenceEU showing multiple files selected. Show a list of 3 file cards with document icons, filenames, file sizes, individual progress bars, and overall progress indicator. Include 'Upload All' and 'Clear All' buttons. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: multiple files selected.",
    "upload-history": "Design an upload document page for EvidenceEU showing upload history. Show a table of 5 recently uploaded documents with columns: filename, upload date, status, actions. Include search filter and pagination. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: upload history.",
    "upload-unsupported": "Design an upload document page for EvidenceEU showing unsupported format error. Show a large card with warning icon, filename 'image.jpg', error message 'Unsupported file format. Accepted: PDF, DOCX, PNG, TXT.', and supported formats list. Include 'Choose Another File' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: unsupported format error.",
    "upload-quota": "Design an upload document page for EvidenceEU showing quota exceeded. Show a large card with warning icon, message 'Daily upload limit reached', quota info '18/15 documents today', and 'Upgrade Plan' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: quota exceeded.",
    "upload-network-error": "Design an upload document page for EvidenceEU showing network error. Show a large card with retry icon, message 'Connection lost', error details 'Please check your internet connection and try again.', and 'Retry' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: network error.",
    "upload-ocr": "Design an upload document page for EvidenceEU showing OCR processing with confidence indicator. Show a large card with document icon, filename, OCR progress bar at 85%, confidence score 98.4%, extracted text preview snippet, and 'Cancel' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: OCR processing.",
    "upload-preview": "Design an upload document page for EvidenceEU showing document preview after upload. Show a large card with PDF preview thumbnail, filename, document metadata (pages, language, word count), and action buttons: 'Translate', 'Compare', 'Share'. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: document preview.",
    "upload-gdpr": "Design an upload document page for EvidenceEU showing GDPR consent form. Show a modal overlay with GDPR consent checkbox, privacy policy link, data processing notice, and 'Accept & Upload' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: GDPR consent.",
    "upload-batch-complete": "Design an upload document page for EvidenceEU showing batch upload complete. Show a summary card with 3 uploaded documents, each with green checkmark, individual stats, and overall summary (total pages, languages detected, avg confidence). Include 'View All Documents' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: batch upload complete.",

    # === Search Flow (11) ===
    "search-empty": "Design a search page for EvidenceEU with empty state. Show a large search bar with placeholder 'Search your documents...', suggestion chips below ('Recent searches', 'Popular queries'), and empty state message 'Start typing to search your legal corpus'. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: no query entered.",
    "search-results": "Design a search page for EvidenceEU with results list. Show search bar with query 'arbeitsvertrag kündigung', 5 search result cards with title, snippet, source, date, and relevance score. Include pagination and filter sidebar. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: search results.",
    "search-loading": "Design a search page for EvidenceEU with loading state. Show search bar with spinner animation, 'Searching your legal corpus...' message, and skeleton loading cards. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: loading.",
    "search-no-results": "Design a search page for EvidenceEU with no results. Show search bar with query 'xyznonexistent', message 'No results found for xyznonexistent', suggestions 'Try different keywords', 'Check spelling', 'Use fewer words'. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: no results.",
    "search-error": "Design a search page for EvidenceEU with error state. Show search bar, error message 'Search failed. Please try again.', and 'Retry' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: error.",
    "search-advanced-filters": "Design a search page for EvidenceEU with advanced filters. Show search bar, filter sidebar with date range, language (EN/DE/FR), document type, jurisdiction, and author filters. Include 'Apply Filters' and 'Clear All' buttons. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: advanced filters.",
    "search-suggestions": "Design a search page for EvidenceEU with search suggestions. Show search bar with autocomplete dropdown showing 5 suggestions with icons and category labels. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: suggestions visible.",
    "search-highlighted": "Design a search page for EvidenceEU with highlighted results. Show search bar with query, 3 search results with highlighted matching terms in snippets, source badges, and relevance scores. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: highlighted results.",
    "search-history": "Design a search page for EvidenceEU with search history. Show search bar, recent searches list (5 items) with timestamps, 'Clear History' button, and popular searches section. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: search history.",
    "search-cross-document": "Design a search page for EvidenceEU with cross-document search. Show search bar, results spanning multiple documents with document tabs, page references, and context snippets. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: cross-document search.",
    "search-rag-streaming": "Design a search page for EvidenceEU with RAG streaming response. Show search bar, streaming response card with typing animation, source citations, confidence indicator, and 'Stop Generation' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: RAG streaming.",

    # === Translation Flow (13) ===
    "translation-ready": "Design a translation page for EvidenceEU ready to translate. Show source document panel with text, language selector dropdown (EN/DE/FR), and 'Translate' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: document loaded, ready to translate.",
    "translation-progress": "Design a translation page for EvidenceEU showing translation in progress. Show source panel, target panel with partial translation, progress bar at 65%, spinner, and 'Cancel' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: translating.",
    "translation-complete": "Design a translation page for EvidenceEU showing translation complete. Show side-by-side source and target panels, confidence score 94.2%, terminology glossary sidebar, and 'Export' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: complete.",
    "translation-error": "Design a translation page for EvidenceEU with error state. Show source panel, error message 'Translation failed', error details 'Service temporarily unavailable', and 'Retry' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: error.",
    "translation-language-selection": "Design a translation page for EvidenceEU with language selection modal. Show modal overlay with language grid (EN, DE, FR), source and target language selectors, and 'Start Translation' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: language selection.",
    "translation-glossary": "Design a translation page for EvidenceEU with terminology glossary. Show source panel, target panel, glossary sidebar with 5 terms (German legal terms with translations), and 'Add Term' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: glossary visible.",
    "translation-history": "Design a translation page for EvidenceEU with translation history. Show source panel, target panel, history sidebar with 3 previous translations, timestamps, and language pairs. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: history visible.",
    "translation-quality": "Design a translation page for EvidenceEU with quality metrics. Show source panel, target panel, quality sidebar with BLEU score 87.3, confidence 94.2%, terminology consistency 96.1%, and improvement suggestions. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: quality metrics.",
    "translation-export": "Design a translation page for EvidenceEU with export options. Show source panel, target panel, export modal with options: PDF, DOCX, TXT, JSON. Include download buttons for each format. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: export options.",
    "translation-batch": "Design a translation page for EvidenceEU with batch translation. Show a list of 3 documents with source/target language pairs, individual progress bars, and overall status. Include 'Translate All' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: batch translation.",
    "translation-diff": "Design a translation page for EvidenceEU with side-by-side diff view. Show source and target panels with diff highlights (additions in green, deletions in red), toggle for unified/diff view, and navigation arrows. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: diff view.",
    "translation-terminology": "Design a translation page for EvidenceEU with terminology validation. Show source panel, target panel, validation sidebar with flagged terms (red for inconsistency, yellow for warning, green for approved), and 'Approve All' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: terminology validation.",
    "translation-sharing": "Design a translation page for EvidenceEU with sharing options. Show source panel, target panel, sharing modal with link generation, permission settings (view/comment/edit), and 'Copy Link' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: sharing options.",

    # === Compare Flow (15) ===
    "compare-side-by-side": "Design a comparison page for EvidenceEU with side-by-side view. Show two panels: original document on left, translated document on right. Include language labels (EN/DE), scroll sync indicator, and diff highlights. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: side-by-side comparison.",
    "compare-inline-diff": "Design a comparison page for EvidenceEU with inline diff view. Show a single panel with both documents merged, additions in green, deletions in red, and navigation arrows. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: inline diff.",
    "compare-document-selector": "Design a comparison page for EvidenceEU with document selector. Show two panels with document dropdown selectors, search within documents, and compare button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: document selection.",
    "compare-change-summary": "Design a comparison page for EvidenceEU with change summary. Show two panels, change summary sidebar with total changes, additions, deletions, modifications, and confidence score. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: change summary.",
    "compare-terminology": "Design a comparison page for EvidenceEU with terminology comparison. Show two panels, terminology sidebar with matched terms, unmatched terms, and glossary suggestions. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: terminology comparison.",
    "compare-export": "Design a comparison page for EvidenceEU with export comparison. Show two panels, export modal with options: PDF report, side-by-side PDF, JSON diff, and unified view. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: export comparison.",
    "compare-historical": "Design a comparison page for EvidenceEU with historical comparison. Show two panels with version selector (v1, v2, v3), timeline visualization, and change tracking across versions. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: historical comparison.",
    "compare-quality": "Design a comparison page for EvidenceEU with quality assessment. Show two panels, quality sidebar with translation quality score, terminology consistency, style adherence, and improvement suggestions. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: quality assessment.",
    "compare-collaboration": "Design a comparison page for EvidenceEU with collaboration features. Show two panels, comments sidebar with 3 comments from team members, reply boxes, and resolve buttons. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: collaboration.",
    "compare-merge": "Design a comparison page for EvidenceEU with merge view. Show two panels, merge controls with accept/reject buttons for each change, and merge preview. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: merge view.",
    "compare-search": "Design a comparison page for EvidenceEU with search within comparison. Show two panels, search bar with query, highlighted matches in both panels, and match navigation. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: search within comparison.",
    "compare-shortcuts": "Design a comparison page for EvidenceEU with keyboard shortcuts modal. Show modal overlay with keyboard shortcuts list (navigation, diff, export), customizable key bindings, and 'Save' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: keyboard shortcuts.",
    "compare-dark-mode": "Design a comparison page for EvidenceEU with dark mode. Show two panels in dark theme with same diff highlights, dark background (#1a1c1c), light text (#faf9f8), and muted borders. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #1a1c1c, On Surface #faf9f8, Font Public Sans. State: dark mode.",
    "compare-loading": "Design a comparison page for EvidenceEU with loading state. Show two panels with skeleton loading cards, progress indicator, and 'Loading documents...' message. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: loading.",
    "compare-error": "Design a comparison page for EvidenceEU with error state. Show two panels, error message 'Failed to load documents', error details, and 'Retry' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: error.",

    # === Chat Flow (15) ===
    "chat-logged-out": "Design a chat page for EvidenceEU for logged-out users. Show centered chat interface with 'Ask a legal question' heading, search bar with placeholder 'What would you like to know?', and public corpus badge 'Powered by EUR-Lex'. Include top navigation with 'Login' button. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: empty chat, logged out.",
    "chat-conversation": "Design a chat page for EvidenceEU for logged-in users. Show chat interface with message history (2 messages from user, 2 from AI), input bar with placeholder 'Ask about your documents...', and user avatar. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: conversation started.",
    "chat-loading": "Design a chat page for EvidenceEU with loading state. Show chat interface with typing indicator (three dots animation), 'Thinking...' message, and streaming response area. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: loading.",
    "chat-error": "Design a chat page for EvidenceEU with error state. Show chat interface with error message 'I apologize, but I encountered an error processing your request.', retry button, and fallback suggestions. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: error.",
    "chat-document-context": "Design a chat page for EvidenceEU with document context. Show chat interface with document attachment badge, context panel showing document metadata, and message with document reference. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: document context.",
    "chat-search-integration": "Design a chat page for EvidenceEU with search integration. Show chat interface with search results panel on right, message with search references, and 'View in Search' link. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: search integration.",
    "chat-translation-integration": "Design a chat page for EvidenceEU with translation integration. Show chat interface with translation panel on right, message with translation reference, and language toggle. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: translation integration.",
    "chat-history": "Design a chat page for EvidenceEU with conversation history. Show chat interface with conversation list on left (3 conversations), active conversation in center, and message input. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: conversation history.",
    "chat-sharing": "Design a chat page for EvidenceEU with sharing options. Show chat interface with share modal, link generation, permission settings, and export options (PDF, TXT, JSON). Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: sharing options.",
    "chat-feedback": "Design a chat page for EvidenceEU with feedback mechanism. Show chat interface with thumbs up/down buttons on each AI message, detailed feedback modal, and 'Was this helpful?' prompt. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: feedback.",
    "chat-settings": "Design a chat page for EvidenceEU with settings panel. Show chat interface with settings sidebar for model selection, temperature, max tokens, and system prompt. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: settings.",
    "chat-typing": "Design a chat page for EvidenceEU with typing indicator. Show chat interface with user typing, AI typing indicator (three dots), and timestamp. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: typing.",
    "chat-message-actions": "Design a chat page for EvidenceEU with message actions. Show chat interface with context menu on message (copy, reply, forward, delete), and action toolbar. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: message actions.",
    "chat-attachments": "Design a chat page for EvidenceEU with file attachments. Show chat interface with file upload area, attached document cards, and message with attachment. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: file attachments.",
    "chat-dark-mode": "Design a chat page for EvidenceEU with dark mode. Show chat interface in dark theme, dark background (#1a1c1c), light text (#faf9f8), and muted borders. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #1a1c1c, On Surface #faf9f8, Font Public Sans. State: dark mode.",

    # === Exchange Flow (2) ===
    "exchange-create-room": "Design an exchange page for EvidenceEU to create a room. Show form with room name input, participant list, 'Create Room' button, and room settings. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: creating exchange room.",
    "exchange-active-room": "Design an exchange page for EvidenceEU with active room. Show document sharing panel, participant list, chat sidebar, and 'Send Document' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: active room.",

    # === Matrix Login Modal (10) ===
    "matrix-login-default": "Design a Matrix login modal for EvidenceEU. Show modal with 'Sign in to EvidenceEU' heading, email/password inputs, 'Sign in' button, and 'Create account' link. Include GDPR consent checkbox. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: default login state.",
    "matrix-login-error": "Design a Matrix login modal for EvidenceEU with error state. Show modal with email/password inputs, red error message 'Invalid credentials. Please try again.', and 'Forgot password?' link. Include GDPR consent checkbox. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: login error.",
    "matrix-login-loading": "Design a Matrix login modal for EvidenceEU with loading state. Show modal with email/password inputs, spinner on 'Sign in' button, and 'Authenticating...' message. Include GDPR consent checkbox. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: loading.",
    "matrix-register": "Design a Matrix login modal for EvidenceEU with registration form. Show modal with 'Create Account' heading, email/password/confirm password inputs, 'Create Account' button, and 'Already have an account? Sign in' link. Include GDPR consent checkbox. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: registration.",
    "matrix-forgot-password": "Design a Matrix login modal for EvidenceEU with forgot password. Show modal with 'Reset Password' heading, email input, 'Send Reset Link' button, and 'Back to sign in' link. Include GDPR consent checkbox. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: forgot password.",
    "matrix-reset-success": "Design a Matrix login modal for EvidenceEU with password reset success. Show modal with 'Check your email' heading, success message, email illustration, and 'Back to sign in' button. Include GDPR consent checkbox. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: reset email sent.",
    "matrix-sso": "Design a Matrix login modal for EvidenceEU with SSO options. Show modal with 'Sign in to EvidenceEU' heading, SSO buttons (Google, Microsoft, GitHub), divider 'or continue with email', and email/password inputs. Include GDPR consent checkbox. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: SSO options.",
    "matrix-2fa": "Design a Matrix login modal for EvidenceEU with 2FA prompt. Show modal with 'Two-Factor Authentication' heading, 6-digit code input, 'Verify' button, and 'Use backup code' link. Include GDPR consent checkbox. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: 2FA prompt.",
    "matrix-gdpr-consent": "Design a Matrix login modal for EvidenceEU with GDPR consent. Show modal with 'Privacy Consent' heading, consent text, checkbox 'I agree to data processing', 'Accept' button, and 'Decline' button. Include GDPR consent checkbox. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: GDPR consent.",
    "matrix-login-mobile": "Design a Matrix login modal for EvidenceEU with mobile layout. Show modal with 'Sign in to EvidenceEU' heading, email/password inputs, 'Sign in' button, and 'Create account' link. Include GDPR consent checkbox. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile login.",

    # === Settings Flow (10) ===
    "settings-profile": "Design a settings page for EvidenceEU with profile and security. Show form with user info fields, password change section, 2FA toggle, and 'Save' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: profile and security settings.",
    "settings-privacy": "Design a settings page for EvidenceEU with privacy and consent. Show GDPR consent toggles (essential, analytics, marketing), data export button, and account deletion section. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: privacy settings.",
    "settings-notifications": "Design a settings page for EvidenceEU with notifications. Show notification toggles (email, push, in-app), frequency settings (instant, daily, weekly), and quiet hours. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: notification settings.",
    "settings-appearance": "Design a settings page for EvidenceEU with appearance. Show theme selector (light/dark/auto), font size slider, language selector (EN/DE/FR), and layout options. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: appearance settings.",
    "settings-integrations": "Design a settings page for EvidenceEU with integrations. Show connected services (Google Drive, Dropbox, OneDrive), API keys section, and webhook configuration. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: integrations.",
    "settings-billing": "Design a settings page for EvidenceEU with billing. Show current plan (Free/Pro/Enterprise), usage stats (storage, API calls), upgrade button, and payment history. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: billing.",
    "settings-team": "Design a settings page for EvidenceEU with team management. Show team members list, invite button, role selector (admin/editor/viewer), and permission matrix. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: team management.",
    "settings-api": "Design a settings page for EvidenceEU with API documentation. Show API keys list, documentation links, rate limits, and usage examples. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: API docs.",
    "settings-audit": "Design a settings page for EvidenceEU with audit log. Show audit log table with timestamp, action, user, and details columns. Include search filter and pagination. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: audit log.",
    "settings-success": "Design a settings page for EvidenceEU with success notification. Show settings form with 'Settings saved successfully!' toast notification, green checkmark, and 'Dismiss' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: success notification.",

    # === Mobile Screens (14) ===
    "mobile-upload-idle": "Design a mobile upload page for EvidenceEU. Show full-width drop zone with 'Drag & drop your document here' text, 'Browse files' button, and file type info. Include bottom navigation with Home, Search, Upload, Profile icons. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile upload idle.",
    "mobile-upload-file-selected": "Design a mobile upload page for EvidenceEU showing file selected. Show document card with filename, file size, progress bar at 0%, and 'Upload' button. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile file selected.",
    "mobile-upload-processing": "Design a mobile upload page for EvidenceEU showing processing. Show document card with spinner, 'Processing...' message, and progress bar at 65%. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile processing.",
    "mobile-upload-success": "Design a mobile upload page for EvidenceEU showing success. Show document card with green checkmark, 'Upload complete!' message, and 'View' button. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile success.",
    "mobile-upload-error": "Design a mobile upload page for EvidenceEU showing error. Show document card with red error icon, 'Upload failed' message, and 'Retry' button. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile error.",
    "mobile-upload-dragover": "Design a mobile upload page for EvidenceEU showing dragover. Show highlighted drop zone with 'Release to upload' text and blue border. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile dragover.",
    "mobile-upload-unsupported": "Design a mobile upload page for EvidenceEU showing unsupported format. Show document card with warning icon, 'Unsupported format' message, and 'Choose Another' button. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile unsupported.",
    "mobile-search-empty": "Design a mobile search page for EvidenceEU with empty state. Show search bar with placeholder 'Search...', suggestion chips, and empty state message. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile search empty.",
    "mobile-search-results": "Design a mobile search page for EvidenceEU with results. Show search bar with query, 3 search result cards, and pagination. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile search results.",
    "mobile-search-loading": "Design a mobile search page for EvidenceEU with loading. Show search bar with spinner and skeleton cards. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile search loading.",
    "mobile-search-no-results": "Design a mobile search page for EvidenceEU with no results. Show search bar, 'No results found' message, and suggestions. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile search no results.",
    "mobile-search-error": "Design a mobile search page for EvidenceEU with error. Show search bar, error message, and 'Retry' button. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile search error.",
    "mobile-exchange-create": "Design a mobile exchange page for EvidenceEU to create a room. Show form with room name input, participant list, and 'Create Room' button. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile exchange create.",
    "mobile-exchange-active": "Design a mobile exchange page for EvidenceEU with active room. Show document sharing panel, participant list, and 'Send' button. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile exchange active.",
}

def generate_screen(page, prompt, output_name, is_first=False):
    """Generate a single screen."""
    print(f"\n{'='*60}")
    print(f"  {output_name} ({len(PROMPTS)} total)")
    print(f"{'='*60}")
    
    # Navigate to Stitch home
    page.goto(STITCH_URL, wait_until="domcontentloaded")
    time.sleep(5)
    
    # Close any popups
    try:
        page.keyboard.press("Escape")
        time.sleep(0.5)
    except:
        pass
    
    # Find the iframe with the editor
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
        print("  ❌ Editor not found")
        return False
    
    # Select Web platform (if not first screen - it might already be selected)
    try:
        editor_frame.click("text=Web", timeout=3000)
        time.sleep(0.5)
    except:
        pass  # Already on Web or not visible
    
    # Clear existing prompt
    editor_frame.evaluate("""() => {
        const el = document.querySelector('[contenteditable="true"]');
        if (el) {
            el.focus();
            el.innerHTML = '';
            el.dispatchEvent(new InputEvent('input', {bubbles: true}));
        }
    }""")
    time.sleep(0.5)
    
    # Type the prompt
    print(f"  Typing ({len(prompt)} chars)...")
    editor_frame.type("[contenteditable]", prompt, delay=3)
    time.sleep(1)
    
    # Verify input
    typed = editor_frame.evaluate('() => document.querySelector("[contenteditable]")?.innerText || ""')
    pct = int(len(typed) / len(prompt) * 100) if prompt else 100
    print(f"  Input: {len(typed)}/{len(prompt)} chars ({pct}%)")
    
    # Press Enter to submit
    editor_frame.evaluate("""() => {
        const el = document.querySelector('[contenteditable]');
        if (el) el.focus();
    }""")
    time.sleep(0.3)
    page.keyboard.press("Enter")
    print("  ✓ Submitted")
    
    # Wait for project page
    print("  Waiting for generation...")
    for i in range(60):  # 5 minutes
        time.sleep(5)
        elapsed = (i + 1) * 5
        
        if "/projects/" in page.url:
            print(f"  ✓ On project page ({elapsed}s)")
            # Wait for generation to complete
            time.sleep(20)
            break
        
        if elapsed % 30 == 0:
            print(f"  ... {elapsed}s")
    
    # Take screenshot
    screenshot_path = f"{OUTPUT_DIR}/{output_name}.png"
    page.screenshot(path=screenshot_path, full_page=True)
    print(f"  ✓ Screenshot: {screenshot_path}")
    
    return True

def main():
    import os
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Get list of already generated screens
    existing = set()
    for f in os.listdir(OUTPUT_DIR):
        if f.endswith(".png"):
            existing.add(f.replace(".png", ""))
    
    # Filter out already generated
    to_generate = {k: v for k, v in PROMPTS.items() if k not in existing}
    
    print(f"=== EvidenceEU Stitch Batch Generator ===")
    print(f"Total prompts: {len(PROMPTS)}")
    print(f"Already generated: {len(existing)}")
    print(f"To generate: {len(to_generate)}")
    print()
    
    if not to_generate:
        print("All screens already generated!")
        return
    
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP_URL)
        context = browser.contexts[0]
        page = context.pages[0]
        
        success = 0
        failed = []
        
        for i, (name, prompt) in enumerate(to_generate.items()):
            print(f"\n[{i+1}/{len(to_generate)}] Generating: {name}")
            
            try:
                if generate_screen(page, prompt, name, is_first=(i==0)):
                    success += 1
                else:
                    failed.append(name)
            except Exception as e:
                print(f"  ❌ Error: {e}")
                failed.append(name)
            
            # Brief pause between screens
            time.sleep(2)
        
        print(f"\n{'='*60}")
        print(f"  COMPLETE: {success}/{len(to_generate)} generated")
        if failed:
            print(f"  Failed: {', '.join(failed)}")
        print(f"{'='*60}")

if __name__ == "__main__":
    main()
