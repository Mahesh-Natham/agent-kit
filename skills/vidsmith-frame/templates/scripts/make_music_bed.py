r"""Fit the music track to the film length and dip it under the narration.

Run:  _tools\venv\Scripts\python.exe scripts\make_music_bed.py
Reads motion\film\.media\audio\bgm\bgm_001.wav and audio\vo\narration_full.wav,
writes motion\film\assets\music_bed.wav.
"""
import os
import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILM_S = 156.0
LOW, HIGH = 0.22, 0.75      # music level under the voice / on its own
SPLICE = (60.0, 25.0, 3.0)  # play 0-60 s, crossfade (3 s) into 25 s onward, so the ending lands on the credits

m, sr = sf.read(os.path.join(ROOT, "motion/film/.media/audio/bgm/bgm_001.wav"), dtype="float32", always_2d=True)
a_end, b_start, xf = SPLICE
A, B = m[: int(a_end * sr)], m[int(b_start * sr):]
x = int(xf * sr)
r = np.linspace(0, 1, x, dtype=np.float32)[:, None]
bed = np.concatenate([A[:-x], A[-x:] * np.cos(r * np.pi / 2) + B[:x] * np.sin(r * np.pi / 2), B[x:]])[: int(FILM_S * sr)]

vo, vsr = sf.read(os.path.join(ROOT, "audio/vo/narration_full.wav"), dtype="float32")
hop = int(0.05 * vsr)
act = np.array([np.abs(vo[i:i + hop]).max() > 0.02 for i in range(0, len(vo), hop)])
held = np.zeros_like(act)
for i in np.where(act)[0]:
    held[max(0, i - 6): i + 24] = True          # dip 0.3 s before she speaks, hold 1.2 s after
env_t = np.arange(len(held)) * 0.05
t = np.arange(len(bed)) / sr
target = np.interp(t, env_t, np.where(held, LOW, HIGH), right=HIGH).astype(np.float32)
n = int(0.5 * sr)                                # 0.5 s moving average = smooth ramps
c = np.cumsum(np.concatenate([np.zeros(n, np.float32), target]))
g = (c[n:] - c[:-n]) / n
g[: int(1.5 * sr)] *= np.linspace(0, 1, int(1.5 * sr))
g[-int(3 * sr):] *= np.linspace(1, 0, int(3 * sr))
bed = bed * g[:, None]
bed *= min(1.0, 0.9 / np.abs(bed).max())
sf.write(os.path.join(ROOT, "motion/film/assets/music_bed.wav"), bed, sr)
print(f"music bed {len(bed) / sr:.1f}s, peak {np.abs(bed).max():.2f}, {sr} Hz")
