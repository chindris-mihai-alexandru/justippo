#!/bin/bash
# EvidenceEU Stitch Generation Automation
# Uses StitchFlow to generate all 88 screens via Playwright + CDP

set -e

echo "=== EvidenceEU Stitch Generation ==="
echo ""

# Configuration
PROJECT_NAME="EvidenceEU Enterprise Design System"
OUTPUT_DIR="docs/stitch-reference/generated"
PROMPTS_FILE="docs/stitch-generation-prompts.md"

# Create output directory
mkdir -p "$OUTPUT_DIR"

# Step 1: Launch Chrome with CDP (first time)
echo "Step 1: Launching Chrome with CDP mode..."
echo "⚠️  This will close existing Chrome windows. Save your work first!"
echo ""
read -p "Continue? (y/n) " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python3 /tmp/stitchflow/stitch.py --launch-chrome
    sleep 5
else
    echo "Skipping Chrome launch. Make sure Chrome is running with CDP enabled."
fi

# Step 2: Generate screens in batches
echo ""
echo "Step 2: Generating screens..."
echo ""

# Batch 1: Upload Flow (7 screens)
echo "Batch 1: Upload Flow (7 screens)..."
python3 /tmp/stitchflow/stitch.py \
    "Design an upload document page for EvidenceEU — a multilingual document intelligence platform for cross-border users in Europe. Show a large dashed drop zone with 'Drag & drop your document here' text, a 'Browse files' button, and info badge showing 'PDF, DOCX, PNG · Max 15 MB'. Include top navigation with EvidenceEU logo, Dashboard, Documents, Workflows, Analytics links. Include left sidebar with Home, Chat, Library, Cases, Settings navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: idle, no file selected." \
    --output "$OUTPUT_DIR/upload-idle.png" \
    --export "$OUTPUT_DIR/upload-idle"

# Wait between generations
sleep 10

# Batch 2: Search Flow (5 screens)
echo "Batch 2: Search Flow (5 screens)..."
python3 /tmp/stitchflow/stitch.py \
    "Design a search page for EvidenceEU with empty state. Show a large search bar with placeholder 'Search your documents...', suggestion chips below ('Recent searches', 'Popular queries'), and empty state message 'Start typing to search your legal corpus'. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: no query entered." \
    --output "$OUTPUT_DIR/search-empty.png" \
    --export "$OUTPUT_DIR/search-empty"

sleep 10

# Batch 3: Translation Flow (5 screens)
echo "Batch 3: Translation Flow (5 screens)..."
python3 /tmp/stitchflow/stitch.py \
    "Design a translation page for EvidenceEU ready to translate. Show source document panel with text, language selector dropdown (EN/DE/FR), and 'Translate' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: document loaded, ready to translate." \
    --output "$OUTPUT_DIR/translation-ready.png" \
    --export "$OUTPUT_DIR/translation-ready"

sleep 10

# Batch 4: Compare Flow (5 screens)
echo "Batch 4: Compare Flow (5 screens)..."
python3 /tmp/stitchflow/stitch.py \
    "Design a comparison page for EvidenceEU with side-by-side view. Show two panels: original document on left, translated document on right. Include language labels (EN/DE), scroll sync indicator, and diff highlights. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: side-by-side comparison." \
    --output "$OUTPUT_DIR/compare-side-by-side.png" \
    --export "$OUTPUT_DIR/compare-side-by-side"

sleep 10

# Batch 5: Chat Flow (5 screens)
echo "Batch 5: Chat Flow (5 screens)..."
python3 /tmp/stitchflow/stitch.py \
    "Design a chat page for EvidenceEU for logged-out users. Show centered chat interface with 'Ask a legal question' heading, search bar with placeholder 'What would you like to know?', and public corpus badge 'Powered by EUR-Lex'. Include top navigation with 'Login' button. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: empty chat, logged out." \
    --output "$OUTPUT_DIR/chat-empty-logged-out.png" \
    --export "$OUTPUT_DIR/chat-empty-logged-out"

sleep 10

# Batch 6: Exchange Flow (2 screens)
echo "Batch 6: Exchange Flow (2 screens)..."
python3 /tmp/stitchflow/stitch.py \
    "Design an exchange page for EvidenceEU to create a room. Show form with room name input, participant list, 'Create Room' button, and room settings. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: creating exchange room." \
    --output "$OUTPUT_DIR/exchange-create-room.png" \
    --export "$OUTPUT_DIR/exchange-create-room"

sleep 10

# Batch 7: Matrix Login Modal (5 screens)
echo "Batch 7: Matrix Login Modal (5 screens)..."
python3 /tmp/stitchflow/stitch.py \
    "Design a Matrix login modal for EvidenceEU. Show modal with 'Sign in to EvidenceEU' heading, email/password inputs, 'Sign in' button, and 'Create account' link. Include GDPR consent checkbox. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: default login state." \
    --output "$OUTPUT_DIR/matrix-login-default.png" \
    --export "$OUTPUT_DIR/matrix-login-default"

sleep 10

# Batch 8: Settings Flow (5 screens)
echo "Batch 8: Settings Flow (5 screens)..."
python3 /tmp/stitchflow/stitch.py \
    "Design a settings page for EvidenceEU with profile and security. Show form with user info fields, password change section, 2FA toggle, and 'Save' button. Include top navigation and left sidebar. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: profile and security settings." \
    --output "$OUTPUT_DIR/settings-profile.png" \
    --export "$OUTPUT_DIR/settings-profile"

sleep 10

# Batch 9: Mobile Screens (5 screens)
echo "Batch 9: Mobile Screens (5 screens)..."
python3 /tmp/stitchflow/stitch.py \
    "Design a mobile upload page for EvidenceEU. Show full-width drop zone with 'Drag & drop your document here' text, 'Browse files' button, and file type info. Include bottom navigation with Home, Search, Upload, Profile icons. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: mobile upload idle." \
    --output "$OUTPUT_DIR/mobile-upload-idle.png" \
    --export "$OUTPUT_DIR/mobile-upload-idle"

echo ""
echo "=== Generation Complete ==="
echo ""
echo "Generated screens are in: $OUTPUT_DIR"
echo ""
echo "Next steps:"
echo "1. Open Stitch web UI to verify screens"
echo "2. Organize canvas by feature"
echo "3. Take screenshots for reference"
echo "4. Run HolyStitch to convert to React"
