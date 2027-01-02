# Shorts, upload kit, delivery, rating

## 1. Shorts (3–4 per episode, 1080×1920, 35–58 s)

**Pick** the 3–4 moments with the strongest "wait, what?": the twist itself, a vivid image (fire, the earth lifted), a myth-buster, or a cross-culture surprise. Each Short is 1–2 consecutive scenes, or two scenes joined (a hook scene plus the payoff scene). The tag and hook text must make sense with no context.

**Render text-free frames** for the ranges, in main-video seconds (from `voice_el/plan.json`). `SHORT_SCENES` lists the scenes inside the Short: ink transitions stay between those scenes, there is a hard cut where the Short starts, and the global fade is off.

```bash
cd $V && export NO_TEXT=1
SHORT_SCENES=cold_open,into_fire,shadow_taken $P render.py range .sh1 0:15.3,296.9:334.07
SHORT_SCENES=chase,lakshman_leaves          $P render.py range .sh2 82.62:119.76
```

**Compose** with `make_shorts.py`. Edit its `SHORTS` dict:
- `ranges`: the same ranges as the render
- `hook`: two lines, white then yellow, e.g. ("रावण ले गया", "नकली सीता?!")
- `tag`: a red badge for the first 4 s
- `pan`: keyframes `(t, source_x_centre)` of the 1215 px-wide crop window

Set the pan so faces stay inside the crop. Check it with a sheet: for each Short, draw the crop rectangle on source frames every 1.5 s (`$P make_shorts.py pansheet N` -> chk_panN.jpg), read the sheet and fix the keyframes.

```bash
$P make_shorts.py still 1 2.0        # one composed frame -> chk_short1.jpg
for n in 1 2 3 4; do $P make_shorts.py $n & done; wait     # -> final/shorts/shortN.mp4 (about 1 min each, 40–60 MB)
```

The layout:
- the hook on top with a pop-in
- the picture window at y 400–1360 over a blurred fill
- word-by-word captions with the current word highlighted (timed from Whisper)
- a progress bar
- a 2.2 s end card ("पूरी कहानी चैनल पर देखें" + SUBSCRIBE)
- audio cut from the final mix with 60–80 ms fades at the joins

Verify: extract 8 frames across the 4 Shorts (including one end card) and read the sheet. Loudness should come out at −14 ±1 LUFS.

## 1b. Sharp Shorts (satire / mockumentary)

Besides the 3–4 story Shorts, each episode should produce 1–2 Shorts in the formats in [`shorts-comedy/COMEDY_REELS.md`](../../../../shorts-comedy/COMEDY_REELS.md):
- A **real verse dropped word for word into a modern adult format**: exit interview, cyber advisory, festival panel, noir case, courtroom.
- Deadpan timing, and a last beat that turns from the laugh to something true.
- Never make the joke at the expense of Ram, Sita, Lakshman or Hanuman. Every line is ✅ checked, and each Short ends on a source card.

**No puns, emoji rain or boing SFX.** The user rejected that style as a kids' joke. Add the new episode's material to the recurring series: Exit Interviews, Director's Cut, Case Files.

## 2. Upload kit (`final/UPLOAD_KIT.md`)

Copy `ep01-chhaya-sita/v2/final/UPLOAD_KIT.md` and replace the contents. Sections:
1. A file table.
2. **5 title options**, under 100 characters, with the hook in the first 45–50 characters. Mix pure Hindi, a number or emoji, and a Hinglish/English one.
3. **The description**, ready to paste:
   - a 2-line hook
   - a 3–4 sentence summary
   - chapters (paste `chapters.txt`)
   - the comment question
   - the next-episode promise
   - **sources** (edition + location)
   - a disclaimer (educational comparison, no offence intended)
   - an AI-visuals and original-music note
   - 5 hashtags
4. Tags (under 500 characters, Hindi + English + Hinglish spellings).
5. 3 title hashtags.
6. A settings table:
   - Category: Education; language: Hindi; captions: upload the SRT as Hindi
   - Not made for kids
   - The **altered or synthetic content** answer. YouTube requires it only for realistic content; painted animation is exempt, but "Yes" is the safer choice for a religious topic with an AI voice. Give the same answer on all uploads.
   - End screen, cards, playlist
7. A pinned comment.
8. **Per Short:** title, alt title, description with `#shorts`, pinned comment, and "related video" = the main episode.
9. A posting schedule (main video at 7 PM IST, Short 1 at +30 min, the rest on days 1/3/5, a community poll on day 2) plus Instagram/Facebook reuse notes.
10. A pre-publish checklist, with the CTR rule: after 48 h, below 4 % means switching the title, above 8 % means keeping it.

## 3. Zips and links

MP4s don't compress, so store them uncompressed. Split the files so each zip is under 250 MB:
- **Zip A:** main video + thumbnail + SRT + chapters + kit
- **Zip B:** Shorts + thumbnail + kit

```python
import zipfile
with zipfile.ZipFile("TheInkedArchive_EpNN_FullVideo_Kit.zip", "w") as z:
    for f in files: z.write(f, "EpNN/" + f, compress_type=zipfile.ZIP_STORED if f.endswith((".mp4", ".jpg")) else zipfile.ZIP_DEFLATED)
```

Upload with `curl -sS -F "file=@X.zip" https://upload.gofile.io/uploadfile`. The JSON gives `data.downloadPage` and `data.md5`; **compare that md5 with the local `md5sum`.** Gofile's free tier deletes files that go unused for a while, so tell the user to download soon.

- **Didn't work:** Litterbox ("Invalid uploader"), GitHub files over 100 MB, and GitHub release uploads (401).
- Also share smaller things the same way (the start-frame zip, audio previews).

## 4. Commit

- Commit code and text only. Before pushing, check that the episode `.gitignore` covers the media.
- Commit with the last author's identity: `git -c user.name="$(git log -1 --format=%an)" -c user.email="$(git log -1 --format=%ae)" commit -m "..."`, then `git push`.
- Check the PR state with `gh api repos/OWNER/REPO/pulls/N --jq .state`. Use only REST `gh api`; `gh pr` fails.

## 5. What to report to the user

- The links (with sizes)
- What is in each zip
- The Shorts table (length, hook, content)
- Anything you fixed during QA
- What still needs their action
- The rating

## 6. Rating rubric (be honest; name the limits)

| Score | Meaning |
|---|---|
| 4 | Silhouettes with TTS (Ep01 v1) |
| 6.5 | Painted stills with sprites, generated music, TTS-like voice (Ep01 v2) |
| 7.5 | Real voice, about half the scenes on Veo clips, sharp images, smooth sprites (Ep01 final) |
| 8.5+ | Veo for nearly every scene, a real royalty-free score, no sprite-only scenes, tight pacing |

Always list what holds the score back, for example:
- synthetic music
- scenes that are sprite-only
- a missing clip
- text too small on phones
- 🟡 facts still unverified
