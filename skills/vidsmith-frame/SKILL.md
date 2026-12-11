---
name: vidsmith-frame
description: Mahesh's own video-editing workflow, built from the AEV promo and every fix found while making it. Use it for ANY video job - editing phone or drone footage, a promo, reel, demo or event video, trimming clips, stabilising shaky shots, fixing stretched or squashed footage, upscaling to 4K, transitions, an animated intro or outro, titles, end credits, a voice-over, music, a vertical short, or re-exporting a video - even when he does not name this skill. Pairs with the hyperframes, media-use and hyperframes-registry skills, which it routes to for graphics and media.
---

# Vidsmith Frame

Turn raw footage into a finished, professional promo the way Mahesh likes it, in the fewest turns and tokens. Every rule here came from a real correction or a real bug; follow them before improvising.

**Start of every video job (in this order, cheap):**
1. Read `.evolve/lessons.md` in this skill folder: proven lessons from earlier jobs.
2. Read the project's notes file if it exists (`PROJECT.md` in the video folder, or the memory file for the project). Otherwise create one from `references/project-notes-template.md`.
3. Then follow the phases below. Load a reference file only when its phase starts.

## How Mahesh wants it

- **Phases, in order, core first:** picture cut → voice → music → graphics → polish. Get a watchable version out early; polish later.
- **Cost is tight.** Judge footage from contact sheets and timeline strips (`templates/scripts/timeline_strips.py`, `contact_sheet.py`), probe with ffprobe, check numbers with scripts. Look at frames as one contact sheet, never one screenshot per frame. Long renders go in the background.
- **Plain language** in answers. Status = a compact `Phase | Done | Left` table plus at most 3 lines.
- **Back up before restructuring** a file he or you built: `backup/<YYYY-MM-DD>_<what>/`.
- **Quality bar he holds:** no stretched or squashed subject, no shake, no visible re-compression, transitions that feel designed (not default slides or zooms), real logos and real photos, finished-product wording (no "placeholder", no fake Subscribe or Watch-next boxes unless asked).
- **Voice:** Indian English, expressive (edge-tts `en-IN-NeerjaExpressiveNeural`), phrase by phrase with its own pace and pause. Remove all original camera sound.
- **Look he likes:** the HyperFrames "Cyera brand video" style. See `references/style.md`.
- **Credits:** names and order exactly as he gives them; confirm faculty titles. Keep them as variables so a change is one line.
- **Deliver:** 4K master + 1080p copy, plus a small 720p preview (under about 25 MB) to send to his phone.

## Phases

| # | Phase | Do | Read |
|---|---|---|---|
| 1 | Look | Probe every clip: size, **SAR**, rotation, fps, length. Timeline strips + contact sheet. List keepers in `selects.json` (clip, in, out, rotation, note). | `references/pipeline.md` §1 |
| 2 | Plan | `script/edit.json`: shot list with `at`, source, `from`, layout (single, pair, columns), transition. Sections of 10–30 s with a story: hook, intro, journey, close-ups, collage, reactions, return, closing, outro. | §2 |
| 3 | Picture | `build_edit.py`: each shot from **raw**, at its true display size, stabilised, 4K, CRF 12 intermediates; join with cuts/xfade. | §3 |
| 4 | Voice | `script/vo_lines.json` → `make_vo.py` → one narration WAV at section start times. Check each section fits its slot. | §4 |
| 5 | Music | HeyGen catalog via `media-use` (`resolve --type bgm`), then `make_music_bed.py`: splice to length, duck under the voice. | §5 |
| 6 | Graphics | HyperFrames: intro, outro, titles layer (transparent WebM). `check` must pass; snapshot key times. | `references/style.md`, §6 |
| 7 | Final | `final_mix.py`: picture + alpha graphics + voice + music, loudnorm -14 LUFS, compress once. Then 1080p + 720p preview. | §7 |
| 8 | Check | Duration, loudness, a 16-frame contact sheet across the film, crops of any suspicious area. | §8 |
| 9 | Learn | Log the run and gate lessons (below). | |

Templates for every phase are in `templates/` (copy into the project's `scripts/`, `script/`, `motion/…/compositions/`, then adapt paths, clip names and timings). They are the exact files that produced the AEV promo.

## Problems already solved (check here before debugging)

| Symptom | Cause | Fix |
|---|---|---|
| Vehicle or people look stretched or squashed | Phone clips stored 2160×2160 with SAR 9:16 (really vertical), or SAR 16:9 (really landscape); the SAR was ignored | Display size = width × SAR; swap after a transpose; `scale=W:H,setsar=1`. Never force a frame into 16:9. Tall clips: centred over a blurred copy, or two side by side |
| Shaky handheld shots | Phone shake; zoompan push-ins add jitter | Two-pass `vidstabdetect=shakiness=6:accuracy=15` → `vidstabtransform=smoothing=24:optzoom=2:zoomspeed=0.2:interpol=bicubic,unsharp=5:5:0.5`; push-in via `perspective … eval=frame` (sub-pixel), not zoompan |
| Soft, blocky picture | Several lossy passes (selects → cut → overlay → export) | Build shots straight from raw in 4K, CRF 12 intermediates, compress once at the end (x264 slow CRF 16) |
| Clunky transitions | Default slides, circles, zooms | Cuts on action; whip pans (`slideleft/right` 0.3 s + horizontal `gblur` sigma 70); angled brand-colour bar wipes drawn by the graphics layer over hard cuts at section changes; `fadeblack` only into and out of the intro and outro |
| `xfade`: "timebase do not match" | Inputs with different timebases | Normalise every input: `fps=30,settb=AVTB,format=yuv420p,setsar=1` (in that order) |
| Graphics overlay loses transparency | ffmpeg's default VP9 decoder drops alpha | Put `-c:v libvpx-vp9` **before** the WebM `-i`; then `format=yuva420p` and `overlay` |
| Faint blurred line or ghost text when no title shows | Text shadow peeks outside its `overflow:hidden` mask | Hide masked text with `autoAlpha: 0` outside its on-screen window (`tl.set` before entry and after exit) |
| `render`/`check`: "ffprobe not found" | ffmpeg not on PATH | Prepend the Gyan ffmpeg `bin` (see `references/pipeline.md` §0) before any HyperFrames command |
| Render result is missing my last edit | Renders run one at a time; a queued render read the old file, or you edited after it started | Do not edit a composition while its render is queued or running; re-render after the change, and verify a frame from the output file |
| Music script hangs | `np.convolve` with a very long kernel | Moving average by `cumsum` difference |
| Python prints crash (`UnicodeEncodeError`) | Windows console codepage | `PYTHONIOENCODING=utf-8` |
| HyperFrames check: text under 28 px, lines read too fast, two roots | Lint rules | 28 px minimum; hold a line ≥ 0.5 s + 0.3 s/word; one `data-composition-id` root per project; set initial states with `gsap.set` (not `tl.set` at 0) |
| C: drive full | Models, caches, venv | Keep venv, caches and big intermediates on F: (`_tools\venv`, `_tools\cache`) |
| Logo with a white box | JPEG logo | Key white to alpha (`references/pipeline.md` §6), crop to content |

## Names (unique, never overwrite)

- Exports: `exports/<Project>_<cut>_v<NN>_<YYYYMMDD>.mp4`, for example `AEV_promo_v03_20261211_4k.mp4`. Get the next free name with `python templates/scripts/next_name.py <exports_dir> <Project>_<cut> [suffix]`. Older versions stay.
- Shots `edit/shots4k/NN.mp4`; renders `brand/intro_4k.mp4`, `brand/outro_4k.mp4`, `edit/graphics_4k.webm`; logs in `analysis/`.
- A new project gets its own short code (for example `AEV`, `EXPO24`) used in every export name.

## Learn after every job (self-improving)

The skill keeps its own brain in `.evolve/` (run by the `self-evolve` scripts; `SE` = `~/.claude/skills/self-evolve/scripts`, root = this skill folder):

1. After each video job (or a big step of one): `python SE/log_run.py --root <this skill> --task "<project>: <what>" --outcome pass|corrected|fail --note "<the fix or the correction>"`.
2. A new problem→fix, or a correction from Mahesh, is a **candidate**. When the same kind shows in 2+ runs, or he states it as a rule, promote it: `python SE/gate.py --root <this skill> propose --add "When …, do … (because …)" --evidence R00x,R00y` (or `--user-stated`), then `accept --tier evidence`.
3. When a lesson is proven across projects, move it into the table above (edit SKILL.md, keep it short) and delete the lesson.
4. Tell Mahesh in one line what was logged or learned.

Project facts (credits, colours, voice for one project) go in that project's notes or memory, not here.

## Reference files

- `references/pipeline.md`: commands and settings for each phase, including the ffmpeg PATH line, probes, filters, and the final mix.
- `references/style.md`: the Cyera-style look (colours, type, beats of the intro and outro, wipes, lower thirds, collage).
- `references/project-notes-template.md`: what to ask or record for a new project.
- `references/aev-example.md`: the AEV promo as a worked example (timeline, sections, narration timing, what was fed back).
