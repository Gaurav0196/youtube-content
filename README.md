# The Inked Archive: YouTube content

Scripts, animation code and renders for **The Inked Archive**, a Hindi 2D/2.5D animated storytelling channel. Its main series is *मूल ग्रंथ क्या कहता है* ("what the original text actually says").

## Episodes

| Folder | Episode | Status |
|---|---|---|
| [`ep01-chhaya-sita/`](ep01-chhaya-sita/) | असली सीता या छाया सीता? (Valmiki vs Tulsidas) | Narrated (Hindi TTS) MP4 rendered, 9:12. 720p in the repo, 1080p in Releases. |

## Layout

```
setup.sh                      one-time install: edge-tts, ffmpeg, renderer, Hindi font, Rhubarb lip sync
ep01-chhaya-sita/
  SCRIPT.md                   Hindi narration, scene by scene, with fact-check table
  scenes.js                   the episode: narration, camera moves, art per scene
  engine/                     parallax renderer (engine.js, art.js, render.mjs, index.html)
  subtitles_hi.srt            Hindi captions
  chapters.txt                YouTube chapters
  thumbnail.png               base thumbnail
  small/                      720p preview video in 4 parts
```

The full-length videos (the 1080p master and the 720p single file) are bigger than GitHub's 100 MB file limit. They are attached to the repository's **Releases** instead.

## Rendering

```bash
bash setup.sh --extras
cd ep01-chhaya-sita/engine
node render.mjs info      # timings, subtitles, chapters
node render.mjs video ../video.webm 6
```

See [`ep01-chhaya-sita/README.md`](ep01-chhaya-sita/README.md) for details.
