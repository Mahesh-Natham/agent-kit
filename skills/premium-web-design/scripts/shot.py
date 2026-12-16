"""Full-page screenshots of a page at phone, tablet and desktop widths.

Usage: python3 shot.py <url-or-html-file> <out-dir> [widths, default 390,820,1440]
Needs: python3 -m pip install playwright && python3 -m playwright install chromium
Scrolls through the page once first so lazy images and reveal animations fire.
"""
import sys, os, pathlib

def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    target, out = sys.argv[1], sys.argv[2]
    widths = [int(w) for w in (sys.argv[3] if len(sys.argv) > 3 else "390,820,1440").split(",")]
    if os.path.exists(target):
        target = pathlib.Path(target).resolve().as_uri()
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Playwright is not installed. See references/render-check.md for the install line and the fallback.")
    os.makedirs(out, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for w in widths:
            page = browser.new_page(viewport={"width": w, "height": 900}, device_scale_factor=1)
            page.goto(target, wait_until="networkidle")
            height = page.evaluate("document.documentElement.scrollHeight")
            for y in range(0, height, 600):
                page.evaluate(f"window.scrollTo(0, {y})")
                page.wait_for_timeout(120)
            page.evaluate("window.scrollTo(0, 0)")
            page.wait_for_timeout(400)
            overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
            path = os.path.join(out, f"{w}.png")
            page.screenshot(path=path, full_page=True)
            print(f"{path}{'  WARNING: horizontal overflow' if overflow else ''}")
            page.close()
        browser.close()

if __name__ == "__main__":
    main()
