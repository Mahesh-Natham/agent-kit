# Pipeline: commands and settings

Paths are relative to the video project folder. Templates are in `<skill>/templates/`.

## 0. Tools (Windows)

- ffmpeg with vidstab (Gyan full build, installed by winget), not on PATH. In bash:
  ```bash
  FF=$(ls -d "$LOCALAPPDATA"/Microsoft/WinGet/Packages/Gyan.FFmpeg*/*/bin | head -1); export PATH="$(cygpath -u "$FF"):$PATH"
  ```
  Python scripts find it themselves (`glob %LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin\ffmpeg.exe`).
- HyperFrames CLI: `node C:/Users/Mahesh/.claude/skills/hyperframes/scripts/plugin-cli.mjs <cmd>` run inside the HyperFrames project folder.
- Python venv on F: (`_tools\venv`) for edge-tts, Kokoro, soundfile, numpy, PIL. Set `PYTHONIOENCODING=utf-8`.
- Run downloaded or third-party files only in their own folder with `python -I`.

## 1. Look (cheap)

- `ffprobe -v error -show_entries stream=width,height,sample_aspect_ratio,r_frame_rate:stream_side_data=rotation:format=duration -of json <clip>`
- Display size = `width × SAR` by `height`; a ±90° rotation swaps them. Aspect ≥ 1.5 is wide, otherwise tall.
- `timeline_strips.py --every 3` (one row of frames per clip) and `contact_sheet.py`: pick moments by time from one image.
- Write keepers to `scripts/selects.json`: `{"selects":[{"id":"07","name":"side_pass","clip":"140130","in":3.0,"out":9.5,"rot":"cw"}]}`.
- Ask once for the story order if the footage is a journey (for example "first clip 141407, last ones 140711, 140910, 141016").

## 2. Plan

`script/edit.json`: `{"end":156,"shots":[{"at":25.5,"src":"02","from":1,"t":"fadeblack","tlen":0.6,"layout":"single","push":0.05,"stab":true}]}`
- `layout`: `single` (true shape; tall clip centred over a blurred copy), `pair` (two tall clips side by side, gap 24 px), `columns` (4 full-height columns for a collage).
- `t`: `cut` (0), `fade` (0.5), `fadeblack` (0.8, leads the cut), `whipl`/`whipr` (0.3, centred on `at`).
- Brand files (`brand/intro_4k.mp4`) as a source: `"stab": false`; a short source is held by `tpad` clone.
- Section starts are where the graphics layer draws its bar wipes and lower thirds.

## 3. Picture (`build_edit.py`)

- Per shot: rotate (`transpose=1/2` or `hflip,vflip`), `scale=W:H:flags=lanczos,setsar=1,fps=30` at true display size (wide fits 3840 wide, tall fits 2160 high).
- Stabilise: pass 1 `vidstabdetect=shakiness=6:accuracy=15:result=<name>.trf` (run with cwd = `edit/stab`, because Windows drive colons break the path), pass 2 `vidstabtransform=input=<name>.trf:smoothing=24:optzoom=2:zoomspeed=0.2:interpol=bicubic,unsharp=5:5:0.5:3:3:0`.
- Push-in: `perspective` with corners moved by `z = 1 + p*in/frames`, `interpolation=cubic:eval=frame`.
- Blurred background: scale to 384×216 cover, `boxblur=10:3`, scale up to 3840×2160, `eq=brightness=-0.13:saturation=0.85`.
- Shot length = next start − own start + next transition length.
- Join: concat for cuts, `xfade` otherwise; every input `fps=30,settb=AVTB,format=yuv420p,setsar=1`. Whips add `gblur=sigma=70:sigmaV=0.01:steps=2` only during the transition window.
- `--only 3,5` rebuilds those shots and rejoins; `--only 99` only rejoins. A full 4K build is about 5 min of join on this PC; run it in the background.

## 4. Voice

- `script/vo_lines.json`: `{"engine":"edge","voice":"en-IN-NeerjaExpressiveNeural","sections":[{"id":"03_outbound","start":25.5,"slot":30,"lines":[{"text":"And people noticed!","speed":0.95,"pause":0.4,"gain":1}]}]}`
- Write for the ear: short lines, `!` and `?` for lift, one idea per line, pauses between beats.
- `make_vo.py`: one phrase at a time (cached in `audio/vo/_cache`), trims silence, fades, applies gain and pause, normalises all sections to one shared peak (0.89), writes `audio/vo/<section>.wav` and `narration_full.wav` placed at section starts. Print each section's length against its slot; trim a line if it overruns.
- Offline fallback: Kokoro (`af_heart`, `bm_george`) in the same venv.
- Get word onsets (`hyperframes transcribe`) when titles must land on spoken words.

## 5. Music

- Sign in check: `hyperframes auth status`; then `hyperframes media-use resolve --type bgm --intent "<mood>" --project <film project>`.
- `make_music_bed.py`: splice to the film length with a 3 s crossfade, duck under narration (0.22 under voice, 0.75 clear, 0.5 s ramps by cumsum moving average), 1.5 s fade in, 3 s fade out.

## 6. Graphics (HyperFrames)

- Separate projects for `motion/intro` (about 17.5 s), `motion/outro` (about 20 s), and `motion/film` (the titles layer only: transparent body, root mounts `compositions/titles.html`, no video or audio).
- Templates: `templates/motion/intro.html`, `outro.html`, `titles.html`. Copy, then change variables (`data-composition-variables`), not code.
- Logos from JPEG: key white to alpha, then crop:
  ```python
  a=np.asarray(im).astype(float); d=255-a.min(axis=2); alpha=np.clip((d-12)*255/70,0,255)
  ```
  Upscale small logos 3× with LANCZOS + light unsharp before keying.
- Vehicle and product frames for cards: grab from the stabilised 4K shots (`ffmpeg -ss <t> -i edit/shots4k/09.mp4 -frames:v 1 -vf scale=1920:-2`).
- Check: `check --json` (save to a file, parse with `json.JSONDecoder().raw_decode`, since the output has trailing text). Must be ok; fix text under 28 px and lines on screen too briefly. Warnings `film_silent`, `dead_stretch` and `first_frame_empty` are expected for overlays and holds.
- Snapshot only the moments you changed: `snapshot --at 1.6,3.6,6.4` and read the contact sheet.
- Render: `render --resolution 4k -q delivery -o <abs path>.mp4`; titles layer `render --resolution 4k --format webm -o edit/graphics_4k.webm`. Renders queue one at a time.

## 7. Final mix (`final_mix.py`)

```
ffmpeg -i edit/main_cut_4k.mp4 -c:v libvpx-vp9 -i edit/graphics_4k.webm -i audio/vo/narration_full.wav -i <music_bed.wav>
 -filter_complex "[1:v]format=yuva420p,scale=3840:2160[g];[0:v][g]overlay=0:0:shortest=0,format=yuv420p[v];
  [2:a]aresample=48000,apad[vo];[3:a]aresample=48000[m];[vo][m]amix=inputs=2:normalize=0:duration=longest,atrim=0:<END>,loudnorm=I=-14:TP=-1.5:LRA=11[a]"
 -map [v] -map [a] -t <END> -c:v libx264 -preset slow -crf 16 -profile:v high -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart <4k>.mp4
```
Then 1080p: `scale=1920:1080:flags=lanczos`, CRF 18, `-c:a copy`. Preview: 1280 wide, CRF 27, AAC 128k (about 19 MB for 156 s).
Name outputs with `next_name.py`.

## 8. Check

- `ffprobe` duration and size of every output; `ebur128` loudness near -14 LUFS.
- One 4×4 contact sheet at section starts, wipes, titles and the collage (ffmpeg `-ss` per frame, PIL to tile, 480×270 cells).
- For anything odd, crop that band at full size, and compare with the layer it comes from (raw intro render vs final) to find which layer causes it.
- Then send the 720p preview with SendUserFile, and say where the 4K and 1080p files are.
