#!/usr/bin/env python3
"""
Debug Stitch - find all elements.
"""

import time
from playwright.sync_api import sync_playwright

CDP_URL = "http://localhost:9222"
STITCH_URL = "https://stitch.withgoogle.com"

def main():
    print("=== Debugging Stitch Elements ===")
    
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP_URL)
        context = browser.contexts[0]
        page = context.pages[0]
        
        # Navigate
        page.goto(STITCH_URL, wait_until="domcontentloaded")
        time.sleep(8)
        
        print(f"URL: {page.url}")
        print(f"Title: {page.title()}")
        
        # Check frames
        print(f"\nFrames: {len(page.frames)}")
        for i, frame in enumerate(page.frames):
            print(f"  {i}: {frame.url[:80]}")
        
        # Try different selectors
        selectors = [
            '[contenteditable="true"]',
            '[contenteditable]',
            'div[role="textbox"]',
            'textarea',
            'input[type="text"]',
            '.ql-editor',
            '[data-placeholder]',
            '[aria-label*="prompt"]',
            '[aria-label*="design"]',
            '[aria-label*="describe"]',
            'div[style*="min-height"]',
        ]
        
        for sel in selectors:
            try:
                elements = page.locator(sel).all()
                if elements:
                    print(f"\n{sel}: {len(elements)} found")
                    for i, el in enumerate(elements[:3]):
                        try:
                            visible = el.is_visible()
                            tag = el.evaluate("el => el.tagName")
                            text = el.inner_text()[:50] if visible else "(hidden)"
                            print(f"  {i}: <{tag}> visible={visible} text='{text}'")
                        except Exception as e:
                            print(f"  {i}: Error - {e}")
            except Exception as e:
                pass
        
        # Check page content
        print("\n=== Page Text (first 500 chars) ===")
        try:
            text = page.inner_text("body")
            print(text[:500])
        except Exception as e:
            print(f"Error: {e}")
        
        # Screenshot
        page.screenshot(path="docs/stitch-reference/generated/debug2.png")
        print("\nScreenshot saved")

if __name__ == "__main__":
    main()
