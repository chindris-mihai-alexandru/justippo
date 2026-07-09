#!/usr/bin/env python3
"""
Debug Stitch UI elements.
"""

import time
from playwright.sync_api import sync_playwright

CDP_URL = "http://localhost:9222"
STITCH_URL = "https://stitch.withgoogle.com"

def main():
    print("=== Debugging Stitch UI ===")
    
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP_URL)
        context = browser.contexts[0]
        page = context.pages[0]
        
        # Navigate to Stitch
        page.goto(STITCH_URL, wait_until="domcontentloaded")
        time.sleep(5)
        
        print(f"Current URL: {page.url}")
        print(f"Page title: {page.title()}")
        
        # Find all contenteditable elements
        editables = page.locator('[contenteditable="true"]').all()
        print(f"\nContenteditable elements: {len(editables)}")
        for i, el in enumerate(editables):
            try:
                visible = el.is_visible()
                tag = el.evaluate("el => el.tagName")
                text = el.inner_text()[:50] if visible else "(hidden)"
                print(f"  {i}: <{tag}> visible={visible} text='{text}'")
            except Exception as e:
                print(f"  {i}: Error - {e}")
        
        # Find all input elements
        inputs = page.locator('input').all()
        print(f"\nInput elements: {len(inputs)}")
        for i, el in enumerate(inputs):
            try:
                visible = el.is_visible()
                input_type = el.get_attribute("type") or "text"
                placeholder = el.get_attribute("placeholder") or ""
                print(f"  {i}: type={input_type} placeholder='{placeholder}' visible={visible}")
            except Exception as e:
                print(f"  {i}: Error - {e}")
        
        # Find all textarea elements
        textareas = page.locator('textarea').all()
        print(f"\nTextarea elements: {len(textareas)}")
        for i, el in enumerate(textareas):
            try:
                visible = el.is_visible()
                placeholder = el.get_attribute("placeholder") or ""
                print(f"  {i}: placeholder='{placeholder}' visible={visible}")
            except Exception as e:
                print(f"  {i}: Error - {e}")
        
        # Find buttons
        buttons = page.locator('button').all()
        print(f"\nButton elements: {len(buttons)}")
        for i, el in enumerate(buttons[:10]):  # Show first 10
            try:
                visible = el.is_visible()
                text = el.inner_text()[:30] if visible else "(hidden)"
                print(f"  {i}: text='{text}' visible={visible}")
            except Exception as e:
                print(f"  {i}: Error - {e}")
        
        # Take screenshot
        page.screenshot(path="docs/stitch-reference/generated/debug-stitch.png")
        print("\nScreenshot saved to docs/stitch-reference/generated/debug-stitch.png")

if __name__ == "__main__":
    main()
