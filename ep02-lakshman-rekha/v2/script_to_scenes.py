# SCRIPT.md -> v2/audio/voice/scenes.json  (the machine-readable script every other step reads)
#   python script_to_scenes.py EPISODE_DIR
# Each scene in SCRIPT.md must look like:
#   ### 3. archive  (min 6.5)            <- number, scene id, optional minimum seconds
#   **Chapter:** एक रेखा, कई भाषाएँ       <- optional; becomes a YouTube chapter at this scene
#   **Visual:** ...
#   **Narration:**
#   > narration text (one or more '>' lines)
import sys, os, re, json
ep = os.path.abspath(sys.argv[1]); md = open(os.path.join(ep, "SCRIPT.md"), encoding="utf-8").read()
blocks = re.split(r"^### \d+\.\s+", md, flags=re.M)[1:]
out, seen = [], set()
for b in blocks:
    head = b.split("\n", 1)[0]
    m = re.match(r"([a-z0-9_]+)\s*(?:\(min ([\d.]+)\))?", head.strip())
    if not m: sys.exit(f"bad scene header: {head!r}")
    sid = m.group(1)
    if sid in seen: sys.exit(f"duplicate scene id {sid}")
    seen.add(sid)
    narr = re.search(r"\*\*Narration:\*\*\s*\n((?:>.*\n?)+)", b)
    if not narr: sys.exit(f"{sid}: no **Narration:** block")
    text = " ".join(l[1:].strip() for l in narr.group(1).splitlines() if l.startswith(">")).strip()
    ch = re.search(r"\*\*Chapter:\*\*\s*(.+)", b)
    out.append(dict(id=sid, text=text, min=float(m.group(2)) if m.group(2) else None, chapter=ch.group(1).strip() if ch else None))
dst = os.path.join(ep, "v2/audio/voice/scenes.json"); os.makedirs(os.path.dirname(dst), exist_ok=True)
json.dump(out, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
words = sum(len(s["text"].split()) for s in out)
print(f"{len(out)} scenes, {words} words, about {words / 138:.1f} min at 138 wpm -> {dst}")
