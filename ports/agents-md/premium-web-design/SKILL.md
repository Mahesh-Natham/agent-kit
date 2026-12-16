---
name: premium-web-design
description: Use when designing, building or redesigning any website or landing page that must look premium and professional - a company or product site, a catalog, a portfolio, a launch page - or when a user says a page looks basic, crude, cheap, generic, "AI slop", badly aligned or badly sized, or asks for an Apple-level look, scroll storytelling, 3D or interactive touches, or product videos made from photos. Not for dashboards, telemetry consoles or desktop GUIs (use silov-web-and-ui for those).
metadata:
  category: technique
  triggers: premium website, redesign website, landing page, company site, product catalog site, apple style, looks basic, looks crude, alignment, scroll animation, product video from images, portfolio site
---

# Premium Web Design

Ship a site that a demanding client calls premium on the **first** review. The usual failure is not a missing feature: it is a page that works but looks crude, because placement, alignment and sizing were improvised and never looked at. This skill makes every layout decision come from a system, and makes you look at the rendered page before anyone else does.

## The non-negotiables

1. **Blank page, real system.** Start from a written design system (grid, spacing scale, type scale, colour tokens, radii, motion tokens), not from an old version or a template. If the user rejects the overall look (basic, crude, cheap, generic), start again from the system with a new layout; do not patch the rejected one. If they ask for specific changes, make those changes in place.
2. **Study before you draw.** Look at 2 or 3 reference sites in the same class (apple.com product pages, the user's own reference sites, the best competitor). Write down, in a few lines each, what they do with grid, whitespace, type sizes, image treatment and motion. Read open design guides as reference where installed or reachable: Anthropic's `frontend-design` skill and the `high-end-visual-design` guide in Leonxlnx's taste-skill (search the local skills and plugins folders first). Take ideas, never copy their text or a site's assets. With no network and no guides installed, work from `references/design-system.md` and say in the report that no live references were studied.
3. **Only real facts, better words.** Every product name, number, client, certification and claim comes from the client's own material (site, brochures, PDFs). Rewrite the copy short and clear, but add no new facts. Anything missing becomes a visible placeholder (`class="ph"`, "To be confirmed") and goes on a list in the report. Never invent testimonials, logos, figures or awards. Use only images the client owns or that are licensed for this use.
4. **Look at it before you report.** Render every page at 390, 820 and 1440 px wide, read the screenshots, fix what is off, render again. No report goes out until the screenshots are clean. See `references/render-check.md`.
5. **Fast and accessible.** Effects serve the content and never block it. Target: first view (HTML, CSS, JS, fonts, hero poster) under 1 MB, hero video under 1.5 MB loaded after it, no layout shift, keyboard usable, `prefers-reduced-motion` honoured, text contrast 4.5:1.
6. **Nothing goes live without a yes.** Build a preview the owner can open (a private hosted page, a preview deployment or a local server link). Deploying, touching DNS or replacing a live site waits for the owner's explicit go-ahead.

## Workflow

| Phase | Output | Load |
|---|---|---|
| 1. Intake | Goal of the site, audience, the one action a visitor should take, all source facts and images collected into one data file | - |
| 2. Study | 6 to 10 lines of notes on the reference sites and guides | - |
| 3. System | Tokens in CSS custom properties: grid, spacing, type, colour (from the client's logo and brand, not the starter's defaults), radii, shadows, motion | `references/design-system.md` |
| 4. Structure | Page list and, per page, the sections in order with the one job each section does | - |
| 5. Media | Cleaned product images (cut out, consistent light), poster frames; a short film from stills only when the product images can carry it | `references/product-video-from-stills.md` |
| 6. Build | Semantic HTML, one CSS file built on the tokens, small vanilla JS (no framework unless the project already has one) | `references/motion-and-interaction.md` |
| 7. Check | Screenshots at three widths, defect list, fixes, re-render; logic tests | `references/render-check.md` |
| 8. Report | Preview link, two or three screenshots, what is new, placeholders still to fill, launch items, what needs the owner's yes | - |

## What "premium" means in practice

- **One grid.** 12 columns on desktop, 8 on tablet, 4 on phone, one max content width (about 1180 to 1240 px), the same outer gutter everywhere. Every edge of text and image lines up to a column. If two things sit side by side, their tops and baselines line up.
- **Big type, few sizes.** A modular scale with 6 to 8 steps, fluid with `clamp()`. Headlines large and tight (letter-spacing slightly negative), body 17 to 19 px with line-height 1.5, line length 60 to 75 characters. One or two typefaces, self-hosted.
- **Space is the luxury.** Section padding 96 to 160 px on desktop, 64 to 96 on phone, always from the spacing scale. Crowding is the fastest way to look cheap.
- **Restrained colour.** Neutral canvas (near-white or near-black) and one accent from the brand, used for actions only. Dark full-bleed sections for drama, light sections for reading.
- **Images do the selling.** Consistent crops and backgrounds, products cut out on a calm stage, never a mix of random photo styles. Fixed aspect ratios so nothing jumps.
- **Motion with a purpose.** Each animation reveals, explains or responds. A visitor who scrolls fast or has reduced motion on still gets the whole page.
- **Details finish it.** Consistent radii, hairline borders, focus rings, hover states on everything clickable, no orphaned single words in headlines (`text-wrap: balance`), no text touching an edge.

## Interaction menu (pick what serves the content)

Scroll-driven product film or image sequence, pinned story sections, product reveal on scroll, draggable 3D ring or carousel, live demos with sliders (show how the product works), tabs and grid/list toggles, view transitions between pages, cursor spotlight with film grain on dark sections, a short skippable intro, an enquiry or shortlist tray. How to build each one light, in `references/motion-and-interaction.md`. Two or three strong pieces beat ten weak ones.

## Common mistakes

| Mistake | Fix |
|---|---|
| Revising a rejected version | Restart from the design system with a new layout |
| Sizes and gaps typed by eye (`margin: 37px`) | Only tokens from the scale |
| Cards of different heights in one row | Fixed image ratio, clamp text lines, align to grid |
| Hero text over a busy image | Dark stage, gradient scrim, or text beside the image |
| Tables and long rows squashed on phone | Horizontal swipe with snap, or stack into cards |
| Heavy effects that lag | CSS transforms and opacity only, `IntersectionObserver`, pause off-screen video |
| Reporting without looking | Render, read, fix, re-render (`references/render-check.md`) |
| Invented content to fill a section | Placeholder plus a line in the report |
| Logo redrawn or guessed | Use the client's original file, or mark the redraw as a placeholder |

## Before launch (list what is missing in the report)

Page titles and meta descriptions, Open Graph image, favicon and app icons, a working enquiry form (a form service or serverless function; a `mailto:` link is only a stopgap), datasheet or brochure downloads, analytics if wanted, 404 page, redirects from old URLs.

## Report shape

Open with the preview link and that nothing is live. Then: what changed (one line each), how any videos were made and their limits, the screenshots you checked, placeholders still to fill, and the one question that needs the owner (usually "go live?").

## Scripts

- `python3 scripts/shot.py <url-or-file> <out-dir>`: full-page screenshots at 390, 820 and 1440 px with Playwright.
- `python3 scripts/cutout.py <in-dir> <out-dir>`: background removal for product photos (rembg).
- `python3 scripts/stills_to_film.py <cutout-dir> <out.mp4> [--names a,b] [--scrub]`: a dark-stage product film from cut-out stills, with a poster JPG. `--scrub` encodes for scroll-scrubbed playback.

Run Python that reads downloaded or client files with `python3 -I`.
