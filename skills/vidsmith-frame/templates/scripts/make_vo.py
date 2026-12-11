r"""Record the narration from script\vo_lines.json phrase by phrase, with Kokoro (local) or edge-tts (Microsoft neural voices).

Each line gets its own speed, pause and gain, so the read has rhythm instead of a flat recital.
Run:  _tools\venv\Scripts\python.exe scripts\make_vo.py [section_id ...]
Writes audio\vo\<section>.wav and audio\vo\narration_full.wav (every section placed at its start time).
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("HF_HOME", os.path.join(ROOT, "_tools", "cache", "huggingface"))
os.environ.setdefault("TORCH_HOME", os.path.join(ROOT, "_tools", "cache", "torch"))

import asyncio
import glob
import hashlib
import subprocess

import numpy as np
import soundfile as sf

SR = 24000
TOTAL_S = 136.0          # length of the edit before the outro
PEAK = 0.89              # one shared loudness target for every section


def trim(w, thr=0.01, pad=0.03):
    """Cut the silence Kokoro leaves around a phrase, keeping a short natural tail."""
    idx = np.where(np.abs(w) > thr)[0]
    if not len(idx):
        return w
    a = max(idx[0] - int(pad * SR), 0)
    b = min(idx[-1] + int(pad * 2 * SR), len(w))
    return w[a:b]


def fade(w, ms=8):
    n = min(int(SR * ms / 1000), len(w) // 2)
    if n:
        ramp = np.linspace(0, 1, n, dtype=np.float32)
        w[:n] *= ramp
        w[-n:] *= ramp[::-1]
    return w


def ffmpeg_exe():
    hits = glob.glob(os.path.join(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages"),
                                  "Gyan.FFmpeg*", "*", "bin", "ffmpeg.exe"))
    return hits[0] if hits else "ffmpeg"


def edge_line(text, voice, speed, cache_dir):
    """Microsoft neural voice via edge-tts (free, no key). Cached so a rerun only fetches changed lines."""
    import edge_tts
    rate = f"{round((speed - 1) * 100):+d}%"
    key = hashlib.sha1(f"{voice}|{rate}|{text}".encode()).hexdigest()[:16]
    mp3 = os.path.join(cache_dir, key + ".mp3")
    if not os.path.exists(mp3):
        asyncio.run(edge_tts.Communicate(text, voice, rate=rate).save(mp3))
    raw = subprocess.run([ffmpeg_exe(), "-v", "error", "-i", mp3, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def main():
    cfg = json.load(open(os.path.join(ROOT, "script", "vo_lines.json"), encoding="utf-8"))
    voice = cfg["voice"]
    engine = cfg.get("engine", "kokoro")
    out_dir = os.path.join(ROOT, "audio", "vo")
    cache_dir = os.path.join(out_dir, "_cache")
    os.makedirs(cache_dir, exist_ok=True)
    if engine == "kokoro":
        from kokoro import KPipeline
        pipe = KPipeline(lang_code=voice[0], repo_id="hexgrad/Kokoro-82M")
    wanted = set(sys.argv[1:])

    sections = {}
    for sec in cfg["sections"]:
        if wanted and sec["id"] not in wanted:
            continue
        parts = []
        for ln in sec["lines"]:
            if engine == "edge":
                w = edge_line(ln["text"], voice, ln["speed"], cache_dir)
            else:
                chunks = [np.asarray(a, dtype=np.float32) for _, _, a in pipe(ln["text"], voice=voice, speed=ln["speed"])]
                w = np.concatenate(chunks)
            w = fade(trim(w))
            w *= 10 ** (ln.get("gain", 0) / 20)
            parts += [w, np.zeros(int(ln["pause"] * SR), dtype=np.float32)]
        sections[sec["id"]] = (sec, np.concatenate(parts))

    # same gain for all sections so the level stays even across the film
    top = max(np.abs(w).max() for _, w in sections.values())
    full = np.zeros(int(TOTAL_S * SR), dtype=np.float32)
    print(f"{'section':14} {'length':>7} {'slot':>5}  fits")
    for sid, (sec, w) in sections.items():
        w = w * (PEAK / top)
        sf.write(os.path.join(out_dir, sid + ".wav"), w, SR)
        s = int(sec["start"] * SR)
        e = min(s + len(w), len(full))
        full[s:e] += w[: e - s]
        dur = len(w) / SR
        print(f"{sid:14} {dur:6.1f}s {sec['slot']:4}s  {'yes' if dur <= sec['slot'] - 0.5 else 'TOO LONG'}")
    if not wanted:
        sf.write(os.path.join(out_dir, "narration_full.wav"), full, SR)
        print("full track ->", os.path.join(out_dir, "narration_full.wav"))


if __name__ == "__main__":
    main()
