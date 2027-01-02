# Lessons learned (Ep01)

## Sandbox

- **`/tmp` can't be read back.** Write check images and temp files inside the project, or in `/projects/sandbox/.research/`.
- **Background jobs die when the command returns.** Run long jobs in the foreground with `timeout` up to 1,800,000 ms. Split very long jobs: every step can be resumed.
- **`pkill` can kill your own shell** (exit 143/137). Avoid it.
- **`/root/.local` is read-only.** Use `tools/venv`. `pip install --user` fails.
- **`gh pr …` / `gh issue …` fail** (GraphQL). Use `gh api` REST.
- `remote_web_search` refuses religious topics. Fetch sources directly (see research-and-script.md).

## Images

- Flow and Gemini put a white ✦ about 176 px from the bottom-right corner (1344×756 and 1376×768 outputs). `flow_clean.py` finds it, fits its strength and reverses the blend.
- Blur: upscale **every** image 2x with Real-ESRGAN anime_6B (`upscale.py`). Backgrounds are rendered at 1.3× cover size.
- **Glow sprites from rembg keep a dark halo.** It shows as a black rectangle on light backgrounds (Ep01 5:56, found only in the final QA). Check GLOW sprites on grey, or use a normal pose with `glow=`.
- Sprite jitter: sub-pixel compositing (`sub=True`). Never round positions.
- Local SDXL characters were a dead end (inconsistent faces, extra horns, a duplicate Sita). Don't go back to them.

## Voice

- Edge TTS sounded flat and "AI". ElevenLabs v3 with emotion tags fixed it.
- **faster_whisper fails on these MP3s** (`metadata_errors`). Decode to WAV and read it with soundfile. **Resample to 16 kHz** before `transcribe()`. Passing 48 kHz gives nonsense text without any error.
- `difflib.SequenceMatcher` needs `autojunk=False` for strings over 200 characters, or long takes score falsely low.
- All takes are trimmed, then placed at `voiceAt` with a 0.45 s lead and 0.9 s tail. The video re-times itself to the voice, so never ask the user to match lengths.

## Video clips

- Veo clips are 24 fps, so the episode renders at 24 fps too (no judder from mixing frame rates).
- The Veo ✦ strength varies per frame. Fit it per frame and smooth over 13 frames; inpaint the chroma.
- Duplicate clips for one start frame: keep the better one and delete the other (Ep01 clip13b).
- A missing clip (Ep01 clip09, the war arrow) falls back to stills plus the `arrow` effect.

## Text and fonts

- The fonts in `v2/fonts/` are **variable fonts**: there is no `-Bold.ttf`. Set the weight with `font.set_variation_by_axes([...])`.
- Pillow needs RAQM for correct Devanagari conjuncts.

## Subtitles and chapters

- `plan.json`'s `voiceAt` is already absolute. Don't add `start` again (that bug put the title subtitle at 0:31).
- Chunk boundaries share a word, so clamp overlaps (`make_subs.py` does).

## Encoding and delivery

- The two-pass bitrate comes from the length: `kbps = 235*8192/seconds − 200`. An 8:12 episode gives 3.7 Mbps and 234 MB.
- The user's download limit is **250 MB per file**. Offer an external link; files attached in chat can't be downloaded.
- JPEG frames encode as `yuvj420p` (pc range). That is fine for YouTube; `encode.sh` tags bt709.

## Process

- The user prefers being shown the work: send contact sheets and frames, explain choices in plain words, give ratings honestly.
- Agree on the look first (2.5D painted, not photoreal) before generating assets. Ep01 lost two rounds on photoreal and local models.
- One prompt per generation in Flow. The user asked whether to paste all prompts at once; the answer is no.
