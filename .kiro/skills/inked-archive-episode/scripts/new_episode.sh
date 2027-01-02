#!/usr/bin/env bash
# Scaffold a new episode from the Ep01 v2 pipeline.
#   bash .kiro/skills/inked-archive-episode/scripts/new_episode.sh 02 lakshman-rekha
# Creates epNN-<slug>/ with the generic pipeline copied into epNN-<slug>/v2/ and empty episode-specific files.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"; cd "$ROOT"
NN="$1"; SLUG="$2"; EP="ep${NN}-${SLUG}"; V="$EP/v2"; T="ep01-chhaya-sita/v2"; SK=".kiro/skills/inked-archive-episode/scripts"
[ -e "$EP" ] && { echo "$EP already exists"; exit 1; }
mkdir -p "$V"/{audio/voice,voice_el,images/{flow,clean,clean2x,sprites,depth},clips,clips_proc,final/shorts,fonts}

# generic pipeline (same code for every episode)
cp "$T"/{render.py,upscale.py,build_sprites.py,prep_clips.py,make_subs.py,make_thumb.py,make_shorts.py,encode.sh,veo_wm_alpha.npy,wm_alpha.npy} "$V"/
cp "$T"/audio/synth.py "$V"/audio/
cp "$T"/fonts/* "$V"/fonts/
cp "$SK"/{flow_clean.py,depth.py,voice_prep.py,mix.py} "$V"/

# episode-specific files start empty: shot list keeps only the helpers, no scenes
python3 - "$T/shots.py" "$V/shots.py" <<'PY'
import sys
src = open(sys.argv[1], encoding="utf-8").read()
head = src[:src.index("SCENES = {")]
open(sys.argv[2], "w", encoding="utf-8").write(head.replace("Ep01 v2 shot list", "Episode shot list") +
    "SCENES = {\n    # \"scene_id\": {\"shots\": [dict(span=(0, 1), bg=\"bg_name\", cam=cam(1.0, 1.08), sprites=[...], fx=[...])], \"texts\": [...]},\n}\n\n"
    "CLIPS = {\n    # \"scene_id\": [(\"clipNN_name\", t0, t1, clip_in, speed)],   # seconds within the scene\n}\n")
PY
# music cues must be rewritten per episode: keep the instruments and moods, empty the CUES table
python3 - "$V/audio/synth.py" <<'PY'
import sys, re
p = sys.argv[1]; s = open(p, encoding="utf-8").read()
a = s.index("CUES = {"); b = s.index("\n}\n", a) + 3
s = s[:a] + 'CUES = {  # scene: (mood, beds, [(fraction of scene, effect)])  -- fill one line per scene id\n}\n' + s[b:]
s = s.replace("for Ep01", "for this episode")
open(p, "w", encoding="utf-8").write(s)
PY
echo "[]" > "$V/audio/voice/scenes.json"
cat > "$V/.gitignore" <<'G'
.frames/
.sh*/
chk_*
stills/
clips/
clips_proc/
images/flow/
images/clean/
images/clean2x/
images/sprites/
images/depth/
voice_el/*.mp3
voice_el/enh/
audio/*.wav
audio/*.m4a
final/*.mp4
final/*.zip
final/shorts/
G
echo "created $EP"
echo "next: write $EP/RESEARCH.md and $EP/SCRIPT.md, then $V/audio/voice/scenes.json (see the skill's references/research-and-script.md)"
