#!/usr/bin/env python3
"""contact_sheet.py - one picture grid of every KEPT piece, for picking shots without watching video.

Reads analysis\report.csv, takes the middle frame of each kept piece from raw\, labels it
(K001, K002, ... plus V or H for vertical or horizontal, and P when people are in shot) and tiles them into
  analysis\sheets\sheet_01.jpg, sheet_02.jpg, ...   (COLS x ROWS tiles each)
  analysis\sheets\pieces.csv                       (K-number -> clip, start, end, orientation, people,
                                                    plus empty angle/use/rating columns to fill in)
Usage: python scripts\contact_sheet.py [--cols 6] [--rows 5] [--tile 300]
"""
import argparse, csv, os, sys
import cv2, numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("--cols", type=int, default=6)
ap.add_argument("--rows", type=int, default=5)
ap.add_argument("--tile", type=int, default=300)
a = ap.parse_args()

rep = os.path.join(ROOT, "analysis", "report.csv")
if not os.path.exists(rep):
    sys.exit("Run rough_cut.py first (no analysis\\report.csv).")
with open(rep, encoding="utf-8") as f:
    kept = [r for r in csv.DictReader(f) if r["result"] == "KEEP"]
out_dir = os.path.join(ROOT, "analysis", "sheets")
os.makedirs(out_dir, exist_ok=True)

T, label_h = a.tile, 26
tiles, rows_out = [], []
for n, r in enumerate(kept, 1):
    kid = f"K{n:03d}"
    mid = (float(r["start_s"]) + float(r["end_s"])) / 2
    cap = cv2.VideoCapture(os.path.join(ROOT, "raw", r["clip"]))  # OpenCV 4 applies the phone rotation itself
    cap.set(cv2.CAP_PROP_POS_MSEC, mid * 1000)
    ok, frame = cap.read()
    cap.release()
    cell = np.full((T + label_h, T, 3), 30, np.uint8)
    if ok:
        h, w = frame.shape[:2]
        s = T / max(h, w)
        img = cv2.resize(frame, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_AREA)
        y, x = (T - img.shape[0]) // 2, (T - img.shape[1]) // 2
        cell[y:y + img.shape[0], x:x + img.shape[1]] = img
    tag = f"{kid} {r['orientation'][0].upper()} {float(r['length_s']):.0f}s" + (" P" if r.get("people") not in ("", "0", None) else "")
    cv2.putText(cell, tag, (6, T + 19), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
    tiles.append(cell)
    rows_out.append({"id": kid, "clip": r["clip"], "start_s": r["start_s"], "end_s": r["end_s"],
                     "length_s": r["length_s"], "orientation": r["orientation"], "people": r.get("people", ""),
                     "angle": "", "use": "", "rating": ""})

per = a.cols * a.rows
for i in range(0, len(tiles), per):
    chunk = tiles[i:i + per]
    chunk += [np.zeros_like(tiles[0])] * (per - len(chunk))
    grid = np.vstack([np.hstack(chunk[r * a.cols:(r + 1) * a.cols]) for r in range(a.rows)])
    path = os.path.join(out_dir, f"sheet_{i // per + 1:02d}.jpg")
    cv2.imwrite(path, grid, [cv2.IMWRITE_JPEG_QUALITY, 80])
    print("wrote", os.path.relpath(path, ROOT))
with open(os.path.join(out_dir, "pieces.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows_out[0].keys()))
    w.writeheader(); w.writerows(rows_out)
print(f"{len(rows_out)} kept pieces -> analysis\\sheets\\pieces.csv")
