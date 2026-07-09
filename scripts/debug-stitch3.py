#!/usr/bin/env python3
"""
Debug Stitch HTML structure.
"""

import time
from playwright.sync_api import sync_playwright

CDP_URL = "http://localhost:9222"
STITCH_URL = "https://stitch.withgoogle.com"

def main():
    print("=== Debugging Stitch HTML ===")
    
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP_URL)
        context = browser.contexts[0]
        page = context.pages[0]
        
        # Navigate
        page.goto(STITCH_URL, wait_until="domcontentloaded")
        time.sleep(8)
        
        # Get full HTML
        html = page.evaluate("() => document.documentElement.outerHTML")
        
        # Save to file
        with open("docs/stitch-reference/generated/debug-html.html", "w") as f:
            f.write(html)
        
        print(f"HTML length: {len(html)}")
        print("Saved to docs/stitch-reference/generated/debug-html.html")
        
        # Search for contenteditable in HTML
        if 'contenteditable' in html.lower():
            print("\n✓ Found 'contenteditable' in HTML")
            # Find context
            idx = html.lower().find('contenteditable')
            print(f"Context: ...{html[max(0,idx-100):idx+100]}...")
        else:
            print("\n✗ No 'contenteditable' found in HTML")
        
        # Search for common editor classes
        for term in ['ql-editor', 'ProseMirror', 'tiptap', 'DraftEditor', 'editor']:
            if term in html:
                print(f"✓ Found '{term}' in HTML")
        
        # Check iframes
        print(f"\nFrames: {len(page.frames)}")
        for i, frame in enumerate(page.frames):
            try:
                frame_html = frame.evaluate("() => document.documentElement.outerHTML")
                if 'contenteditable' in frame_html.lower():
                    print(f"  Frame {i}: Found contenteditable!")
                    with open(f"docs/stitch-reference/generated/debug-frame-{i}.html", "w") as f:
                        f.write(frame_html)
            except Exception as e:
                print(f"  Frame {i}: Error - {e}")

if __name__ == "__main__":
    main()
