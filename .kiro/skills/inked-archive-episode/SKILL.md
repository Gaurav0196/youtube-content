---
name: inked-archive-episode
description: End-to-end production of a Hindi 2.5D animated episode for The Inked Archive YouTube channel ("मूल ग्रंथ क्या कहता है" series). Covers source research with citations, the Hindi script, ElevenLabs voice, Google Flow image and Gemini Veo video prompts, watermark removal, upscaling, sprite cut-outs, depth parallax rendering, copyright-free music and SFX, subtitles, chapters, thumbnail, 3–4 vertical Shorts, the YouTube upload kit, zips under 250 MB, Gofile links and a rating out of 10. Use when starting a new episode, moving to the next episode, researching or scripting an episode, writing Flow/Veo/ElevenLabs prompts, processing uploaded images, voice takes or clips, rendering, making Shorts or building an upload kit.
metadata:
  author: The Inked Archive
  version: "1.0"
  reference_episode: ep01-chhaya-sita
---

# The Inked Archive: episode workflow

One episode = one question about a Ramayana (or other epic) story, answered from the original texts, told in calm, respectful Hindi over 2.5D painted animation, about 8–9 minutes long, plus 3–4 Shorts.

The pipeline was built and proven on **Ep01 (`ep01-chhaya-sita/v2/`)**. That folder is the template: `scripts/new_episode.sh` copies its generic code into a new episode.

## Non-negotiables

- **Sources first.** Every factual claim is checked in a primary text (edition + location + link), or marked 🟡 and worded with a hedge. Never invent verse numbers. See `references/research-and-script.md`.
- **Respectful tone.** Never say a tradition is "fake". Each version is sincere devotion.
- **Style:** 2.5D hand-painted animated film look, Indian-miniature colours. **Never photoreal.** Characters stay consistent by reusing approved Flow images as Ingredients.
- **Audio must be copyright-free:** the user's ElevenLabs voice plus code-generated music and SFX (`audio/synth.py`). No third-party tracks unless the user supplies royalty-free files.
- **Delivery:** every file the user downloads is **under 250 MB** and shared as an external link (Gofile). Verify the md5.
- **The user is in Kiro Web.** They can't see the terminal, so show images, links and file contents in chat.
- **Git:** code and text go to the episode branch and PR. Large media never goes into git. Follow the repo's branch policy from the system prompt.

## Stages (the user does the ✋ steps; everything else is yours)

| # | Stage | Output | Details |
|---|---|---|---|
| 0 | Check tools (fresh sandbox: reinstall) | `tools/` | `references/pipeline.md` §0 |
| 1 | Scaffold | `epNN-slug/` | `bash .kiro/skills/inked-archive-episode/scripts/new_episode.sh NN slug` |
| 2 | Research | `RESEARCH.md` | `references/research-and-script.md` |
| 3 | Script | `SCRIPT.md` → `v2/audio/voice/scenes.json` | `scripts/script_to_scenes.py` |
| 4 | Prompts | `ELEVENLABS_SCRIPT.md`, `ASSET_PROMPTS.md`, `VIDEO_PROMPTS.md` | `references/assets-and-prompts.md` |
| 5 ✋ | User makes Flow images and ElevenLabs takes, then shares a Drive link | — | — |
| 6 | Images: match, remove watermark, upscale 2x, cut sprites, depth | `images/clean2x`, `sprites`, `depth` | `references/pipeline.md` §2 |
| 7 | Voice: clean, transcribe, time plan | `voice_el/plan.json` | `scripts/voice_prep.py` |
| 8 | Shot list + start frames for Veo, sent as a zip link | `shots.py`, `video_start/*.png` | `references/pipeline.md` §4 |
| 9 ✋ | User makes Veo clips, then shares a Drive link | — | — |
| 10 | Clips: match, remove watermark, 1080p | `clips_proc/` | `prep_clips.py` |
| 11 | Music + SFX cues, mix at −14 LUFS | `audio/final_mix_el.m4a` | `audio/synth.py`, `scripts/mix.py` |
| 12 | Render 24 fps frames, QA, encode | `final/epNN_slug_1080p.mp4` | `render.py`, `encode.sh` |
| 13 | Subtitles, chapters, thumbnail | `final/` | `make_subs.py`, `make_thumb.py` |
| 14 | 3–4 Shorts | `final/shorts/shortN.mp4` | `references/shorts-upload-delivery.md` |
| 15 | Upload kit, zips, Gofile links, commit + push | links | `references/shorts-upload-delivery.md` |
| 16 | Honest rating out of 10 with the limits named | — | `references/shorts-upload-delivery.md` §6 |

Steps 2–4 can be delivered together in one turn. After that, wait for the user's uploads (steps 5 and 9) before processing.

## Before you start

1. Read `references/lessons-learned.md`. It lists the sandbox traps (read-only `/tmp`, background jobs killed, GraphQL `gh` failing, 48 kHz vs 16 kHz Whisper, variable fonts, black halos on glow sprites…). Each one cost real time on Ep01.
2. Look at the previous episode's `SCRIPT.md` outro: it promises the next topic, and the new episode should deliver it.
3. Reuse: the characters, backgrounds and Veo clips of earlier episodes are listed in each `ASSET_PROMPTS.md`. Copy the reused *clean* images straight into the new `images/clean/`, and reused clips into `clips_proc/`.

## References

- `references/pipeline.md`: every command, in order, with paths, timings and checks
- `references/research-and-script.md`: research standard, source hunting, confidence marks, script format, tone, pacing
- `references/assets-and-prompts.md`: Flow, Veo and ElevenLabs rules and prompt templates
- `references/shorts-upload-delivery.md`: Shorts, thumbnail, upload kit template, zips, Gofile, commit, rating rubric
- `references/lessons-learned.md`: traps and fixes

## Scripts (generic; `new_episode.sh` copies them into `epNN/v2/`)

- `new_episode.sh`: scaffold a new episode from Ep01's pipeline
- `script_to_scenes.py`: SCRIPT.md → `scenes.json`
- `flow_clean.py`: remove the Gemini/Flow ✦ watermark from stills
- `depth.py`: Depth-Anything depth maps for backgrounds
- `voice_prep.py`: clean ElevenLabs takes, run Whisper word timings, build the scene plan
- `mix.py`: voice + music + SFX with ducking, loudness at −14 LUFS

The renderer and the other generic tools live in the episode folder (copied from Ep01): `render.py`, `upscale.py`, `build_sprites.py`, `prep_clips.py`, `make_subs.py`, `make_thumb.py`, `make_shorts.py`, `encode.sh`, `audio/synth.py`.
