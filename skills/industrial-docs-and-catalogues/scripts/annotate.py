"""Numbered callouts and zoomed crops for manual screenshots.

Callouts:  python annotate.py shot.png out.png --points "1:120,40" "2:900,40" ...
           (x,y in the screenshot's own pixels; circles drawn there, with a thin leader to the edge if --edge)
Crop:      python annotate.py shot.png out.png --crop x0,y0,x1,y1 [--scale 2]
Trim:      python annotate.py shot.png out.png --trim 5      (cut an automation border)
Options combine; order applied: trim, callouts, crop.
"""
import argparse
from PIL import Image, ImageDraw, ImageFont

ORANGE = (232, 89, 12)

def font(px):
    for f in ("segoeuib.ttf", "arialbd.ttf"):
        try: return ImageFont.truetype(f, px)
        except OSError: pass
    return ImageFont.load_default()

def callouts(im, points):
    d = ImageDraw.Draw(im); r = max(14, im.width // 90); f = font(int(r * 1.2))
    for p in points:
        n, xy = p.split(":"); x, y = map(int, xy.split(","))
        d.ellipse((x - r - 3, y - r - 3, x + r + 3, y + r + 3), fill="white")
        d.ellipse((x - r, y - r, x + r, y + r), fill=ORANGE)
        d.text((x, y), n, fill="white", font=f, anchor="mm")
    return im

def main():
    a = argparse.ArgumentParser(); a.add_argument("src"); a.add_argument("out")
    a.add_argument("--points", nargs="*", default=[]); a.add_argument("--crop"); a.add_argument("--scale", type=float, default=1)
    a.add_argument("--trim", type=int, default=0)
    o = a.parse_args()
    im = Image.open(o.src).convert("RGB")
    if o.trim: im = im.crop((o.trim, o.trim, im.width - o.trim, im.height - o.trim))
    if o.points: im = callouts(im, o.points)
    if o.crop:
        im = im.crop(tuple(map(int, o.crop.split(","))))
        if o.scale != 1: im = im.resize((int(im.width * o.scale), int(im.height * o.scale)), Image.LANCZOS)
    im.save(o.out); print(o.out, im.size)

if __name__ == "__main__":
    main()
