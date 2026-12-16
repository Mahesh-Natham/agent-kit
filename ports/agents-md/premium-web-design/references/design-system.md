# Design system starter

Write these tokens before any layout. Every size, gap, colour and timing in the CSS comes from here. The values below are a neutral starting point: take the colours, accent and typeface mood from the client's logo and brand so each site looks like itself, and keep the structure.

## Tokens

```css
:root {
  /* grid */
  --max: 1200px;                       /* content width */
  --gutter: clamp(20px, 4vw, 40px);    /* outer page margin */
  --gap: clamp(16px, 2vw, 24px);       /* gap between columns and cards */

  /* spacing scale (4 px base) */
  --s1: 4px;  --s2: 8px;  --s3: 12px; --s4: 16px; --s5: 24px;
  --s6: 32px; --s7: 48px; --s8: 64px; --s9: 96px; --s10: 128px; --s11: 160px;
  --section: clamp(64px, 10vw, 160px); /* vertical padding of a section */

  /* type scale, fluid (ratio about 1.25) */
  --t-xs: 0.8125rem;
  --t-sm: 0.9375rem;
  --t-md: clamp(1.0625rem, 0.3vw + 1rem, 1.1875rem);  /* body */
  --t-lg: clamp(1.25rem, 0.8vw + 1rem, 1.625rem);     /* lead */
  --t-xl: clamp(1.75rem, 2vw + 1rem, 2.75rem);        /* h3 */
  --t-2xl: clamp(2.25rem, 3.5vw + 1rem, 4rem);        /* h2 */
  --t-3xl: clamp(2.75rem, 6vw + 1rem, 6.5rem);        /* hero */
  --lh-tight: 1.05; --lh-head: 1.15; --lh-body: 1.5;
  --track-head: -0.022em;

  /* colour: neutral canvas, one accent */
  --bg: #fbfbfd;  --bg-alt: #f2f2f5;  --ink: #1d1d1f;  --ink-2: #6e6e73;
  --line: rgba(0,0,0,.08);
  --dark: #0a0a0b; --dark-ink: #f5f5f7; --dark-ink-2: #a1a1a6;
  --accent: #0066cc;  /* actions only */

  /* shape and depth */
  --r-sm: 10px; --r-md: 18px; --r-lg: 28px; --r-pill: 999px;
  --shadow: 0 1px 2px rgba(0,0,0,.04), 0 12px 40px rgba(0,0,0,.08);

  /* motion */
  --ease: cubic-bezier(.2,.7,.2,1);
  --ease-out: cubic-bezier(.16,1,.3,1);
  --d-fast: 160ms; --d-med: 420ms; --d-slow: 900ms;
}
```

## Layout primitives

```css
.wrap { width: min(var(--max), 100% - 2 * var(--gutter)); margin-inline: auto; }
.grid { display: grid; gap: var(--gap); grid-template-columns: repeat(12, 1fr); }
@media (max-width: 1068px) { .grid { grid-template-columns: repeat(8, 1fr); } }
@media (max-width: 734px)  { .grid { grid-template-columns: repeat(4, 1fr); } }
section { padding-block: var(--section); }
h1, h2, h3 { letter-spacing: var(--track-head); line-height: var(--lh-head); text-wrap: balance; }
p { max-width: 68ch; text-wrap: pretty; }
img, video { display: block; max-width: 100%; height: auto; }
.media { aspect-ratio: 4 / 3; object-fit: contain; }   /* fixed ratio: no jumps, rows line up */
:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
```

Breakpoints: 734 (phone), 1068 (tablet), above that desktop. Check 390, 820 and 1440 px when rendering.

## Choices to make once and write down

- **Typefaces:** one sans for everything (Geist, Inter, Manrope, SF-like), optionally a mono for specs. Self-host `woff2`, `font-display: swap`, preload the main weight.
- **Light or dark lead:** light pages for reading and catalogs, dark full-bleed sections for the hero and product films. Do not mix more than two section backgrounds in a row.
- **Accent:** one colour, used for buttons, links and the active state. Never for large fills.
- **Image treatment:** one background style for all product images (white, light grey or dark stage). Cut products out if their photos differ.
- **Card style:** pick one (borderless on a tinted panel, or hairline border on white). Same radius and padding everywhere.

## Section recipes

- **Hero:** one headline (3 to 8 words), one line of support, one primary and one secondary action, one strong visual. Nothing else.
- **Feature band:** 2 to 4 items on the grid, each an icon or image, a short title, one sentence.
- **Bento grid:** tiles spanning 4, 6 or 8 columns, fixed row heights, one idea per tile. On phone, one column or a swipe row.
- **Specs / comparison:** a real table on desktop, horizontal swipe with sticky first column on phone.
- **Catalog:** filter chips, grid/list toggle, fixed-ratio images, titles clamped to 2 lines.
- **Call to action:** big statement, one button, lots of space.
- **Footer:** columns of links, contact, legal line, optionally a large faded wordmark.
