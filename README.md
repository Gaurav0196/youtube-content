# The Inked Archive: YouTube content

Scripts, animation code and renders for **The Inked Archive**, a Hindi 2D/2.5D animated storytelling channel. Its main series is *मूल ग्रंथ क्या कहता है* ("what the original text actually says").

## Episodes

| Folder | Episode | Status |
|---|---|---|
| [`ep01-chhaya-sita/`](ep01-chhaya-sita/) | असली सीता या छाया सीता? (Valmiki vs Tulsidas) | Final: ElevenLabs voice, Veo clips, 8:12 at 1080p, 4 Shorts, upload kit (`v2/final/`) |
| [`ep02-lakshman-rekha/`](ep02-lakshman-rekha/) | लक्ष्मण रेखा: रामायण में है ही नहीं? | Researched and scripted; waiting for Flow images and ElevenLabs takes |

## Production workflow

The full workflow (research, script, prompts, processing, rendering, Shorts, upload kit, delivery) is a Kiro skill: [`.kiro/skills/inked-archive-episode/SKILL.md`](.kiro/skills/inked-archive-episode/SKILL.md). Start a new episode with:

```bash
bash .kiro/skills/inked-archive-episode/scripts/new_episode.sh 03 squirrel-setu
```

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
  small/                      720p preview video in 4 parts (about 2 minutes each)
  full-video/                 full-length 720p and 1080p videos, split into 90 MB pieces
```

GitHub rejects files over 100 MB, so the full-length videos are split into pieces. [`ep01-chhaya-sita/full-video/README.md`](ep01-chhaya-sita/full-video/README.md) shows how to join them on Windows, Mac or Linux.

## Rendering

```bash
bash setup.sh --extras
cd ep01-chhaya-sita/engine
node render.mjs info      # timings, subtitles, chapters
node render.mjs video ../video.webm 6
```

See [`ep01-chhaya-sita/README.md`](ep01-chhaya-sita/README.md) for details.
