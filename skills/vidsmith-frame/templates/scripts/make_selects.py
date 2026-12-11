#!/usr/bin/env python3
r"""make_selects.py - cut every moment listed in scripts\selects.json from raw\ into selects\.

Each piece: trimmed to its in/out, rotated if the phone was held sideways, sound removed,
H.264 (CRF 18) at the source resolution, named <id>_<name>_<clip>_<in>-<out>.mp4.
It also writes selects\selects.csv (what each piece is, its size and orientation).
Pieces already cut are skipped (delete one to re-cut it). raw\ is never changed.
Usage: python scripts\make_selects.py [--only 07,12]
"""
import argparse, csv, glob, json, os, shutil, subprocess
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def tool(name):
    p = shutil.which(name)
    if p:
        return p
    return glob.glob(os.path.join(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages"),
                                  "Gyan.FFmpeg*", "*", "bin", name + ".exe"))[0]


FF, FP = tool("ffmpeg"), tool("ffprobe")
ROT = {0: "", "0": "", "cw": "transpose=1", "ccw": "transpose=2", "180": "hflip,vflip"}
ap = argparse.ArgumentParser()
ap.add_argument("--only", default="")
a = ap.parse_args()
sel = json.load(open(os.path.join(ROOT, "scripts", "selects.json"), encoding="utf-8"))["selects"]
if a.only:
    keep = set(a.only.split(","))
    sel = [s for s in sel if s["id"] in keep]
out_dir = os.path.join(ROOT, "selects")
os.makedirs(out_dir, exist_ok=True)


def src_of(clip):
    hits = glob.glob(os.path.join(ROOT, "raw", "**", f"*{clip}*"), recursive=True)
    if not hits:
        raise FileNotFoundError(clip)
    return hits[0]


def cut(s):
    out = os.path.join(out_dir, f"{s['id']}_{s['name']}_{s['clip']}_{s['in']:g}-{s['out']:g}.mp4")
    if not (os.path.exists(out) and os.path.getsize(out) > 0):
        vf = ",".join(x for x in (ROT[s["rotate"]], "format=yuv420p") if x)
        tmp = out + ".part.mp4"
        r = subprocess.run([FF, "-v", "error", "-y", "-ss", str(s["in"]), "-i", src_of(s["clip"]),
                            "-t", str(s["out"] - s["in"]), "-map", "0:v:0", "-an", "-vf", vf,
                            "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-movflags", "+faststart", tmp],
                           capture_output=True, text=True)
        if r.returncode:
            return s["id"], f"FAILED: {r.stderr.strip()[:200]}", None
        os.replace(tmp, out)
    p = subprocess.run([FP, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                        "-of", "json", out], capture_output=True, text=True).stdout
    j = json.loads(p)
    w, h = j["streams"][0]["width"], j["streams"][0]["height"]
    o = "square" if abs(w - h) <= 0.05 * max(w, h) else ("vertical" if h > w else "horizontal")
    return s["id"], "ok", {"id": s["id"], "file": os.path.basename(out), "section": s["section"], "what": s["what"],
                           "size": f"{w}x{h}", "orientation": o, "length_s": round(float(j["format"]["duration"]), 1)}


with ThreadPoolExecutor(max_workers=4) as ex:
    res = list(ex.map(cut, sel))
rows = [r for _, st, r in res if r]
for i, st, _ in res:
    if st != "ok":
        print(i, st)
if rows and not a.only:
    with open(os.path.join(out_dir, "selects.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(f"{len(rows)} pieces in selects\\, total {sum(r['length_s'] for r in rows) / 60:.1f} min")
for r in rows:
    print(f"  {r['id']} {r['orientation'][:4]} {r['size']:>9} {r['length_s']:5.1f}s  {r['section']:8s} {r['what']}")
