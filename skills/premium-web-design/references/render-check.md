# Render and screenshot check

Do this before every report. A page you have not looked at is a page you cannot call finished.

## 1. Render

Preferred: a real headless browser.

```bash
python3 -m pip install playwright && python3 -m playwright install chromium
python3 scripts/shot.py http://localhost:8000/ shots/        # or a path to index.html
python3 scripts/shot.py "http://localhost:8000/#catalog" shots/catalog
```

Serve the site locally (`python3 -m http.server 8000` in the site folder) so videos, fonts and routes load. The script takes full-page screenshots at 390, 820 and 1440 px after scrolling once through the page so lazy images and reveal animations fire.

If no browser can be installed: test the logic in jsdom, and get layout-only renders by turning the DOM into static HTML (scripts removed, reveal classes added, `vh` units converted to px, media queries resolved for the width) and printing it with WeasyPrint, then `pdftoppm` to PNG. Say in the report that these renders show layout only, without video, sticky scrolling or 3D.

## 2. Read the screenshots

Open each one and check, in this order:

1. **Overflow:** anything wider than the screen, a horizontal scrollbar, text cut off.
2. **Alignment:** left edges of headings, text and images on the same grid line; cards in a row with equal tops and heights; buttons aligned with the text above them.
3. **Sizing:** headline not wrapping into single orphan words; images not tiny or blurry; tap targets at least 44 px on phone; no line longer than about 75 characters.
4. **Spacing:** equal gaps between repeated items; section padding consistent; nothing touching the screen edge.
5. **Overlap:** text over busy images, sticky header covering content, badges overlapping titles.
6. **Hierarchy:** one obvious headline and one obvious action per screen.
7. **Phone specifics:** tables, comparison rows and preset rows swipe instead of squashing; menus open and close; the hero fits the first screen.

Write each defect down with the page, width and element, then fix it at its cause (token, grid span, breakpoint), not with a one-off margin.

## 3. Re-render and confirm

Render again after the fixes and look again. Repeat until the list is empty. Keep the final screenshots in the project and attach two or three of them to the report.

## 4. Logic and accessibility checks

- Every route and filter works; no console errors.
- Tab through the page: every control is reachable and shows a focus ring.
- Run an automated check where available (axe or Lighthouse) and fix contrast and missing labels.
- Turn on reduced motion and confirm nothing important disappears.
