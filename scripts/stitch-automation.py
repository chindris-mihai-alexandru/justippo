#!/usr/bin/env python3
"""
Stitch automation - works with iframe.
"""

import time
from playwright.sync_api import sync_playwright

CDP_URL = "http://localhost:9222"
STITCH_URL = "https://stitch.withgoogle.com"
OUTPUT_DIR = "docs/stitch-reference/generated"

def select_web_platform(page):
    """Select Web platform instead of App."""
    print("  Selecting Web platform...")
    try:
        # Find and click "Web" tab
        web_tab = page.locator("text=Web").first
        if web_tab.is_visible():
            web_tab.click()
            time.sleep(1)
            print("  ✓ Web platform selected")
            return True
    except Exception as e:
        print(f"  ⚠ Could not select Web: {e}")
    return False

def generate_screen(page, prompt, output_name):
    """Generate a single screen."""
    print(f"\n=== {output_name} ===")
    
    # Navigate to Stitch
    page.goto(STITCH_URL, wait_until="domcontentloaded")
    time.sleep(8)
    
    # Select Web platform
    select_web_platform(page)
    time.sleep(2)
    
    # Find the iframe with contenteditable
    frames = page.frames
    print(f"  Frames: {len(frames)}")
    
    target_frame = None
    for frame in frames:
        try:
            has_editor = frame.evaluate("() => !!document.querySelector('[contenteditable=\"true\"]')")
            if has_editor:
                target_frame = frame
                print(f"  ✓ Found editor in frame: {frame.url[:50]}")
                break
        except:
            pass
    
    if not target_frame:
        print("  ❌ No editor found in any frame")
        return False
    
    # Clear and type prompt in the iframe
    print(f"  Typing prompt ({len(prompt)} chars)...")
    target_frame.evaluate("""(prompt) => {
        const el = document.querySelector('[contenteditable="true"]');
        if (el) {
            el.focus();
            el.innerHTML = '<p>' + prompt + '</p>';
            el.dispatchEvent(new InputEvent('input', { bubbles: true }));
        }
    }""", prompt)
    time.sleep(2)
    
    # Click send button
    print("  Clicking send...")
    target_frame.evaluate("""() => {
        const buttons = document.querySelectorAll('button');
        for (let btn of buttons) {
            const svg = btn.querySelector('svg');
            if (svg && btn.offsetWidth > 30 && btn.offsetWidth < 60) {
                btn.click();
                return true;
            }
        }
        return false;
    }""")
    
    # Wait for navigation
    time.sleep(10)
    
    if "/projects/" not in page.url:
        print("  ⚠ Not on project page, trying Enter...")
        page.keyboard.press("Enter")
        time.sleep(10)
    
    # Wait for generation
    print("  Waiting for generation...")
    for i in range(60):
        time.sleep(5)
        if "/projects/" in page.url:
            elapsed = (i + 1) * 5
            print(f"  ✓ On project page ({elapsed}s)")
            time.sleep(30)
            break
    
    # Screenshot
    screenshot_path = f"{OUTPUT_DIR}/{output_name}.png"
    page.screenshot(path=screenshot_path, full_page=True)
    print(f"  ✓ Screenshot: {screenshot_path}")
    
    return True

def main():
    print("=== Stitch Automation ===")
    
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP_URL)
        context = browser.contexts[0]
        page = context.pages[0]
        
        # Test with first prompt
        prompt = "Design an upload document page for EvidenceEU — a multilingual document intelligence platform for cross-border users in Europe. Show a large dashed drop zone with 'Drag & drop your document here' text, a 'Browse files' button, and info badge showing 'PDF, DOCX, PNG · Max 15 MB'. Include top navigation with EvidenceEU logo, Dashboard, Documents, Workflows, Analytics links. Include left sidebar with Home, Chat, Library, Cases, Settings navigation. Design System: Primary #005796, Error #D4351C, Warning #F47738, Success #00703C, Surface #faf9f8, On Surface #1a1c1c, Font Public Sans. State: idle, no file selected."
        
        success = generate_screen(page, prompt, "upload-idle")
        
        if success:
            print("\n=== Done! ===")
        else:
            print("\n=== Failed ===")

if __name__ == "__main__":
    main()
