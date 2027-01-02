# Research and script

## Topic

- Series promise: **मूल ग्रंथ क्या कहता है** ("what the original text actually says"). Pick a story almost every Hindi viewer "knows", where the oldest text says something different. Examples: Chhaya Sita, the Lakshman rekha, the squirrel's stripes, Shabari's tasted berries, Ahalya turned to stone, the Agni pariksha, Kumbhakarna's sleep.
- The previous episode's outro promises the next topic. Keep that promise.
- Confirm the topic with the user in one line if it wasn't promised or requested.

## Research standard

Write `epNN/RESEARCH.md` first. For each text: **edition, exact location (kanda, sarga or doha, verse), a link to a readable scan or page, the quote in the original script, and a plain translation.** Mark each claim:

- ✅ **checked in the primary text** this session (you read the verse yourself)
- 🟡 **secondary source only** or your own translation. The script must use hedged wording: "कहा जाता है" (it is said), "कुछ पाठों में" (in some versions), "कुछ विद्वान मानते हैं" (some scholars think), "लगभग … सदी" (about … century)
- ❌ **left out**, and why

Don't invent verse numbers. If numbering differs between editions, say "दोहा 35 के बाद" (after doha 35), or name the edition.

## Where to find texts (this worked in the sandbox)

The `remote_web_search` tool refuses religious topics. Fetch known sources directly with `web_fetch` or `curl` instead:

| Text | Source | How |
|---|---|---|
| Valmiki Ramayana (Sanskrit + English, word by word) | valmikiramayan.net | `https://www.valmikiramayan.net/utf8/<kanda>/sarga<N>/<kanda>_<N>_prose.htm` (English) and `…/<kanda>sans<N>.htm` (Sanskrit). kanda = bala, ayodhya, aranya, kishkindha, sundara, yuddha. Strip the HTML and grep. |
| Ramcharitmanas (Gita Press मूल) | archive.org `shri-ramcharitmanas-mool` | Download the `_djvu.txt` OCR and grep for a few words of the chaupai. The OCR has small errors (न/ज); quote from your memory of the standard text only if it matches. |
| Gita Press translations (Adhyatma Ramayan, Puranas, Kalyan) | archive.org search API | `https://archive.org/advancedsearch.php?q=QUERY&fl[]=identifier&fl[]=title&rows=20&output=json`, then `https://archive.org/metadata/ID/files` to find `*_djvu.txt`, then download with the URL-quoted file name |
| Regional Ramayanas in Hindi translation (Kamba Ramayana, Bihar Rashtrabhasha Parishad 1963) | archive.org | same as above; grep Hindi keywords |
| Telugu texts (Ranganatha, Molla, Bhaskara) | andhrabharati.com | `itihAsamulu/<Work>/<Work>_<Kanda>_NNN.html`; note `[A]`/`[B]` appendix blocks, which are variant readings |
| Hindi folk/popular Ramayans (Radheshyam) | archive.org | OCR varies; check the line on the page scan |
| Overviews and leads | en/hi Wikipedia via the API | `https://en.wikipedia.org/w/api.php?action=parse&page=TITLE&prop=wikitext&format=json&redirects=1`; use the article's citations as leads, never as the final source |
| Newspaper and opinion pieces | direct URL from Wikipedia's externallinks | count as 🟡 only |

Not reachable from the sandbox: IITK heritage API (needs a key); hi/sa Wikisource (only partial texts); Project Madurai (compressed pages); Bengali OCR on archive.org (unusable).

Keep downloads in `/projects/sandbox/.research/`, outside the repo. Reading `/tmp` is denied.

## Copyright

Quote scripture freely: it is public domain, and a short verse on screen is the show's signature. For modern authors (translators, articles, 20th-century poets), paraphrase and keep any quote short. Credit sources in the description.

## SCRIPT.md format (parsed by `script_to_scenes.py`)

```markdown
# The Inked Archive · File NN
# <Hindi title>

## Packaging            (title options, thumbnail idea, pinned comment)
## Fact-check before recording   (table: claim | source | ✅/🟡)
## Recording            (notes)

## Scenes

### 1. cold_open
**Chapter:** क्या … ?                 (optional; becomes a YouTube chapter at this scene)
**Visual:** what is on screen (reused assets, new images, Veo clips)
**Narration:**
> Hindi narration. Digits are allowed here (subtitles show them as written).

### 2. title  (min 6.5)           (optional minimum scene length in seconds)
...
## Shorts plan           (table: short | scenes | hook title | tag)
```

- Scene ids are lowercase snake_case and unique. They become file names (`NN_<id>.mp3`), shot keys and music-cue keys.
- `scenes.json` must be regenerated every time the script changes.

## Structure that works (Ep01, Ep02)

1. **cold_open (10–20 s):** the familiar version in 2 sentences, then the twist: "पर सबसे प्राचीन रामायण में…" (but in the oldest Ramayana…).
2. **title (about 7 s):** two questions.
3. **archive (about 25 s):** "The Inked Archive में आपका स्वागत है", a one-line link to the last episode, and today's promise.
4. **Original text, scene by scene (about 40 %):** tell Valmiki's version with 1–2 verses on screen.
5. **The journey (about 35 %):** each later text in date order. One vivid detail per text. Say the date hedged.
6. **Why (about 10 %):** the devotional or cultural reason the story changed. Say it with sympathy.
7. **Meaning today, and the emotional peak (about 5 %).**
8. **outro (about 20 s):** a comment question with 2–3 choices, the next-episode teaser, "The Inked Archive को सब्सक्राइब करें। जय सिया राम।"

## Pacing

- About 138 words per minute gives 1,150–1,250 words for 8.5–9 min. 23–24 scenes of 10–35 s each.
- Short sentences, one idea each. Numbers in the script as digits; the ElevenLabs version spells them out in words ("बारह सौ बीस").
- Each scene has something that can be *shown*: an action, an object or a place. Avoid abstract stretches longer than about 30 s without a new visual.

## ElevenLabs version

Write `v2/ELEVENLABS_SCRIPT.md` (template: `ep02-lakshman-rekha/v2/ELEVENLABS_SCRIPT.md`):
- Same voice and settings every episode (v3, Natural, speed 0.95).
- Emotion tags per sentence, and `...` for pauses.
- Numbers spelled out in words.
- "The Inked Archive" written in English.
- A pronunciation watch-list of hard words with sound-spellings.
