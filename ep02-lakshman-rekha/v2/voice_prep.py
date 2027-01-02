# ElevenLabs takes -> cleaned WAVs, Whisper word timings, and the scene timing plan.
#   python voice_prep.py EPISODE_V2_DIR [--model medium]
# Reads   EP/voice_el/NN_<scene_id>.mp3  and  EP/audio/voice/scenes.json  ([{id, text, min}] in episode order)
# Writes  EP/voice_el/enh/NN_<id>.wav   48 kHz mono, silence trimmed, EQ + gentle compression
#         EP/voice_el/transcripts.json  {id: {text, words:[{w,s,e}], sim, dur}}   (sim < 0.6 = take probably incomplete)
#         EP/voice_el/plan.json         [{id, start, dur, audio, voiceAt}]  LEAD 0.45 s before, TAIL 0.9 s after each take
import os, sys, json, glob, re, subprocess, difflib
def _repo_root(d):  # first parent folder that holds tools/ (works from the skill folder or an episode folder)
    while not os.path.isdir(os.path.join(d, "tools")): d = os.path.dirname(d)
    return d
ROOT = _repo_root(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("HF_HOME", os.path.join(ROOT, "tools/hf")); os.environ.setdefault("HF_HUB_OFFLINE", "1")
import soundfile as sf, numpy as np
from scipy.signal import resample_poly

EP = os.path.abspath(sys.argv[1]); MODEL = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else "medium"
FF = os.path.join(ROOT, "tools/ffmpeg"); LEAD, TAIL = 0.45, 0.9
VE = os.path.join(EP, "voice_el"); ENH = os.path.join(VE, "enh"); os.makedirs(ENH, exist_ok=True)
scenes = json.load(open(os.path.join(EP, "audio/voice/scenes.json"), encoding="utf-8"))
takes = {re.sub(r"^\d+_", "", os.path.basename(f)[:-4]): f for f in glob.glob(os.path.join(VE, "*.mp3"))}
missing = [s["id"] for s in scenes if s["id"] not in takes]
if missing: sys.exit(f"missing takes: {missing}  (name files NN_<scene_id>.mp3)")

TRIM = "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.05"
CHAIN = ",".join([TRIM, "areverse", TRIM, "areverse", "highpass=f=70", "equalizer=f=250:t=q:w=1:g=-2",
                  "equalizer=f=3500:t=q:w=1.2:g=2", "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=150:makeup=2",
                  "alimiter=limit=0.97", "aresample=48000"])
for s in scenes:
    src = takes[s["id"]]; dst = os.path.join(ENH, os.path.basename(src)[:-4] + ".wav")
    if not os.path.exists(dst):
        subprocess.run([FF, "-y", "-loglevel", "error", "-i", src, "-af", CHAIN, "-ac", "1", "-c:a", "pcm_s16le", dst], check=True)

tp = os.path.join(VE, "transcripts.json"); tr = json.load(open(tp, encoding="utf-8")) if os.path.exists(tp) else {}
todo = [s for s in scenes if s["id"] not in tr]
if todo:
    from faster_whisper import WhisperModel
    m = WhisperModel(MODEL, device="cpu", compute_type="int8")
    norm = lambda t: re.sub(r"[^\u0900-\u097F]", "", t)
    for s in todo:
        f = os.path.join(ENH, os.path.basename(takes[s["id"]])[:-4] + ".wav")
        x, sr = sf.read(f, dtype="float32")   # faster_whisper fails on these MP3s, so feed decoded samples
        x16 = resample_poly(x, 1, 3).astype(np.float32)   # Whisper expects 16 kHz samples
        segs, _ = m.transcribe(x16, language="hi", word_timestamps=True, beam_size=5, vad_filter=False)
        words = [dict(w=w.word.strip(), s=round(w.start, 2), e=round(w.end, 2)) for sg in segs for w in sg.words]
        text = " ".join(w["w"] for w in words)
        sim = difflib.SequenceMatcher(None, norm(text), norm(s["text"]), autojunk=False).ratio()
        tr[s["id"]] = dict(text=text, words=words, sim=round(sim, 3), dur=len(x) / sr)
        print(f"{s['id']:<20} sim {sim:.2f}  {len(x) / sr:.1f}s" + ("   <-- check: take may be cut or wrong" if sim < 0.6 else ""), flush=True)
    json.dump(tr, open(tp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

plan, t = [], 0.0
for s in scenes:
    f = os.path.join(ENH, os.path.basename(takes[s["id"]])[:-4] + ".wav"); a = sf.info(f).duration
    dur = round(max(a + LEAD + TAIL, s.get("min") or 0), 2)
    plan.append(dict(id=s["id"], start=round(t, 2), dur=dur, audio=round(a, 3), voiceAt=round(t + LEAD, 2))); t += dur
json.dump(plan, open(os.path.join(VE, "plan.json"), "w"), indent=1)
print(f"plan: {len(plan)} scenes, total {t // 60:.0f}:{t % 60:04.1f}")
