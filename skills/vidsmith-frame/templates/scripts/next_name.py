#!/usr/bin/env python3
"""next_name.py - next free, never-overwriting export name.

Usage: python next_name.py <exports_dir> <Project>_<cut> [suffix] [--ext mp4]
Prints e.g. exports/AEV_promo_v03_20261211_4k.mp4 (version = highest existing vNN for that stem + 1).
"""
import argparse, datetime, os, re

ap = argparse.ArgumentParser()
ap.add_argument("folder")
ap.add_argument("stem", help="e.g. AEV_promo")
ap.add_argument("suffix", nargs="?", default="", help="e.g. 4k, 1080p, preview_720p")
ap.add_argument("--ext", default="mp4")
a = ap.parse_args()

os.makedirs(a.folder, exist_ok=True)
pat = re.compile(re.escape(a.stem) + r"_v(\d+)", re.I)
used = [int(m.group(1)) for f in os.listdir(a.folder) for m in [pat.match(f)] if m]
v = max(used, default=0) + 1
name = f"{a.stem}_v{v:02d}_{datetime.date.today():%Y%m%d}" + (f"_{a.suffix}" if a.suffix else "") + f".{a.ext}"
print(os.path.join(a.folder, name))
