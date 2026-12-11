r"""Build the 4K picture cut (v2) from script\edit.json, straight from the raw clips.

What it fixes over v1:
- every clip is shown at its TRUE shape (phone files store tall video as 2160x2160 with 9:16 pixels),
- handheld shots are stabilised (vidstab, two passes),
- push-ins are sub-pixel (perspective filter), so they glide instead of jitter,
- one high-quality intermediate per shot, one join; the film is compressed for delivery only once.

Layouts:
  single  tall clip centred at full height over a blurred copy of itself; wide clip fills the frame
  pair    two tall clips side by side at full height over a blurred copy
  columns four clips as full-height columns (the collage)
Transitions (into a shot): cut | fade | fadeblack | whipl | whipr  (shape wipes are drawn by the graphics layer over a cut)

Run:  python scripts\build_edit.py [--only 3,5] [--no-join] [--test 3,12,14]
"""
import argparse
import glob
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 30
OW, OH = 3840, 2160
GAP = 24
SHOT_CRF = "12"


def tool(name):
    hits = glob.glob(os.path.join(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages"),
                                  "Gyan.FFmpeg*", "*", "bin", name + ".exe"))
    return hits[0] if hits else name


FFMPEG, FFPROBE = tool("ffmpeg"), tool("ffprobe")
SELECTS = {s["id"]: s for s in json.load(open(os.path.join(ROOT, "scripts", "selects.json"), encoding="utf-8"))["selects"]}


def probe(path):
    out = subprocess.run([FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,sample_aspect_ratio:format=duration", "-of", "json", path],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    s = j["streams"][0]
    sar = s.get("sample_aspect_ratio", "1:1")
    n, d = (int(x) for x in sar.split(":")) if sar not in ("0:1", "N/A") else (1, 1)
    return s["width"], s["height"], n / d, float(j["format"]["duration"])


def even(x):
    return int(round(x / 2)) * 2


class Source:
    """One clip at its true shape: raw file, rotation, square pixels, height 2160 (or width 3840 if wide)."""

    def __init__(self, ref, frm, dur):
        self.dur = dur
        if ref.endswith(".mp4"):                      # rendered brand pieces
            self.path, self.start, rot = os.path.join(ROOT, ref), frm, 0
            self.key = os.path.basename(ref)[:-4]
        else:
            sel = SELECTS[ref]
            self.path = os.path.join(ROOT, "raw", f"20261208 {sel['clip']}.mp4")
            self.start, rot = sel["in"] + frm, sel["rotate"]
            self.key = f"{ref}_{frm:g}_{dur:g}"
        w, h, sar, self.length = probe(self.path)
        pre = {0: [], "cw": ["transpose=1"], "ccw": ["transpose=2"], "180": ["hflip", "vflip"]}[rot]
        if rot in ("cw", "ccw"):
            w, h, sar = h, w, 1 / sar
        dw, dh = w * sar, h                           # display size
        if dw / dh >= 1.5:                            # wide: fit width 3840
            self.w, self.h = OW, even(OW * dh / dw)
        else:                                         # tall: fit height 2160
            self.w, self.h = even(OH * dw / dh), OH
        self.wide = dw / dh >= 1.5
        self.aspect = dw / dh
        self.base = pre + [f"scale={self.w}:{self.h}:flags=lanczos", "setsar=1", f"fps={FPS}"]

    def input_args(self):
        return ["-ss", f"{self.start:.3f}", "-t", f"{self.dur + 0.4:.3f}", "-i", self.path]

    def chain(self, stab):
        f = list(self.base)
        if stab:
            trf = self.trf()
            f += [f"vidstabtransform=input={trf}:smoothing=24:optzoom=2:zoomspeed=0.2:interpol=bicubic",
                  "unsharp=5:5:0.5:3:3:0"]
        return ",".join(f)

    def trf(self):
        return f"{self.key}.trf"

    def detect(self, stab_dir):
        if os.path.exists(os.path.join(stab_dir, self.trf())):
            return
        vf = ",".join(self.base + [f"vidstabdetect=shakiness=6:accuracy=15:result={self.trf()}"])
        subprocess.run([FFMPEG, "-v", "error", "-y", *self.input_args(), "-vf", vf, "-f", "null", "-"],
                       cwd=stab_dir, check=True)


def push_expr(p, frames):
    z = f"(1+{p}*in/{max(frames, 1)})"
    dx, dy = f"(W*(1-1/{z})/2)", f"(H*(1-1/{z})/2)"
    return (f"perspective=x0={dx}:y0={dy}:x1=W-{dx}:y1={dy}:x2={dx}:y2=H-{dy}:x3=W-{dx}:y3=H-{dy}"
            f":interpolation=cubic:eval=frame")


def blur_bg(lbl_in, lbl_out):
    return (f"[{lbl_in}]scale=384:216:force_original_aspect_ratio=increase,crop=384:216,boxblur=10:3,"
            f"scale={OW}:{OH}:flags=bicubic,eq=brightness=-0.13:saturation=0.85,setsar=1[{lbl_out}]")


def plan(cfg):
    shots, out = cfg["shots"], []
    for i, s in enumerate(shots):
        tr = s.get("tr", "cut")
        t_in = {"cut": 0.0, "fade": 0.5, "fadeblack": 0.8, "whipl": 0.3, "whipr": 0.3}[tr]
        t_in = s.get("tlen", t_in)
        nxt = shots[i + 1]["at"] if i + 1 < len(shots) else cfg["end"]
        # a whip/fade straddles the cut point: it starts t/2 before 'at'
        lead = t_in / 2 if tr in ("whipl", "whipr", "fade") else t_in
        out.append(dict(s, idx=i, tr=tr, t_in=t_in, lead=lead, dur=0.0))
    for i, s in enumerate(out):
        start = s["at"] - s["lead"]
        end = out[i + 1]["at"] - out[i + 1]["lead"] + out[i + 1]["t_in"] if i + 1 < len(out) else cfg["end"]
        s["dur"] = round(end - start, 3)
    return out


def build_shot(s, out_dir, stab_dir):
    out = os.path.join(out_dir, f"{s['idx']:02d}.mp4")
    dur = s["dur"]
    lay = s.get("layout", "single")
    stab = s.get("stab", True)
    tail = f"format=yuv420p,tpad=stop_mode=clone:stop_duration={dur},trim=duration={dur},setpts=PTS-STARTPTS"
    if s["src"].endswith(".mp4"):
        src = Source(s["src"], s.get("from", 0.0), dur)
        args, fc = src.input_args(), f"[0:v]{','.join(src.base)},{tail}[v]"
        note = f"brand {src.w}x{src.h}"
    elif lay == "single":
        src = Source(s["src"], s.get("from", 0.0), dur)
        if stab:
            src.detect(stab_dir)
        args = src.input_args()
        push = s.get("push", 0.04)
        pf = f",{push_expr(push, int(dur * FPS))}" if push else ""
        if src.wide:
            fc = (f"[0:v]{src.chain(stab)}{pf},scale={OW}:{OH}:force_original_aspect_ratio=increase,"
                  f"crop={OW}:{OH},setsar=1,{tail}[v]")
        else:
            fc = (f"[0:v]{src.chain(stab)}{pf},split=2[f][b];{blur_bg('b', 'bb')};"
                  f"[bb][f]overlay=(W-w)/2:(H-h)/2,{tail}[v]")
        note = f"{'wide' if src.wide else 'tall'} aspect {src.aspect:.3f}"
    elif lay == "pair":
        a = Source(s["src"], s.get("from", 0.0), dur)
        b = Source(s["src2"], s.get("from2", 0.0), dur)
        for x in (a, b):
            if stab:
                x.detect(stab_dir)
        args = a.input_args() + b.input_args()
        total = a.w + b.w + GAP
        xa = (OW - total) // 2
        fc = (f"[0:v]{a.chain(stab)},split=2[a][ab];[1:v]{b.chain(stab)}[b];{blur_bg('ab', 'bb')};"
              f"[bb][a]overlay={xa}:0[t];[t][b]overlay={xa + a.w + GAP}:0,{tail}[v]")
        note = f"pair aspects {a.aspect:.3f} + {b.aspect:.3f}"
    elif lay == "columns":
        cols = s["cols"]
        cw = (OW - GAP * (len(cols) + 1)) // len(cols)
        cw -= cw % 2
        args, parts, srcs = [], [], []
        for k, c in enumerate(cols):
            x = Source(c["src"], c.get("from", 0.0), dur)
            if stab:
                x.detect(stab_dir)
            srcs.append(x)
            args += x.input_args()
            parts.append(f"[{k}:v]{x.chain(stab)},scale={cw}:{OH}:force_original_aspect_ratio=increase,"
                         f"crop={cw}:{OH}:(iw-{cw})*{c.get('x', 0.5)}:0,format=yuva420p,"
                         f"fade=in:st={0.15 + 0.3 * k}:d=0.5:alpha=1[c{k}]")
        fc = ";".join(parts) + f";color=c=0x0B0D10:s={OW}x{OH}:r={FPS}:d={dur}[g0]"
        for k in range(len(cols)):
            fc += f";[g{k}][c{k}]overlay={GAP + k * (cw + GAP)}:0:shortest=0[g{k + 1}]"
        fc += f";[g{len(cols)}]setsar=1,{tail}[v]"
        note = "columns " + " ".join(f"{x.aspect:.2f}" for x in srcs)
    else:
        raise SystemExit(f"unknown layout {lay}")
    cmd = [FFMPEG, "-v", "error", "-y", *args, "-filter_complex", fc, "-map", "[v]", "-an",
           "-c:v", "libx264", "-preset", "fast", "-crf", SHOT_CRF, "-r", str(FPS), out]
    subprocess.run(cmd, check=True, cwd=stab_dir)
    got = probe(out)[3]
    return s["idx"], got, note


def join(shots, out_dir, out):
    args, fc = [], []
    for s in shots:
        args += ["-i", os.path.join(out_dir, f"{s['idx']:02d}.mp4")]
        fc.append(f"[{s['idx']}:v]fps={FPS},settb=AVTB,format=yuv420p,setsar=1[s{s['idx']}]")
    last, length = "s0", shots[0]["dur"]
    for s in shots[1:]:
        i, t, tr = s["idx"], s["t_in"], s["tr"]
        lab = f"x{i}"
        if tr == "cut":
            fc.append(f"[{last}][s{i}]concat=n=2:v=1:a=0[{lab}]")
            length += s["dur"]
        else:
            kind = {"fade": "fade", "fadeblack": "fadeblack", "whipl": "slideleft", "whipr": "slideright"}[tr]
            off = round(length - t, 3)
            fc.append(f"[{last}][s{i}]xfade=transition={kind}:duration={t}:offset={off}[{lab}]")
            if tr in ("whipl", "whipr"):    # motion blur across the whip
                fc[-1] = fc[-1][:-len(f"[{lab}]")] + f"[{lab}w]"
                fc.append(f"[{lab}w]gblur=sigma=70:sigmaV=0.01:steps=2:"
                          f"enable='between(t,{off + 0.03:.3f},{off + t - 0.03:.3f})'[{lab}]")
            length = off + s["dur"]
        last = lab
    cmd = [FFMPEG, "-v", "error", "-y", *args, "-filter_complex", ";".join(fc), "-map", f"[{last}]",
           "-an", "-c:v", "libx264", "-preset", "medium", "-crf", SHOT_CRF, "-pix_fmt", "yuv420p", out]
    subprocess.run(cmd, check=True)
    return length


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma list of shot numbers to rebuild")
    ap.add_argument("--no-join", action="store_true")
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(ROOT, "script", "edit.json"), encoding="utf-8"))
    shots = plan(cfg)
    out_dir = os.path.join(ROOT, "edit", "shots4k")
    stab_dir = os.path.join(ROOT, "edit", "stab")
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(stab_dir, exist_ok=True)
    todo = shots
    if a.only:
        want = {int(x) for x in a.only.split(",")}
        todo = [s for s in shots if s["idx"] in want]
    with ThreadPoolExecutor(4) as ex:
        for idx, got, note in ex.map(lambda s: build_shot(s, out_dir, stab_dir), todo):
            need = shots[idx]["dur"]
            flag = "" if abs(got - need) < 0.1 else f"  (expected {need:.2f}s)"
            print(f"shot {idx:02d} {shots[idx]['src']:16} {got:6.2f}s  {note}{flag}", flush=True)
    if not a.no_join:
        total = join(shots, out_dir, os.path.join(ROOT, "edit", "main_cut_4k.mp4"))
        print(f"main_cut_4k.mp4: {total:.2f}s (target {cfg['end']}s)")


if __name__ == "__main__":
    main()
