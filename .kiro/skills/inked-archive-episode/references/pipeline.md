# Pipeline: every command, in order

Conventions for this file:
- `$R` is the repo root (`/projects/sandbox/youtube-content`) and `$V` is the episode's `epNN-slug/v2` folder.
- `P=$R/tools/venv/bin/python`, `FF=$R/tools/ffmpeg`.
- Run long jobs **in the foreground** with a long timeout (up to 1,800,000 ms). Background jobs are killed when the command returns. All long steps can be resumed: they skip finished files, so just run them again.

## 0. Tools

`tools/` is git-ignored, so a fresh clone has none of it. Check first:

```bash
ls $R/tools/{ffmpeg,venv/bin/python,esrgan/RealESRGAN_x4plus_anime_6B.pth,u2net,hf/hub}
```

If anything is missing, rebuild it. `pip install --user` fails because `/root/.local` is read-only, so everything goes into the venv:

```bash
cd $R && bash setup.sh --extras            # ffmpeg symlink, fonts, rhubarb
python3 -m venv tools/venv
tools/venv/bin/pip install torch --index-url https://download.pytorch.org/whl/cpu
tools/venv/bin/pip install spandrel "rembg[cpu]" faster-whisper transformers soundfile scipy opencv-python-headless pillow gdown numpy
mkdir -p tools/esrgan && curl -L -o tools/esrgan/RealESRGAN_x4plus_anime_6B.pth \
  https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.2.4/RealESRGAN_x4plus_anime_6B.pth
# the first run of depth.py / voice_prep.py downloads the models into tools/hf: unset HF_HUB_OFFLINE that one time
# the first run of build_sprites.py downloads isnet-general-use into tools/u2net
# prep_clips.py reads the Veo watermark's usual top-left position (in the 1280x720 clip) from tools/:
tools/venv/bin/python -c "import numpy as np; np.save('tools/veo_wm_alpha.npy', np.array([1100, 540]))"
```

Pillow must have RAQM for Devanagari shaping: `$P -c "from PIL import features;print(features.check('raqm'))"` should print True.

## 1. New episode

```bash
cd $R && bash .kiro/skills/inked-archive-episode/scripts/new_episode.sh 02 lakshman-rekha
```

This copies the generic code into `$V` and creates empty `shots.py` (helpers only), an empty `CUES` table in `audio/synth.py`, `scenes.json = []` and a `.gitignore` for media.

Then write `epNN/RESEARCH.md` and `epNN/SCRIPT.md` (see research-and-script.md), and:

```bash
$P $V/script_to_scenes.py $R/epNN-slug      # prints scene count, words, estimated minutes
```

## 2. Images (after the user shares the Flow Drive folder)

```bash
cd $V/images && $P -m gdown --folder "DRIVE_FOLDER_URL" -O drive          # a single file: gdown -O name "https://drive.google.com/uc?id=ID"
```

1. **Match the files to codes.** Flow names are random. Make a contact sheet (e.g. 6 columns with the file index printed), look at it, and copy each image to `images/flow/<code>.png` using the codes in `ASSET_PROMPTS.md`. Tell the user which codes are missing or rejected, and why (extra fingers, cut-off feet, wrong face, text in image).
2. **Reused assets:** copy earlier episodes' files from `images/clean/<code>.png` straight into this episode's `images/clean/`. They are already clean.
3. **Watermark:**
   ```bash
   cd $V && $P flow_clean.py images/flow images/clean
   ```
   The script prints the mark position and strength per file. "not found" on a plain image is fine. Spot-check the bottom-right corner of 3–4 images at 2x zoom.
4. **Upscale 2x** (Real-ESRGAN anime, tiled; about 20–40 s per image on CPU; the argument is a time limit in minutes, so rerun until "done"):
   ```bash
   cd $V/images && $P ../upscale.py 25
   ```
5. **Sprites** (rembg isnet). First edit the `GHOST` and `GLOW` sets at the top of `build_sprites.py`:
   - `GHOST` = translucent figures on black (shadow Sita, spirits)
   - `GLOW` = glowing figures on black (golden Sita, Agni, devatas, glowing props)
   - anything else = normal figures on light grey
   ```bash
   cd $V/images && U2NET_HOME=$R/tools/u2net $P ../build_sprites.py
   ```
   **Check every GLOW sprite on a mid-grey background.** rembg often keeps the dark glow halo, which shows as a black box (the Ep01 `pose_sita_golden_radiant` bug). Fix it by using a normal-background pose plus `glow=` in `shots.py`, or by tightening the mask.
6. **Depth maps** for backgrounds:
   ```bash
   cd $V && $P depth.py images
   ```

## 3. Voice (after the user shares the ElevenLabs takes)

Put the takes in `$V/voice_el/` as `NN_<scene_id>.mp3`. Rename them if the user named them differently; match by listening order or by the Whisper text.

```bash
cd $V && $P voice_prep.py . --model medium
```

- The script writes `voice_el/enh/*.wav` (48 kHz mono, trimmed, EQ, compressed), `voice_el/transcripts.json` (Whisper word times) and `voice_el/plan.json` (scene start, duration, voiceAt; 0.45 s lead and 0.9 s tail).
- **Check every `sim` value.** Below about 0.6 means the take is cut short, a different scene, or has garbled words. Listen to those; the user may need to regenerate them. Proper-noun spelling differences keep `sim` around 0.8–0.9, which is normal.
- Whisper medium takes about 10 s per take on CPU. Use `--model small` for quick checks.

## 4. Shot list and Veo start frames

`shots.py` holds the episode: `SCENES[id] = {"shots": [...], "texts": [...]}` and `CLIPS[id] = [(clip, t0, t1, clip_in, speed)]`. Read Ep01's `shots.py` for real examples of every feature.

- **Shot:** `dict(span=(a, b), bg="bg_code", cam=cam(z0, z1, x0, x1, y0, y1), sprites=[S(...)], fx=[...], fx_back=[...], grade=(r, g, b))`. The span is a fraction of the scene.
- **Sprite:** `S("pose_code", x, y, h, x1=, y1=, h1=, d=depth, fi=(fade in), fo=(fade out), anim="breathe|walk|run|float|none", flip=True, tint=DAY|DUSK|NIGHT|FIRE|RED|COLD, glow=0.6, glowcol=(r, g, b), a=alpha, rot=, shadow=False)`. Here x is the feet position, y the feet height, and h the height as a fraction of frame height.
- **Effects:** `embers`, `fireflies`, `motes`, `petals`, `fog`, `glow`, `flash`, `arrow`, `line` (a glowing line drawn over time, as used for the Lakshman rekha), `ash`, `grade`, `rays`.
- **Texts:** `T(text, (t0, t1), x, y, size, col)`; `stamp(text, (t0, t1))` for source labels; `font="en"` for Cinzel.

Review loop (fast):

```bash
cd $V && $P render.py sheet                       # one frame per shot -> shot_sheet.jpg (read it)
$P render.py sheet scene_a,scene_b sheet_x.jpg    # only some scenes
$P render.py stills 12.5,40,61                    # full-res frames -> stills/
```

**Start frames for Veo:** for each clip in `VIDEO_PROMPTS.md`, compose the frame in `shots.py` (background plus posed sprites, no text) and render it with `NO_TEXT=1 $P render.py stills T`. You can also take a Flow "full scene" image (`scene_*`) directly. Save them as `video_start/clipNN_name.png` at 1920×1080. Make sure there are no black patches, cut-off limbs or text. Zip them, upload to Gofile, and send the link with `VIDEO_PROMPTS.md`.

## 5. Veo clips (after the user shares them)

1. Download them to `$V/clips/`.
2. **Match** each clip to its start frame by comparing the clip's first frame with every `video_start/*.png` (smallest mean absolute difference after resizing both to 320×180). Rename to `clipNN_name.mp4`, and record the match in `clip_match.json`. Duplicates: keep the better one and delete the other, and tell the user which one you kept.
3. **Process** (Veo ✦ watermark: per-frame strength fit, chroma inpaint, Lanczos to 1080p, light sharpen; frames in `clips_proc/<name>/f%04d.jpg`):
   ```bash
   cd $V && $P prep_clips.py
   ```
   Check the corner of a few frames from every clip.
4. Add the clips to `CLIPS` in `shots.py`: `(name, t0, t1, clip_in, speed)`, where t0 and t1 are seconds within the scene, clip_in is the start second inside the clip, and speed is 0.7–1.0 to stretch a short clip. There is a 0.5 s crossfade at each end. Pick the clip segment where the motion is best and no face drifts.
5. Reused clips from older episodes: copy their `clips_proc/<name>/` folders.

## 6. Music and SFX (copyright-free, generated)

Fill `CUES` in `$V/audio/synth.py` with one line per scene id: `"scene": (mood, [beds], [(fraction, effect)])`.
- Moods: mystery, title, archive, calm, wonder, chase, tension, danger, sad, war, cold, divine, secret, devot, mystic, reflect.
- Beds: crickets, wind, stormwind, fire, smallfire, candle, birds, river.
- Effects: rumble, arrow, whoosh, ignite, bell.
- New moods or effects are plain numpy functions in the same file.

```bash
cd $V/audio && $P synth.py            # -> music.wav, sfx.wav (about 1 min)
cd $V && $P mix.py .                  # -> audio/voice_el.wav, audio/final_mix_el.m4a at -14 LUFS, ducked under the voice
$FF -hide_banner -i audio/final_mix_el.m4a -af ebur128 -f null - 2>&1 | grep -A1 Integrated   # expect about -14
```

Listen-check by rendering a 30 s preview MP3 of a busy scene and sharing it if the user wants to hear it.

## 7. Render and encode

```bash
cd $V && $P render.py frames 8        # about 65 ms/frame with 8 workers, so an 8.5 min episode (12k frames) takes about 13 min; resumable
```

Re-render one part: delete those frames (`f{sec*24:06d}.jpg` for the seconds concerned) and run the same command again.

**QA before encoding:**
- Shot sheet and clip boundaries: render stills at each clip's t0 − 0.3, t0 + 0.6, t1 − 0.6 and t1 + 0.3 into one sheet and read it. Look for seams, pops, duplicate characters, sprites floating or sliding, black halos, and text over faces.
- Sprite jitter is solved by sub-pixel compositing (`comp(..., sub=True)`). Don't round positions.

```bash
cd $V && ./encode.sh                  # two-pass x264, bitrate from the length to land at about 235 MB, -> final/epNN_slug_1080p.mp4 (about 11 min)
```

Verify the result with `ffprobe`-style output from `$FF -i final/....mp4` (24 fps, 1920×1080, AAC, duration matching the plan) and extract 6–9 frames into one sheet to look at.

## 8. Subtitles, chapters, thumbnail

```bash
cd $V && $P make_subs.py              # final/subtitles_hi.srt + final/chapters.txt (the "chapter" fields in scenes.json)
```

Check: the first chapter is at 0:00, there are at least 3 chapters, and each lasts 10 s or more. Subtitles have no overlaps and no chunk longer than about 60 characters.

Thumbnail: edit the sprites, backgrounds and texts in `make_thumb.py` (Ep01: golden Sita vs Shadow Sita, "असली VS छाया?", a red badge), then run `$P make_thumb.py` and read `chk_thumb.jpg`. Rules: 1280×720, 2–3 huge words, faces large, high contrast, one red badge, nothing important in the bottom-right corner (YouTube puts the duration there).

## 9. Shorts

See shorts-upload-delivery.md §1.
