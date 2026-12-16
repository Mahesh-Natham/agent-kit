"""Product film from cut-out stills: each product rises out of a dark stage.

Usage: python3 -I stills_to_film.py <cutout-dir> <out.mp4> [--names a,b,c] [--size 1600x900]
                                    [--seconds 2.6] [--fps 30] [--crf 27] [--scrub]
Needs: numpy, pillow, ffmpeg on PATH.
Inputs are transparent PNGs (see cutout.py); without --names every PNG in the folder is used.
Per shot: soft spotlight, floor reflection, contact shadow, slow push-in, light sweep, fades, grain.
Writes <out>.jpg as a poster. --scrub sets a short keyframe interval for scroll-scrubbed playback.
"""
import argparse, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

def args():
    a = argparse.ArgumentParser()
    a.add_argument("src"); a.add_argument("out")
    a.add_argument("--names", default="")
    a.add_argument("--size", default="1600x900")
    a.add_argument("--seconds", type=float, default=2.6)
    a.add_argument("--fps", type=int, default=30)
    a.add_argument("--crf", type=int, default=27)
    a.add_argument("--scrub", action="store_true")
    return a.parse_args()

def main():
    o = args()
    W, H = (int(v) for v in o.size.lower().split("x"))
    names = [n for n in o.names.split(",") if n] or sorted(
        os.path.splitext(f)[0] for f in os.listdir(o.src) if f.lower().endswith(".png"))
    if not names:
        raise SystemExit("no PNG cut-outs found")
    D, FADE, FLOOR = o.seconds, 0.55, 0.83 * H

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - 0.5 * W) / (0.62 * W)) ** 2 + ((yy - 0.46 * H) / (0.75 * H)) ** 2)
    bg = (np.clip(1 - r, 0, 1) ** 1.6)[..., None] * np.array([46, 47, 52], np.float32)
    band = np.exp(-((yy - FLOOR) / (0.06 * H)) ** 2) * np.clip(1 - np.abs(xx - W / 2) / (0.45 * W), 0, 1)
    bg = bg + band[..., None] * np.array([10, 10, 12], np.float32)
    vig = np.clip(1.15 - 0.55 * r, 0, 1)[..., None]
    rng = np.random.default_rng(7)

    def paste(f, rgb, al, x0, y0):
        h, w = al.shape[:2]
        X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
        if X1 <= X0 or Y1 <= Y0:
            return
        sub = (slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0))
        a = al[sub]
        f[Y0:Y1, X0:X1] = f[Y0:Y1, X0:X1] * (1 - a) + rgb[sub] * a

    def load(name):
        im = Image.open(os.path.join(o.src, name + ".png")).convert("RGBA")
        bbox = im.getbbox()
        im = im.crop(bbox) if bbox else im
        return im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=60, threshold=2))

    def frame(im, t):
        p = t / D
        s = min(0.66 * H / im.height, 0.52 * W / im.width) * (1.0 + 0.06 * p)
        w, h = max(1, int(im.width * s)), max(1, int(im.height * s))
        a = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255.0
        rgb, al = a[..., :3] * 255.0, a[..., 3:4]
        cx = W / 2 + (18 - 36 * p)
        x0, y0 = int(cx - w / 2), int(FLOOR - h)
        f = bg.copy()
        sh = Image.new("L", (W, H), 0)
        ImageDraw.Draw(sh).ellipse([cx - 0.42 * w, FLOOR - 0.02 * H, cx + 0.42 * w, FLOOR + 0.025 * H], fill=170)
        sh = np.asarray(sh.filter(ImageFilter.GaussianBlur(0.02 * H)), np.float32)[..., None] / 255.0
        f *= (1 - 0.85 * sh)
        fade_ref = np.clip(1 - np.arange(h)[:, None, None] / (0.32 * h), 0, 1) * 0.22
        paste(f, rgb[::-1] * 0.55, al[::-1] * fade_ref, x0, int(FLOOR) + 2)
        pos = -0.3 + 1.6 * np.clip((p - 0.15) / 0.75, 0, 1)
        gy, gx = np.mgrid[0:h, 0:w].astype(np.float32)
        sweep = np.exp(-(((gx / w) * 0.8 + (gy / h) * 0.6 - pos * 1.4) / 0.09) ** 2)[..., None]
        lit = rgb * (0.92 + 0.08 * (1 - gy / h)[..., None]) + sweep * 70.0
        paste(f, np.clip(lit, 0, 255), al, x0, y0)
        f *= vig
        k = min(1.0, t / FADE, (D - t) / FADE)
        f *= k * k * (3 - 2 * k)
        f += rng.normal(0, 2.2, (H, W, 1)).astype(np.float32)
        return np.clip(f, 0, 255).astype(np.uint8)

    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(o.fps), "-i", "-", "-c:v", "libx264", "-preset", "slow",
           "-crf", str(o.crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an"]
    if o.scrub:
        cmd += ["-g", "10"]
    proc = subprocess.Popen(cmd + [o.out], stdin=subprocess.PIPE)
    poster, n = None, int(D * o.fps)
    for i, name in enumerate(names):
        im = load(name)
        for j in range(n):
            fr = frame(im, j / o.fps)
            if i == 0 and j == n // 2:
                poster = fr
            proc.stdin.write(fr.tobytes())
        print("shot", name, flush=True)
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit("ffmpeg failed")
    Image.fromarray(poster).save(os.path.splitext(o.out)[0] + ".jpg", quality=82)
    print("done", o.out, os.path.getsize(o.out) // 1024, "KB")

if __name__ == "__main__":
    main()
