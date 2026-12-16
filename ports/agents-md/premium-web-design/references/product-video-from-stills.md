# Product videos from still photos

When the client has photos but no footage, a short film made from those photos can lift the page. Make one only when the product images are good enough to carry it; a plain box on a weak photo gains little. Be honest about what it is: animated stills, not filmed footage.

## Pipeline

1. **Collect** the client's own images only (site, brochures, product shots). Note the source of each.
2. **Clean:** cut products out of their backgrounds so every product sits on the same stage.
   `python3 -I scripts/cutout.py raw/ cutouts/` (rembg; `isnet-general-use` works well for hardware). Check each cut-out by eye; fix bad masks or drop the image.
   If a mask fails (a white box on a white background, fine cables), skip the cut-out for that product and use a clean crop on a plain light stage instead, for all products in that group so they still match.
3. **Upscale gently** if originals are small (Pillow LANCZOS plus a light unsharp mask). Say in the report when sources are low resolution.
4. **Render** the film: `python3 -I scripts/stills_to_film.py cutouts/ media/hero.mp4 --names a,b,c`. Each product rises out of a dark stage under a soft spotlight, with a floor reflection, a contact shadow, a slow push-in, a light sweep and a fade. It writes `hero.jpg` as the poster.
5. **Encode** for the web (the script does this): H.264, `yuv420p`, `+faststart`, no audio, CRF about 27, 30 fps. Pass `--scrub` if the film will be scrubbed by scroll (sets a 10-frame keyframe interval).
6. **Use** it with `<video muted playsinline loop preload="metadata" poster="media/hero.jpg">`, paused when off-screen, replaced by the poster under reduced motion.

## Other moves from stills

- Ken Burns: slow pan and zoom with cross-fades, for lifestyle or lab photos that cannot be cut out.
- Parallax layers: split foreground and background, move them at different speeds.
- Drawn in code: a waveform, a flow diagram, a data trace rendered frame by frame (label it as illustrative).
- For titled promos and richer graphics, use a video skill such as `vidsmith-frame` or HyperFrames.

## Limits to report

Clip length and size, which images were used, that the motion is synthetic, and that real footage of the product running would be the next step up.
