r"""Final v2 export: 4K picture cut + transparent graphics layer + narration + music, compressed once.

Run after: build_edit.py (edit/main_cut_4k.mp4) and the 4K graphics render (edit/graphics_4k.webm).
Writes exports/AEV_promo_v2_4k.mp4 and exports/AEV_promo_v2_1080p.mp4.
"""
import glob, os, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FF = (glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin\ffmpeg.exe")) or ["ffmpeg"])[0]
p = lambda *a: os.path.join(ROOT, *a)
out4k = p("exports", "AEV_promo_v2_4k.mp4")
subprocess.run([FF, "-v", "error", "-y",
    "-i", p("edit", "main_cut_4k.mp4"),
    "-c:v", "libvpx-vp9", "-i", p("edit", "graphics_4k.webm"),   # libvpx decoder keeps the alpha
    "-i", p("audio", "vo", "narration_full.wav"),
    "-i", p("motion", "film", "assets", "music_bed.wav"),
    "-filter_complex",
    "[1:v]format=yuva420p,scale=3840:2160[g];[0:v][g]overlay=0:0:shortest=0,format=yuv420p[v];"
    "[2:a]aresample=48000,apad[vo];[3:a]aresample=48000[m];"
    "[vo][m]amix=inputs=2:normalize=0:duration=longest,atrim=0:156,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
    "-map", "[v]", "-map", "[a]", "-t", "156",
    "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out4k], check=True)
subprocess.run([FF, "-v", "error", "-y", "-i", out4k, "-vf", "scale=1920:1080:flags=lanczos",
    "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy",
    "-movflags", "+faststart", p("exports", "AEV_promo_v2_1080p.mp4")], check=True)
print("done:", out4k)
