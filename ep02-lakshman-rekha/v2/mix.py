# Final audio: voice track (takes placed at plan.voiceAt + light room) over music and SFX with sidechain ducking, -14 LUFS.
#   python mix.py EPISODE_V2_DIR [OUT.m4a]
# Needs   EP/voice_el/plan.json, EP/voice_el/enh/*.wav, EP/audio/music.wav, EP/audio/sfx.wav (from audio/synth.py)
# Writes  EP/audio/voice_el.wav and EP/audio/final_mix_el.m4a (or OUT)
import os, sys, json, glob, re, subprocess
import numpy as np, soundfile as sf
from scipy.signal import oaconvolve, butter, sosfilt

def _repo_root(d):  # first parent folder that holds tools/ (works from the skill folder or an episode folder)
    while not os.path.isdir(os.path.join(d, "tools")): d = os.path.dirname(d)
    return d
ROOT = _repo_root(os.path.dirname(os.path.abspath(__file__)))
EP = os.path.abspath(sys.argv[1]); FF = os.path.join(ROOT, "tools/ffmpeg"); SR = 48000
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(EP, "audio/final_mix_el.m4a")
plan = json.load(open(os.path.join(EP, "voice_el/plan.json")))
enh = {re.sub(r"^\d+_", "", os.path.basename(f)[:-4]): f for f in glob.glob(os.path.join(EP, "voice_el/enh/*.wav"))}
total = plan[-1]["start"] + plan[-1]["dur"]
v = np.zeros(int(total * SR) + SR, np.float32)
for p in plan:
    x, sr = sf.read(enh[p["id"]], dtype="float32"); assert sr == SR
    i = int(p["voiceAt"] * SR); v[i:i + len(x)] += x[: len(v) - i]
# light room: 0.35 s decaying noise IR, low-passed, 9 % wet
rng = np.random.default_rng(3); t = np.arange(int(0.35 * SR)) / SR
ir = rng.standard_normal(len(t)).astype(np.float32) * np.exp(-t * 18); ir = sosfilt(butter(2, 5000, "lowpass", fs=SR, output="sos"), ir)
ir /= np.sqrt((ir ** 2).sum()); wet = oaconvolve(v, ir)[: len(v)]
v = 0.91 * v + 0.09 * wet
sf.write(os.path.join(EP, "audio/voice_el.wav"), np.stack([v, v], 1), SR, subtype="PCM_24")

fc = ("[1:a][2:a]amix=inputs=2:normalize=0,volume=0.9[bed];"
      "[0:a]asplit=2[vk][vm];"
      "[bed][vk]sidechaincompress=threshold=0.03:ratio=6:attack=25:release=450:makeup=1[duck];"
      "[vm][duck]amix=inputs=2:normalize=0:weights=1 1,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]")
subprocess.run([FF, "-y", "-loglevel", "error", "-i", os.path.join(EP, "audio/voice_el.wav"), "-i", os.path.join(EP, "audio/music.wav"),
                "-i", os.path.join(EP, "audio/sfx.wav"), "-filter_complex", fc, "-map", "[out]", "-t", f"{total:.2f}",
                "-c:a", "aac", "-b:a", "192k", OUT], check=True)
print("wrote", OUT, f"{total:.1f}s")
