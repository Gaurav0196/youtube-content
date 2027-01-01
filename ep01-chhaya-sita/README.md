# File 02: असली सीता या छाया सीता?

## What's here

| File | What it is |
|---|---|
| `video_silent.webm` | The finished animation: 8:32, 1920×1080, 30 fps, **no audio** |
| `SCRIPT.md` | The full Hindi narration script, scene by scene, with visual notes, title options and a fact-check table |
| `subtitles_hi.srt` | Hindi subtitles timed to the current video. Upload them to YouTube as captions. |
| `chapters.txt` | YouTube chapters to paste into the description |
| `thumbnail.png` | Base thumbnail (1280×720). Add Hindi text in Canva. |
| `contact_sheet.jpg` | One frame from each scene |
| `scenes.js` | The episode itself: narration, camera moves and art for every scene |
| `engine/` | The renderer (parallax camera, ink transitions, silhouette art library) |

## Finishing the video (simple route)

1. Record the narration from `SCRIPT.md`. Each scene's timing is listed next to it.
2. In CapCut or DaVinci Resolve (both free), put `video_silent.webm` on the timeline and your narration under it. Add soft music, such as a tanpura drone or flute, at a low volume.
3. If a scene runs longer or shorter than your voice, speed it up or slow it down slightly in the editor.
4. Export as MP4 and upload it. Add `subtitles_hi.srt` under Subtitles and paste in `chapters.txt`.

## Exact re-timing (better route, on your PC)

The renderer can rebuild the video so that every scene matches your recording exactly.

1. Install Node.js and ffmpeg, then run `npm i playwright-core && npx playwright install chromium` inside `engine/`.
2. In `scenes.js`, add `dur: <seconds>` to each scene using the length of your recorded take, for example `{ id: 'cold_open', dur: 17.4, ... }`.
3. Run `CHROME= FFMPEG=ffmpeg node render.mjs video ../video.webm 6` in `engine/`, then `node render.mjs info` to refresh the subtitles and chapters.
4. To check a scene quickly, open `engine/index.html?t=120` in Chrome. It plays the video live starting at 120 seconds.

Your PC has Devanagari fonts, so you can also switch the on-screen English labels in `scenes.js` to Hindi. The sandbox I rendered in had no Hindi font, which is the only reason they are in English.

## Known limits

- The characters are flat ink silhouettes in a shadow-puppet style. They walk, run, sit and gesture, but they have no faces or lip sync.
- For a richer look, you can replace any backdrop with your own illustration layers. Draw an image in a layer with `c.drawImage(img, x, y)` inside a `L(z, ...)` function.
