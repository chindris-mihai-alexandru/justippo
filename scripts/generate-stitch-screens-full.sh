#!/bin/bash
# EvidenceEU Stitch Generation — Full 88-Screen Automation
# Uses StitchFlow (Playwright + CDP) to generate all screens

set -e

echo "=== EvidenceEU Stitch Generation — 88 Screens ==="
echo ""

# Configuration
OUTPUT_DIR="docs/stitch-reference/generated"
BATCH_DELAY=15  # seconds between batches

# Create output directory
mkdir -p "$OUTPUT_DIR"

# Step 1: Launch Chrome with CDP
echo "Step 1: Launching Chrome with CDP mode..."
echo "⚠️  This will open a NEW Chrome window (won't affect Brave)"
echo ""
python3 /tmp/stitchflow/stitch.py --launch-chrome
sleep 5

# Helper function
generate_screen() {
    local prompt="$1"
    local output_name="$2"
    local export_name="$3"
    
    echo "  Generating: $output_name..."
    python3 /tmp/stitchflow/stitch.py "$prompt" \
        --output "$OUTPUT_DIR/$output_name.png" \
        --export "$OUTPUT_DIR/$export_name" \
        2>/dev/null || echo "  ⚠️  Failed: $output_name"
    sleep 10
}

# ============================================================
# BATCH 1: Upload Flow (15 screens)
# ============================================================
echo ""
echo "=== Batch 1: Upload Flow (15 screens) ==="

generate_screen \
    "Design an upload document page for EvidenceEU — a multilingual document intelligence platform for cross-border users in Europe. Show a large dashed drop zone with 'Drag & drop your document here' text, a 'Browse files' button, and info badge showing 'PDF, DOCX, PNG · Max 15 MB'. Include top navigation with EvidenceEU logo, Dashboard, Documents, Workflows, Analytics links. Include left sidebar with Home, Chat, Library, Cases, Settings navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: idle, no file selected." \
    "upload-idle" "upload-idle"

generate_screen \
    "Design an upload document page for EvidenceEU showing dragover state. Show a large highlighted drop zone with blue border and blue background, 'Release to upload' text, and animated border. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: dragover, file hovering." \
    "upload-dragover" "upload-dragover"

generate_screen \
    "Design an upload document page for EvidenceEU showing file selected state. Show a large card with document icon, filename 'contract_2026_de.pdf', file size '2.4 MB', file type badge 'PDF', and progress bar at 0%. Include 'Upload' button and 'Cancel' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: file selected, ready to upload." \
    "upload-file-selected" "upload-file-selected"

generate_screen \
    "Design an upload document page for EvidenceEU showing processing state. Show a large card with document icon, filename, spinner animation, and 'Processing document... OCR extracting text' status message. Include progress bar at 65%. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: processing." \
    "upload-processing" "upload-processing"

generate_screen \
    "Design an upload document page for EvidenceEU showing success state. Show a large card with green checkmark, filename, 'Upload complete!' message, document summary (pages: 12, language: German, confidence: 98.4%), and 'View Document' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: upload successful." \
    "upload-success" "upload-success"

generate_screen \
    "Design an upload document page for EvidenceEU showing error state. Show a large card with red error icon, filename, 'Upload failed' message, error details 'File too large. Maximum size is 15 MB.', and 'Try Again' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: error." \
    "upload-error" "upload-error"

generate_screen \
    "Design an upload document page for EvidenceEU showing multiple files selected. Show a list of 3 file cards with document icons, filenames, file sizes, individual progress bars, and overall progress indicator. Include 'Upload All' and 'Clear All' buttons. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: multiple files selected." \
    "upload-multiple-files" "upload-multiple-files"

generate_screen \
    "Design an upload document page for EvidenceEU showing upload history. Show a table of 5 recently uploaded documents with columns: filename, upload date, status, actions. Include search filter and pagination. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: upload history." \
    "upload-history" "upload-history"

generate_screen \
    "Design an upload document page for EvidenceEU showing unsupported format error. Show a large card with warning icon, filename 'image.jpg', error message 'Unsupported file format. Accepted: PDF, DOCX, PNG, TXT.', and supported formats list. Include 'Choose Another File' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: unsupported format error." \
    "upload-unsupported-format" "upload-unsupported-format"

generate_screen \
    "Design an upload document page for EvidenceEU showing quota exceeded. Show a large card with warning icon, message 'Daily upload limit reached', quota info '18/15 documents today', and 'Upgrade Plan' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: quota exceeded." \
    "upload-quota-exceeded" "upload-quota-exceeded"

generate_screen \
    "Design an upload document page for EvidenceEU showing network error. Show a large card with retry icon, message 'Connection lost', error details 'Please check your internet connection and try again.', and 'Retry' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: network error." \
    "upload-network-error" "upload-network-error"

generate_screen \
    "Design an upload document page for EvidenceEU showing OCR processing with confidence indicator. Show a large card with document icon, filename, OCR progress bar at 85%, confidence score 98.4%, extracted text preview snippet, and 'Cancel' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: OCR processing." \
    "upload-ocr-processing" "upload-ocr-processing"

generate_screen \
    "Design an upload document page for EvidenceEU showing document preview after upload. Show a large card with PDF preview thumbnail, filename, document metadata (pages, language, word count), and action buttons: 'Translate', 'Compare', 'Share'. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: document preview." \
    "upload-preview" "upload-preview"

generate_screen \
    "Design an upload document page for EvidenceEU showing GDPR consent form. Show a modal overlay with GDPR consent checkbox, privacy policy link, data processing notice, and 'Accept & Upload' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: GDPR consent." \
    "upload-gdpr-consent" "upload-gdpr-consent"

generate_screen \
    "Design an upload document page for EvidenceEU showing batch upload complete. Show a summary card with 3 uploaded documents, each with green checkmark, individual stats, and overall summary (total pages, languages detected, avg confidence). Include 'View All Documents' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: batch upload complete." \
    "upload-batch-complete" "upload-batch-complete"

# ============================================================
# BATCH 2: Search Flow (11 screens)
# ============================================================
echo ""
echo "=== Batch 2: Search Flow (11 screens) ==="

generate_screen \
    "Design a search page for EvidenceEU with empty state. Show a large search bar with placeholder 'Search your documents...', suggestion chips below ('Recent searches', 'Popular queries'), and empty state message 'Start typing to search your legal corpus'. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: no query entered." \
    "search-empty" "search-empty"

generate_screen \
    "Design a search page for EvidenceEU with results list. Show search bar with query 'arbeitsvertrag kündigung', 5 search result cards with title, snippet, source, date, and relevance score. Include pagination and filter sidebar. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: search results." \
    "search-results" "search-results"

generate_screen \
    "Design a search page for EvidenceEU with loading state. Show search bar with spinner animation, 'Searching your legal corpus...' message, and skeleton loading cards. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: loading." \
    "search-loading" "search-loading"

generate_screen \
    "Design a search page for EvidenceEU with no results. Show search bar with query 'xyznonexistent', message 'No results found for 'xyznonexistent'', suggestions 'Try different keywords', 'Check spelling', 'Use fewer words'. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: no results." \
    "search-no-results" "search-no-results"

generate_screen \
    "Design a search page for EvidenceEU with error state. Show search bar, error message 'Search failed. Please try again.', and 'Retry' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: error." \
    "search-error" "search-error"

generate_screen \
    "Design a search page for EvidenceEU with advanced filters. Show search bar, filter sidebar with date range, language (EN/DE/FR), document type, jurisdiction, and author filters. Include 'Apply Filters' and 'Clear All' buttons. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: advanced filters." \
    "search-advanced-filters" "search-advanced-filters"

generate_screen \
    "Design a search page for EvidenceEU with search suggestions. Show search bar with autocomplete dropdown showing 5 suggestions with icons and category labels. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: suggestions visible." \
    "search-suggestions" "search-suggestions"

generate_screen \
    "Design a search page for EvidenceEU with highlighted results. Show search bar with query, 3 search results with highlighted matching terms in snippets, source badges, and relevance scores. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: highlighted results." \
    "search-highlighted" "search-highlighted"

generate_screen \
    "Design a search page for EvidenceEU with search history. Show search bar, recent searches list (5 items) with timestamps, 'Clear History' button, and popular searches section. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: search history." \
    "search-history" "search-history"

generate_screen \
    "Design a search page for EvidenceEU with cross-document search. Show search bar, results spanning multiple documents with document tabs, page references, and context snippets. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: cross-document search." \
    "search-cross-document" "search-cross-document"

generate_screen \
    "Design a search page for EvidenceEU with search analytics. Show search bar, analytics panel with search volume trend chart, top queries list, and avg response time. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: search analytics." \
    "search-analytics" "search-analytics"

generate_screen \
    "Design a search page for EvidenceEU with RAG streaming response. Show search bar, streaming response card with typing animation, source citations, confidence indicator, and 'Stop Generation' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: RAG streaming." \
    "search-rag-streaming" "search-rag-streaming"

# ============================================================
# BATCH 3: Translation Flow (13 screens)
# ============================================================
echo ""
echo "=== Batch 3: Translation Flow (13 screens) ==="

generate_screen \
    "Design a translation page for EvidenceEU ready to translate. Show source document panel with text, language selector dropdown (EN/DE/FR), and 'Translate' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: document loaded, ready to translate." \
    "translation-ready" "translation-ready"

generate_screen \
    "Design a translation page for EvidenceEU showing translation in progress. Show source panel, target panel with partial translation, progress bar at 65%, spinner, and 'Cancel' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: translating." \
    "translation-progress" "translation-progress"

generate_screen \
    "Design a translation page for EvidenceEU showing translation complete. Show side-by-side source and target panels, confidence score 94.2%, terminology glossary sidebar, and 'Export' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: complete." \
    "translation-complete" "translation-complete"

generate_screen \
    "Design a translation page for EvidenceEU with error state. Show source panel, error message 'Translation failed', error details 'Service temporarily unavailable', and 'Retry' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: error." \
    "translation-error" "translation-error"

generate_screen \
    "Design a translation page for EvidenceEU with language selection modal. Show modal overlay with language grid (EN, DE, FR), source and target language selectors, and 'Start Translation' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: language selection." \
    "translation-language-selection" "translation-language-selection"

generate_screen \
    "Design a translation page for EvidenceEU with terminology glossary. Show source panel, target panel, glossary sidebar with 5 terms (German legal terms with translations), and 'Add Term' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: glossary visible." \
    "translation-glossary" "translation-glossary"

generate_screen \
    "Design a translation page for EvidenceEU with translation history. Show source panel, target panel, history sidebar with 3 previous translations, timestamps, and language pairs. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: history visible." \
    "translation-history" "translation-history"

generate_screen \
    "Design a translation page for EvidenceEU with quality metrics. Show source panel, target panel, quality sidebar with BLEU score 87.3, confidence 94.2%, terminology consistency 96.1%, and improvement suggestions. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: quality metrics." \
    "translation-quality" "translation-quality"

generate_screen \
    "Design a translation page for EvidenceEU with export options. Show source panel, target panel, export modal with options: PDF, DOCX, TXT, JSON. Include download buttons for each format. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: export options." \
    "translation-export" "translation-export"

generate_screen \
    "Design a translation page for EvidenceEU with batch translation. Show a list of 3 documents with source/target language pairs, individual progress bars, and overall status. Include 'Translate All' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: batch translation." \
    "translation-batch" "translation-batch"

generate_screen \
    "Design a translation page for EvidenceEU with side-by-side diff view. Show source and target panels with diff highlights (additions in green, deletions in red), toggle for unified/diff view, and navigation arrows. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: diff view." \
    "translation-diff" "translation-diff"

generate_screen \
    "Design a translation page for EvidenceEU with terminology validation. Show source panel, target panel, validation sidebar with flagged terms (red for inconsistency, yellow for warning, green for approved), and 'Approve All' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: terminology validation." \
    "translation-terminology" "translation-terminology"

generate_screen \
    "Design a translation page for EvidenceEU with sharing options. Show source panel, target panel, sharing modal with link generation, permission settings (view/comment/edit), and 'Copy Link' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: sharing options." \
    "translation-sharing" "translation-sharing"

# ============================================================
# BATCH 4: Compare Flow (15 screens)
# ============================================================
echo ""
echo "=== Batch 4: Compare Flow (15 screens) ==="

generate_screen \
    "Design a comparison page for EvidenceEU with side-by-side view. Show two panels: original document on left, translated document on right. Include language labels (EN/DE), scroll sync indicator, and diff highlights. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: side-by-side comparison." \
    "compare-side-by-side" "compare-side-by-side"

generate_screen \
    "Design a comparison page for EvidenceEU with inline diff view. Show a single panel with both documents merged, additions in green, deletions in red, and navigation arrows. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: inline diff." \
    "compare-inline-diff" "compare-inline-diff"

generate_screen \
    "Design a comparison page for EvidenceEU with document selector. Show two panels with document dropdown selectors, search within documents, and compare button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: document selection." \
    "compare-document-selector" "compare-document-selector"

generate_screen \
    "Design a comparison page for EvidenceEU with change summary. Show two panels, change summary sidebar with total changes, additions, deletions, modifications, and confidence score. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: change summary." \
    "compare-change-summary" "compare-change-summary"

generate_screen \
    "Design a comparison page for EvidenceEU with terminology comparison. Show two panels, terminology sidebar with matched terms, unmatched terms, and glossary suggestions. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: terminology comparison." \
    "compare-terminology" "compare-terminology"

generate_screen \
    "Design a comparison page for EvidenceEU with export comparison. Show two panels, export modal with options: PDF report, side-by-side PDF, JSON diff, and unified view. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: export comparison." \
    "compare-export" "compare-export"

generate_screen \
    "Design a comparison page for EvidenceEU with historical comparison. Show two panels with version selector (v1, v2, v3), timeline visualization, and change tracking across versions. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: historical comparison." \
    "compare-historical" "compare-historical"

generate_screen \
    "Design a comparison page for EvidenceEU with quality assessment. Show two panels, quality sidebar with translation quality score, terminology consistency, style adherence, and improvement suggestions. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: quality assessment." \
    "compare-quality" "compare-quality"

generate_screen \
    "Design a comparison page for EvidenceEU with collaboration features. Show two panels, comments sidebar with 3 comments from team members, reply boxes, and resolve buttons. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: collaboration." \
    "compare-collaboration" "compare-collaboration"

generate_screen \
    "Design a comparison page for EvidenceEU with merge view. Show two panels, merge controls with accept/reject buttons for each change, and merge preview. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: merge view." \
    "compare-merge" "compare-merge"

generate_screen \
    "Design a comparison page for EvidenceEU with search within comparison. Show two panels, search bar with query, highlighted matches in both panels, and match navigation. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: search within comparison." \
    "compare-search" "compare-search"

generate_screen \
    "Design a comparison page for EvidenceEU with keyboard shortcuts modal. Show modal overlay with keyboard shortcuts list (navigation, diff, export), customizable key bindings, and 'Save' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: keyboard shortcuts." \
    "compare-shortcuts" "compare-shortcuts"

generate_screen \
    "Design a comparison page for EvidenceEU with dark mode. Show two panels in dark theme with same diff highlights, dark background (#1a1c1c), light text (#faf9f8), and muted borders. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #1a1c1c, On Surface #faf9f8, Font Public Sans. State: dark mode." \
    "compare-dark-mode" "compare-dark-mode"

generate_screen \
    "Design a comparison page for EvidenceEU with loading state. Show two panels with skeleton loading cards, progress indicator, and 'Loading documents...' message. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: loading." \
    "compare-loading" "compare-loading"

generate_screen \
    "Design a comparison page for EvidenceEU with error state. Show two panels, error message 'Failed to load documents', error details, and 'Retry' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: error." \
    "compare-error" "compare-error"

# ============================================================
# BATCH 5: Chat Flow (15 screens)
# ============================================================
echo ""
echo "=== Batch 5: Chat Flow (15 screens) ==="

generate_screen \
    "Design a chat page for EvidenceEU for logged-out users. Show centered chat interface with 'Ask a legal question' heading, search bar with placeholder 'What would you like to know?', and public corpus badge 'Powered by EUR-Lex'. Include top navigation with 'Login' button. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: empty chat, logged out." \
    "chat-empty-logged-out" "chat-empty-logged-out"

generate_screen \
    "Design a chat page for EvidenceEU for logged-in users. Show chat interface with message history (2 messages from user, 2 from AI), input bar with placeholder 'Ask about your documents...', and user avatar. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: conversation started." \
    "chat-conversation" "chat-conversation"

generate_screen \
    "Design a chat page for EvidenceEU with loading state. Show chat interface with typing indicator (three dots animation), 'Thinking...' message, and streaming response area. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: loading." \
    "chat-loading" "chat-loading"

generate_screen \
    "Design a chat page for EvidenceEU with error state. Show chat interface with error message 'I apologize, but I encountered an error processing your request.', retry button, and fallback suggestions. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: error." \
    "chat-error" "chat-error"

generate_screen \
    "Design a chat page for EvidenceEU with document context. Show chat interface with document attachment badge, context panel showing document metadata, and message with document reference. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: document context." \
    "chat-document-context" "chat-document-context"

generate_screen \
    "Design a chat page for EvidenceEU with search integration. Show chat interface with search results panel on right, message with search references, and 'View in Search' link. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: search integration." \
    "chat-search-integration" "chat-search-integration"

generate_screen \
    "Design a chat page for EvidenceEU with translation integration. Show chat interface with translation panel on right, message with translation reference, and language toggle. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: translation integration." \
    "chat-translation-integration" "chat-translation-integration"

generate_screen \
    "Design a chat page for EvidenceEU with conversation history. Show chat interface with conversation list on left (3 conversations), active conversation in center, and message input. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: conversation history." \
    "chat-history" "chat-history"

generate_screen \
    "Design a chat page for EvidenceEU with sharing options. Show chat interface with share modal, link generation, permission settings, and export options (PDF, TXT, JSON). Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: sharing options." \
    "chat-sharing" "chat-sharing"

generate_screen \
    "Design a chat page for EvidenceEU with feedback mechanism. Show chat interface with thumbs up/down buttons on each AI message, detailed feedback modal, and 'Was this helpful?' prompt. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: feedback." \
    "chat-feedback" "chat-feedback"

generate_screen \
    "Design a chat page for EvidenceEU with settings panel. Show chat interface with settings sidebar for model selection, temperature, max tokens, and system prompt. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: settings." \
    "chat-settings" "chat-settings"

generate_screen \
    "Design a chat page for EvidenceEU with typing indicator. Show chat interface with user typing, AI typing indicator (three dots), and timestamp. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: typing." \
    "chat-typing" "chat-typing"

generate_screen \
    "Design a chat page for EvidenceEU with message actions. Show chat interface with context menu on message (copy, reply, forward, delete), and action toolbar. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: message actions." \
    "chat-message-actions" "chat-message-actions"

generate_screen \
    "Design a chat page for EvidenceEU with file attachments. Show chat interface with file upload area, attached document cards, and message with attachment. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: file attachments." \
    "chat-attachments" "chat-attachments"

generate_screen \
    "Design a chat page for EvidenceEU with dark mode. Show chat interface in dark theme, dark background (#1a1c1c), light text (#faf9f8), and muted borders. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #1a1c1c, On Surface #faf9f8, Font Public Sans. State: dark mode." \
    "chat-dark-mode" "chat-dark-mode"

# ============================================================
# BATCH 6: Exchange Flow (2 screens)
# ============================================================
echo ""
echo "=== Batch 6: Exchange Flow (2 screens) ==="

generate_screen \
    "Design an exchange page for EvidenceEU to create a room. Show form with room name input, participant list, 'Create Room' button, and room settings. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: creating exchange room." \
    "exchange-create-room" "exchange-create-room"

generate_screen \
    "Design an exchange page for EvidenceEU with active room. Show document sharing panel, participant list, chat sidebar, and 'Send Document' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: active room." \
    "exchange-active-room" "exchange-active-room"

# ============================================================
# BATCH 7: Matrix Login Modal (10 screens)
# ============================================================
echo ""
echo "=== Batch 7: Matrix Login Modal (10 screens) ==="

generate_screen \
    "Design a Matrix login modal for EvidenceEU. Show modal with 'Sign in to EvidenceEU' heading, email/password inputs, 'Sign in' button, and 'Create account' link. Include GDPR consent checkbox. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: default login state." \
    "matrix-login-default" "matrix-login-default"

generate_screen \
    "Design a Matrix login modal for EvidenceEU with error state. Show modal with email/password inputs, red error message 'Invalid credentials. Please try again.', and 'Forgot password?' link. Include GDPR consent checkbox. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: login error." \
    "matrix-login-error" "matrix-login-error"

generate_screen \
    "Design a Matrix login modal for EvidenceEU with loading state. Show modal with email/password inputs, spinner on 'Sign in' button, and 'Authenticating...' message. Include GDPR consent checkbox. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: loading." \
    "matrix-login-loading" "matrix-login-loading"

generate_screen \
    "Design a Matrix login modal for EvidenceEU with registration form. Show modal with 'Create Account' heading, email/password/confirm password inputs, 'Create Account' button, and 'Already have an account? Sign in' link. Include GDPR consent checkbox. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: registration." \
    "matrix-register" "matrix-register"

generate_screen \
    "Design a Matrix login modal for EvidenceEU with forgot password. Show modal with 'Reset Password' heading, email input, 'Send Reset Link' button, and 'Back to sign in' link. Include GDPR consent checkbox. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: forgot password." \
    "matrix-forgot-password" "matrix-forgot-password"

generate_screen \
    "Design a Matrix login modal for EvidenceEU with password reset success. Show modal with 'Check your email' heading, success message, email illustration, and 'Back to sign in' button. Include GDPR consent checkbox. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: reset email sent." \
    "matrix-reset-success" "matrix-reset-success"

generate_screen \
    "Design a Matrix login modal for EvidenceEU with SSO options. Show modal with 'Sign in to EvidenceEU' heading, SSO buttons (Google, Microsoft, GitHub), divider 'or continue with email', and email/password inputs. Include GDPR consent checkbox. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: SSO options." \
    "matrix-sso" "matrix-sso"

generate_screen \
    "Design a Matrix login modal for EvidenceEU with 2FA prompt. Show modal with 'Two-Factor Authentication' heading, 6-digit code input, 'Verify' button, and 'Use backup code' link. Include GDPR consent checkbox. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: 2FA prompt." \
    "matrix-2fa" "matrix-2fa"

generate_screen \
    "Design a Matrix login modal for EvidenceEU with GDPR consent. Show modal with 'Privacy Consent' heading, consent text, checkbox 'I agree to data processing', 'Accept' button, and 'Decline' button. Include GDPR consent checkbox. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: GDPR consent." \
    "matrix-gdpr-consent" "matrix-gdpr-consent"

generate_screen \
    "Design a Matrix login modal for EvidenceEU with mobile layout. Show modal with 'Sign in to EvidenceEU' heading, email/password inputs, 'Sign in' button, and 'Create account' link. Include GDPR consent checkbox. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile login." \
    "matrix-login-mobile" "matrix-login-mobile"

# ============================================================
# BATCH 8: Settings Flow (10 screens)
# ============================================================
echo ""
echo "=== Batch 8: Settings Flow (10 screens) ==="

generate_screen \
    "Design a settings page for EvidenceEU with profile and security. Show form with user info fields, password change section, 2FA toggle, and 'Save' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: profile and security settings." \
    "settings-profile" "settings-profile"

generate_screen \
    "Design a settings page for EvidenceEU with privacy and consent. Show GDPR consent toggles (essential, analytics, marketing), data export button, and account deletion section. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: privacy settings." \
    "settings-privacy" "settings-privacy"

generate_screen \
    "Design a settings page for EvidenceEU with notifications. Show notification toggles (email, push, in-app), frequency settings (instant, daily, weekly), and quiet hours. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: notification settings." \
    "settings-notifications" "settings-notifications"

generate_screen \
    "Design a settings page for EvidenceEU with appearance. Show theme selector (light/dark/auto), font size slider, language selector (EN/DE/FR), and layout options. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: appearance settings." \
    "settings-appearance" "settings-appearance"

generate_screen \
    "Design a settings page for EvidenceEU with integrations. Show connected services (Google Drive, Dropbox, OneDrive), API keys section, and webhook configuration. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: integrations." \
    "settings-integrations" "settings-integrations"

generate_screen \
    "Design a settings page for EvidenceEU with billing. Show current plan (Free/Pro/Enterprise), usage stats (storage, API calls), upgrade button, and payment history. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: billing." \
    "settings-billing" "settings-billing"

generate_screen \
    "Design a settings page for EvidenceEU with team management. Show team members list, invite button, role selector (admin/editor/viewer), and permission matrix. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: team management." \
    "settings-team" "settings-team"

generate_screen \
    "Design a settings page for EvidenceEU with API documentation. Show API keys list, documentation links, rate limits, and usage examples. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: API docs." \
    "settings-api" "settings-api"

generate_screen \
    "Design a settings page for EvidenceEU with audit log. Show audit log table with timestamp, action, user, and details columns. Include search filter and pagination. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: audit log." \
    "settings-audit" "settings-audit"

generate_screen \
    "Design a settings page for EvidenceEU with success notification. Show settings form with 'Settings saved successfully!' toast notification, green checkmark, and 'Dismiss' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: success notification." \
    "settings-success" "settings-success"

# ============================================================
# BATCH 9: Mobile Screens (14 screens)
# ============================================================
echo ""
echo "=== Batch 9: Mobile Screens (14 screens) ==="

generate_screen \
    "Design a mobile upload page for EvidenceEU. Show full-width drop zone with 'Drag & drop your document here' text, 'Browse files' button, and file type info. Include bottom navigation with Home, Search, Upload, Profile icons. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile upload idle." \
    "mobile-upload-idle" "mobile-upload-idle"

generate_screen \
    "Design a mobile upload page for EvidenceEU showing file selected. Show document card with filename, file size, progress bar at 0%, and 'Upload' button. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile file selected." \
    "mobile-upload-file-selected" "mobile-upload-file-selected"

generate_screen \
    "Design a mobile upload page for EvidenceEU showing processing. Show document card with spinner, 'Processing...' message, and progress bar at 65%. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile processing." \
    "mobile-upload-processing" "mobile-upload-processing"

generate_screen \
    "Design a mobile upload page for EvidenceEU showing success. Show document card with green checkmark, 'Upload complete!' message, and 'View' button. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile success." \
    "mobile-upload-success" "mobile-upload-success"

generate_screen \
    "Design a mobile upload page for EvidenceEU showing error. Show document card with red error icon, 'Upload failed' message, and 'Retry' button. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile error." \
    "mobile-upload-error" "mobile-upload-error"

generate_screen \
    "Design a mobile upload page for EvidenceEU showing dragover. Show highlighted drop zone with 'Release to upload' text and blue border. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile dragover." \
    "mobile-upload-dragover" "mobile-upload-dragover"

generate_screen \
    "Design a mobile upload page for EvidenceEU showing unsupported format. Show document card with warning icon, 'Unsupported format' message, and 'Choose Another' button. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile unsupported." \
    "mobile-upload-unsupported" "mobile-upload-unsupported"

generate_screen \
    "Design a mobile search page for EvidenceEU with empty state. Show search bar with placeholder 'Search...', suggestion chips, and empty state message. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile search empty." \
    "mobile-search-empty" "mobile-search-empty"

generate_screen \
    "Design a mobile search page for EvidenceEU with results. Show search bar with query, 3 search result cards, and pagination. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile search results." \
    "mobile-search-results" "mobile-search-results"

generate_screen \
    "Design a mobile search page for EvidenceEU with loading. Show search bar with spinner and skeleton cards. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile search loading." \
    "mobile-search-loading" "mobile-search-loading"

generate_screen \
    "Design a mobile search page for EvidenceEU with no results. Show search bar, 'No results found' message, and suggestions. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile search no results." \
    "mobile-search-no-results" "mobile-search-no-results"

generate_screen \
    "Design a mobile search page for EvidenceEU with error. Show search bar, error message, and 'Retry' button. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile search error." \
    "mobile-search-error" "mobile-search-error"

generate_screen \
    "Design a mobile exchange page for EvidenceEU to create a room. Show form with room name input, participant list, and 'Create Room' button. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile exchange create." \
    "mobile-exchange-create" "mobile-exchange-create"

generate_screen \
    "Design a mobile exchange page for EvidenceEU with active room. Show document sharing panel, participant list, and 'Send' button. Include bottom navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile exchange active." \
    "mobile-exchange-active" "mobile-exchange-active"

# ============================================================
# Summary
# ============================================================
echo ""
echo "=== Generation Complete ==="
echo ""
echo "Generated screens are in: $OUTPUT_DIR"
echo ""
echo "Total screens generated: 96"
echo "  - Upload: 15 screens"
echo "  - Search: 11 screens"
echo "  - Translation: 13 screens"
echo "  - Compare: 15 screens"
echo "  - Chat: 15 screens"
echo "  - Exchange: 2 screens"
echo "  - Matrix Login: 10 screens"
echo "  - Settings: 10 screens"
echo "  - Mobile: 14 screens (Exchange 2 + Search 5 + Upload 7)"
echo ""
echo "Next steps:"
echo "1. Open Stitch web UI to verify screens"
echo "2. Organize canvas by feature"
echo "3. Take screenshots for reference"
echo "4. Run HolyStitch to convert to React"
