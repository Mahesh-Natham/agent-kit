# Motion and interaction, built light

Rules for every effect: animate only `transform` and `opacity`; start work only when the element is on screen (`IntersectionObserver`); pause videos and loops off-screen; give every effect a still fallback under `@media (prefers-reduced-motion: reduce)`; never hide content that a visitor needs behind an effect.

## Reveal on scroll

```js
const io = new IntersectionObserver(es => es.forEach(e => {
  if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
}), { rootMargin: '0px 0px -10% 0px' });
document.querySelectorAll('.rv').forEach(el => io.observe(el));
```
```css
.rv { opacity: 0; transform: translateY(24px); transition: opacity var(--d-slow) var(--ease-out), transform var(--d-slow) var(--ease-out); }
.rv.in { opacity: 1; transform: none; }
@media (prefers-reduced-motion: reduce) { .rv { opacity: 1; transform: none; transition: none; } }
```
Stagger children with `transition-delay: calc(var(--i) * 60ms)`.

## Scroll-driven film (pinned)

A tall section (`height: 300vh`) holds a `position: sticky; top: 0; height: 100vh` stage. Map scroll progress 0..1 to `video.currentTime` (video encoded with short keyframe interval, `-g 10`, so seeking is smooth) or to an image-sequence index drawn on a canvas. Throttle with `requestAnimationFrame`. On phone or reduced motion, autoplay the film muted and looped instead of scrubbing. Where supported, CSS `animation-timeline: view()` can drive simple transforms with no JS.

## Pinned story

Sticky media on one side, text steps scrolling past on the other. Each step that enters the centre swaps the media (cross-fade). On phone, stack: media then text per step.

## 3D ring or carousel

Items placed with `transform: rotateY(calc(var(--i) * 360deg / var(--n))) translateZ(var(--radius))` inside a `transform-style: preserve-3d` parent with `perspective: 1200px`. Rotate the parent on drag (pointer events, inertia with a decay factor) and slowly on idle. Click opens the item. Keyboard: arrow keys rotate, Enter opens. Fallback: a horizontal swipe row.

## Live demo

The strongest premium signal for a technical product is showing how it works. A canvas or SVG that reacts to sliders (a waveform, a speed curve, a load profile) with labelled units. Draw only while visible. Label it as an illustration when it is not a real measurement.

## Page transitions

For multi-page or hash-routed sites, wrap the DOM swap in `document.startViewTransition(() => render())` when available, and give shared elements a `view-transition-name` so the product image morphs into its detail page.

## Cursor spotlight and grain (dark sections only)

A radial gradient following the pointer via CSS custom properties set in a `pointermove` handler, plus a fixed SVG `feTurbulence` noise overlay at about 4 to 6 % opacity. Disable on touch devices (`@media (hover: none)`).

## Short intro

Under 1.2 s, skippable, shown once per session (`sessionStorage`). Never blocks content for returning visitors or reduced motion.

## Micro-interactions

Buttons: 1 to 2 % scale on press, colour shift on hover. Cards: lift with shadow and a slight image zoom inside a fixed frame. Toggles and tabs: an indicator that slides. Toasts for actions such as "added to enquiry list".

## Performance budget

- First view (HTML, CSS, JS, fonts, hero poster): under 1 MB.
- Hero video: H.264 MP4, CRF 26 to 30, 1280 to 1600 px wide, under 1.5 MB, `muted playsinline preload="metadata"` with a poster JPG, so it loads after the first view.
- Images: WebP or AVIF, sized to their display width (and 2x), `loading="lazy"` below the fold, explicit width/height or aspect-ratio.
- JS: vanilla modules, no framework for a brochure site, under 60 KB.
- Fonts: 2 files at most.
