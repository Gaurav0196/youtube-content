# Assets and prompts (Google Flow images, Gemini Veo clips, ElevenLabs)

The user generates the assets; you write the prompts and process the results. Templates: `ep01-chhaya-sita/v2/{CHARACTER,POSE,BACKGROUND,VIDEO}_PROMPTS.md` and `ep02-lakshman-rekha/v2/{ASSET,VIDEO}_PROMPTS.md`.

## Why this hybrid

- **Rejected:** photoreal (faces drift between shots). Local SDXL/DreamShaper characters (inconsistent faces, duplicate Sita, horned Ram, the deer turning into a bull). A Gemini API key route (the user found it too slow).
- **Works:** the user makes each character once in Flow, and reuses it as an **Ingredient** for every pose. You cut the poses out and layer them over painted backgrounds with depth parallax. Veo animates the key moments from start frames you compose.

## Image rules (put them at the top of every prompt file)

1. Flow at 16:9, 2–4 variants, keep the best, name it with the code.
2. **Characters first:** an A portrait (locks the face) and a B full body (locks the costume). Make dependents after their base (Sita, then Shadow Sita).
3. **Poses:** one person, head to feet visible, **plain flat light-grey background**. **Glowing or translucent figures on pure black.** Direction doesn't matter, since sprites can be flipped.
4. **Backgrounds:** no people (unless the prompt says so), open ground in the lower third, eye-level camera. Recurring places (the hut) use the first approved image as an Ingredient.
5. **No text, letters or numbers in any image.** All text is added in the render.
6. Upload all files to one Drive folder. You match names yourself.

Style text for characters and poses:
> stylized epic mythological animated film style, Indian miniature-inspired colors, painterly textures, glowing rim light, no text, no watermark

Style text for backgrounds:
> 2.5D hand-painted animated film background, painterly matte painting, soft clean shapes, Indian miniature-inspired color palette, atmospheric depth with clearly separated foreground, midground and background, cinematic lighting, no people, no text, no watermark

Character bible (paste the description in full; don't just write the name): see `ep01-chhaya-sita/v2/CHARACTER_PROMPTS.md`:
- Sita: saffron-yellow sari with a red border, single braid
- Ram: soft blue skin, ochre bark cloth, longbow
- Lakshman: golden-brown skin, thin moustache
- Ravana: gold crown, shadow heads
- the sadhu: grey beard, saffron hood
- Agni, Draupadi, Helen, Tulsidas

Ep02 adds Mandodari, Kamban, the Telugu poet, Krittivas, a 1920s kathavachak, Jatayu, forest devatas and the squirrel.

## Reviewing the user's images

Check each one and say plainly which codes to redo and why:
- one character only
- correct hands and fingers
- whole body visible
- same face as the reference
- no text or watermark other than the ✦
- background flat enough to cut out (grey or black)

## Veo (Gemini video) clips

- About 10–15 new clips per episode. Spend them on motion that sprites can't fake: walking, running, fire, transformations, interactions.
- **Start frames are composed by you** at 1920×1080 with no text (render.py `NO_TEXT=1` stills, or Flow full-scene images). Send them as a zip link.
- Prompt pattern: "Animate this image. <one continuous action with 2–3 beats>. <ambient motion: wind, embers, fireflies, water>. <camera: static, slow push-in, follow>. Keep <names>' exact faces, costumes and the 2.5D hand-painted art style of the image. Smooth, natural motion. No text, no subtitles, no new characters, no cuts."
- Clips are 8 s at 24 fps. Veo adds its own sound, which gets muted. It adds a ✦ watermark, which `prep_clips.py` removes.
- Reuse clips from older episodes when the story repeats (Ep02 reuses 5 of Ep01's).

## ElevenLabs

- Eleven v3, the same Hindi narrator voice every episode, Natural stability, speed 0.95, MP3 44.1 kHz at 128 kbps or higher.
- One take per scene, with file names `NN_<scene_id>.mp3`. 2–3 versions of the emotional scenes.
- The tags that worked: `[mysterious] [curious] [warm] [calm] [serious] [tense] [sad] [dramatic] [whispers] [reverent] [softly] [excited] [pause]`, with `...` for short pauses.
- "The Inked Archive" in English letters. Edge TTS said "इनक्ड" wrong, and Devanagari spelling made it worse.
- Don't let the user add music in ElevenLabs.

## What the user delivers, and in what order

1. Flow images (all of `ASSET_PROMPTS.md`) and the ElevenLabs takes, in one Drive folder.
2. You process them, build the shots and send the start-frame zip with `VIDEO_PROMPTS.md`.
3. The Veo clips, in a Drive folder.

If the user sends everything at once (the Ep01 final round), process it in the order: images, voice, clips.
