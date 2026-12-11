#!/usr/bin/env python3
r"""timeline_strips.py - one row of frames per raw clip (a frame every N seconds), several clips per image.
Lets you (or Claude) see the whole content of every clip at low cost and pick moments by time.
Fast: ffmpeg decodes keyframes only. Clips are done in parallel.
Output: analysis\strips\strips_01.jpg ...  Each frame is labelled with its time in the clip (seconds).
Usage: python scripts\timeline_strips.py [--every 3] [--cell 130] [--clips-per-image 6] [--max-per-row 18]
"""
import argparse, glob, os, shutil, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def tool(name):
    p = shutil.which(name)
    if p:
        return p
    hits = glob.glob(os.path.join(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages"),
                                  "Gyan.FFmpeg*", "*", "bin", name + ".exe"))
    return hits[0]


FF, FP = tool("ffmpeg"), tool("ffprobe")
ap = argparse.ArgumentParser()
ap.add_argument("--every", type=float, default=3.0)
ap.add_argument("--cell", type=int, default=130)
ap.add_argument("--clips-per-image", type=int, default=6)
ap.add_argument("--max-per-row", type=int, default=18)
a = ap.parse_args()
C = a.cell
out = os.path.join(ROOT, "analysis", "strips")
os.makedirs(out, exist_ok=True)
clips = sorted(p for p in glob.glob(os.path.join(ROOT, "raw", "**", "*"), recursive=True)
               if os.path.splitext(p)[1].lower() in (".mp4", ".mov", ".mkv", ".m4v", ".mts"))


def row(path):
    dur = float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                               capture_output=True, text=True).stdout.strip() or 0)
    every = max(a.every, dur / a.max_per_row)
    tmp = tempfile.mkdtemp(dir=os.path.join(ROOT, "_tools", "temp"))
    vf = (f"fps=1/{every:.3f}:start_time=0.5,scale={C}:{C}:force_original_aspect_ratio=decrease,"
          f"pad={C}:{C}:(ow-iw)/2:(oh-ih)/2:color=0x191919")
    subprocess.run([FF, "-v", "error", "-skip_frame", "nokey", "-i", path, "-vf", vf, "-fps_mode", "vfr",
                    "-frames:v", str(a.max_per_row), os.path.join(tmp, "%03d.jpg")], capture_output=True)
    cells = []
    for k, f in enumerate(sorted(glob.glob(os.path.join(tmp, "*.jpg")))):
        im = cv2.imread(f)
        t = f"{0.5 + k * every:.0f}"
        cv2.putText(im, t, (4, C - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 3, cv2.LINE_AA)
        cv2.putText(im, t, (4, C - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
        cells.append(im)
    shutil.rmtree(tmp, ignore_errors=True)
    name = os.path.splitext(os.path.basename(path))[0]
    label = np.full((C, 130, 3), 50, np.uint8)
    for i, part in enumerate((name[:8], name[9:], f"{dur:.0f}s")):
        cv2.putText(label, part, (6, 30 + 28 * i), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
    cells = cells[:a.max_per_row]
    return np.hstack([label] + cells + [np.zeros((C, C, 3), np.uint8)] * (a.max_per_row - len(cells)))


os.makedirs(os.path.join(ROOT, "_tools", "temp"), exist_ok=True)
with ThreadPoolExecutor(max_workers=6) as ex:
    rows = list(ex.map(row, clips))
for i in range(0, len(rows), a.clips_per_image):
    img = np.vstack(rows[i:i + a.clips_per_image])
    p = os.path.join(out, f"strips_{i // a.clips_per_image + 1:02d}.jpg")
    cv2.imwrite(p, img, [cv2.IMWRITE_JPEG_QUALITY, 75])
    print("wrote", os.path.relpath(p, ROOT), img.shape[1], "x", img.shape[0])
