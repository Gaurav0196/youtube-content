# Original, code-generated score and sound effects for Ep01 (no samples, no third-party audio).
# Writes music.wav and sfx.wav (48 kHz stereo) timed to ../../narration/plan.json.
import json, os
import numpy as np
from scipy.signal import butter, sosfilt, oaconvolve
import soundfile as sf

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = json.load(open(os.path.join(HERE, "../../narration/plan.json")))
TOTAL = PLAN[-1]["start"] + PLAN[-1]["dur"]
N = int(TOTAL * SR) + SR
rng = np.random.default_rng(1)
SA = 146.83  # tonic D3

RATIO = dict(S=1, r=16/15, R=9/8, g=6/5, G=5/4, m=4/3, M=45/32, P=3/2, d=8/5, D=5/3, n=9/5, N=15/8)

def T(sec): return np.arange(int(sec * SR)) / SR
def bp(x, lo, hi, order=2): return sosfilt(butter(order, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def lp(x, f, order=2): return sosfilt(butter(order, f, "lowpass", fs=SR, output="sos"), x)
def hp(x, f, order=2): return sosfilt(butter(order, f, "highpass", fs=SR, output="sos"), x)
def add(buf, x, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR)
    if i >= len(buf) or i + len(x) <= 0: return
    x = x[: len(buf) - i] * gain
    buf[i:i + len(x), 0] += x * np.sqrt((1 - pan) / 2)
    buf[i:i + len(x), 1] += x * np.sqrt((1 + pan) / 2)
def reverb(x, sec=2.8, wet=0.35):
    t = T(sec); ir = rng.standard_normal((len(t), 2)) * np.exp(-t * 6.9 / sec)[:, None]
    ir = lp(ir.T, 6000).T; ir /= np.sqrt((ir ** 2).sum(0))
    w = np.stack([oaconvolve(x[:, c], ir[:, c])[: len(x)] for c in range(2)], 1)
    return x * (1 - wet) + w * wet

# ---------------------------------------------------------------- instruments
def tanpura_pluck(f, dur=5.5):
    t = T(dur); out = np.zeros_like(t)
    centre = 3 + 14 * t / (t + 1.8)  # jawari: the bright formant drifts up the harmonics as the note rings
    for n in range(1, 36):
        if n * f > 9000: break
        amp = n ** -0.9 * (1 + 0.9 * np.exp(-((n - centre) / 3.5) ** 2))
        out += amp * np.exp(-t / (3.2 / (1 + 0.04 * n))) * np.sin(2 * np.pi * n * f * (1 + 0.0004 * rng.standard_normal()) * t + rng.uniform(0, 6.3))
    return out * np.minimum(1, t / 0.01) / 6

PLUCKS = [tanpura_pluck(SA * 3 / 4), tanpura_pluck(SA), tanpura_pluck(SA), tanpura_pluck(SA / 2)]

def pad(dur, third, bright):
    t = T(dur); out = np.zeros_like(t)
    for f, a in [(SA / 2, 1), (SA, 0.7), (SA * 3 / 2, 0.5), (SA * RATIO[third] * 2, 0.35), (SA * 2, 0.3)]:
        for d in (-0.15, 0.15):  # two slightly detuned voices per note
            ph = 2 * np.pi * (f + d) * t
            out += a * (np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.1 * np.sin(3 * ph))
    out = lp(out, 400 + 1600 * bright)
    return out * (0.8 + 0.2 * np.sin(2 * np.pi * 0.07 * t)) / 8

def flute(notes, base=SA * 4):
    """notes: list of (swara, beats); '.' is a rest. Sa of the flute is two octaves above the drone."""
    beat = 0.55; segs = []
    for sw, b in notes:
        d = b * beat
        up = sw.endswith("'"); sw = sw.rstrip("'")
        segs.append((None if sw == "." else base * RATIO[sw] * (2 if up else 1), d))
    total = sum(d for _, d in segs) + 1.0
    t = T(total); f = np.zeros_like(t); env = np.zeros_like(t); i = 0; last = segs[0][0] or base
    for fr, d in segs:
        n = int(d * SR)
        if fr: f[i:i + n] = fr; env[i:i + n] = 1; last = fr
        else: f[i:i + n] = last
        i += n
    f[i:] = last
    k = int(0.06 * SR); f = np.convolve(f, np.ones(k) / k, "same")  # meend: glide between notes
    k = int(0.09 * SR); env = np.convolve(env, np.ones(k) / k, "same")
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.clip(env * 1.2 - 0.2, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    tone = np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)
    breath = bp(rng.standard_normal(len(t)), 900, 5000) * 0.18
    return (tone + breath) * env * 0.5

PHRASES = {
    "calm":   [("G", 2), ("R", 1), ("S", 2), (".", 1), ("R", 1), ("G", 1), ("P", 3), ("G", 1), ("R", 2), ("S", 3)],
    "sad":    [("S", 2), ("r", 1), ("g", 2), (".", 1), ("m", 1), ("g", 1), ("r", 2), ("S", 2), ("n", 1), ("S", 4)],
    "wonder": [("P", 1), ("D", 1), ("N", 2), ("S'", 3), (".", 1), ("N", 1), ("D", 1), ("P", 2), ("G", 1), ("P", 4)],
    "devot":  [("S", 1), ("R", 1), ("G", 2), ("P", 2), ("D", 1), ("P", 2), (".", 1), ("G", 1), ("R", 1), ("G", 1), ("R", 1), ("S", 4)],
    "mystic": [("S", 2), ("r", 2), (".", 1), ("M", 2), ("P", 3), (".", 1), ("d", 1), ("P", 2), ("M", 1), ("g", 1), ("r", 4)],
}

def drum(pitch=70, dec=0.45, click=0.3):
    t = T(dec * 2.5)
    f = pitch * (1 + 0.8 * np.exp(-t / 0.03))
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / dec)
    c = hp(rng.standard_normal(len(t)), 1500) * np.exp(-t / 0.012) * click
    return body + c

def bell(f=520, dec=4.5):
    t = T(dec * 1.6); out = np.zeros_like(t)
    for p, a in [(1, 1), (2.32, 0.6), (4.25, 0.4), (6.63, 0.25), (9.38, 0.15)]:
        out += a * np.sin(2 * np.pi * f * p * t) * np.exp(-t * p ** 0.5 / dec)
    return out * np.minimum(1, t / 0.002) / 2.5

# ---------------------------------------------------------------- sound effects
def noise(sec): return rng.standard_normal(int(sec * SR))
def crickets(sec):
    out = lp(noise(sec), 300) * 0.02
    for _ in range(int(sec * 1.5)):
        f = rng.uniform(4000, 5200); t0 = rng.uniform(0, sec - 0.4); ch = np.zeros(int(0.3 * SR))
        for k in range(3):
            tt = T(0.018); seg = np.sin(2 * np.pi * f * tt) * np.hanning(len(tt))
            s = int(k * 0.055 * SR); ch[s:s + len(seg)] += seg
        i = int(t0 * SR); out[i:i + len(ch)] += ch * rng.uniform(0.05, 0.15)
    return out
def birds(sec):
    out = np.zeros(int(sec * SR))
    for _ in range(int(sec * 0.5)):
        t0 = rng.uniform(0, sec - 1); n = rng.integers(2, 6); f0 = rng.uniform(2500, 4200)
        for k in range(n):
            tt = T(rng.uniform(0.05, 0.12)); sweep = f0 * (1 + 0.5 * np.sin(np.pi * tt / tt[-1]) * rng.choice([-1, 1]))
            s = np.sin(2 * np.pi * np.cumsum(sweep) / SR) * np.hanning(len(tt))
            i = int((t0 + k * 0.13) * SR); out[i:i + len(s)] += s * rng.uniform(0.04, 0.1)
    return out
def wind(sec, strength=1.0):
    t = T(sec); x = bp(np.cumsum(noise(sec)) * 0.02, 150, 900)
    return x / (np.abs(x).max() + 1e-9) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.11 * t + 1) * np.sin(2 * np.pi * 0.037 * t)) * 0.3 * strength
def fire(sec, strength=1.0):
    roar = lp(noise(sec), 250) * 0.5
    roar = roar / (np.abs(roar).max() + 1e-9) * 0.25
    cr = np.zeros(int(sec * SR)); idx = rng.integers(0, len(cr) - 2000, int(sec * 25))
    for i in idx:
        L = rng.integers(80, 900); cr[i:i + L] += rng.standard_normal(L) * np.exp(-np.arange(L) / (L / 4)) * rng.uniform(0.05, 0.6)
    return (roar + hp(cr, 1200) * 0.5) * strength
def river(sec): x = bp(noise(sec), 300, 2500); return x / np.abs(x).max() * 0.12
def whoosh(sec=1.3, lo=300, hi=3000):
    t = T(sec); x = noise(sec); out = np.zeros_like(x); step = 2048
    for i in range(0, len(x), step):
        p = i / len(x); fc = lo + (hi - lo) * np.sin(np.pi * p)
        out[i:i + step] = bp(x[max(0, i - 4096):i + step], fc * 0.7, fc * 1.3)[-len(x[i:i + step]):]
    return out * np.sin(np.pi * t / sec) ** 2 * 0.6
def arrow():
    t = T(0.6); tw = np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.08) * 0.6
    return np.concatenate([tw[: int(0.15 * SR)], whoosh(0.45, 1500, 6000)])
def rumble(sec=3.0):
    t = T(sec); x = lp(noise(sec), 110, 4); return x / np.abs(x).max() * np.exp(-t / (sec / 3)) * 0.9
def ignite():
    return np.concatenate([whoosh(0.9, 200, 1500) * 1.2, np.zeros(1)]) + 0

# ---------------------------------------------------------------- cue sheet
# mood: (drone, pad_third, pad_bright, pad_gain, flute, drums, bells)
MOODS = {
    "mystery":  (1.0, "g", 0.2, 0.8, None, None, 0),
    "title":    (0.8, "g", 0.5, 1.0, None, "boom", 0),
    "archive":  (1.0, "G", 0.3, 0.7, None, None, 1),
    "calm":     (1.0, "G", 0.6, 0.8, "calm", None, 0),
    "wonder":   (1.0, "G", 0.7, 0.8, "wonder", None, 1),
    "chase":    (0.6, "g", 0.5, 0.9, None, "run", 0),
    "tension":  (0.8, "g", 0.3, 1.0, None, "heart", 0),
    "danger":   (0.5, "r", 0.6, 1.2, None, "war", 0),
    "sad":      (1.0, "g", 0.2, 0.9, "sad", None, 0),
    "war":      (0.4, "g", 0.7, 1.2, None, "war", 0),
    "cold":     (0.9, "g", 0.1, 1.0, "sad", "heart", 0),
    "divine":   (1.0, "G", 0.9, 1.0, "devot", None, 2),
    "secret":   (1.0, "g", 0.2, 0.7, "mystic", None, 0),
    "devot":    (1.0, "G", 0.6, 0.9, "devot", None, 2),
    "mystic":   (0.9, "r", 0.4, 0.9, "mystic", None, 1),
    "reflect":  (1.0, "G", 0.4, 0.8, "calm", None, 1),
}
CUES = {  # scene: (mood, beds, [(fraction of scene, effect)])
    "cold_open": ("mystery", ["crickets", "wind"], []),
    "title": ("title", ["fire"], [(0.02, "rumble")]),
    "archive": ("archive", ["candle"], []),
    "panchavati": ("calm", ["birds", "river"], []),
    "golden_deer": ("wonder", ["birds"], []),
    "chase": ("chase", ["wind"], [(0.55, "arrow"), (0.62, "rumble")]),
    "lakshman_leaves": ("tension", ["wind"], []),
    "sadhu": ("tension", ["crickets"], [(0.85, "rumble")]),
    "abduction": ("danger", ["stormwind"], [(0.05, "rumble"), (0.2, "whoosh")]),
    "ashoka": ("sad", ["crickets"], []),
    "war": ("war", ["stormwind"], [(0.3, "arrow"), (0.55, "arrow"), (0.75, "rumble")]),
    "harsh_words": ("cold", ["wind"], []),
    "pyre": ("cold", ["fire"], [(0.1, "ignite")]),
    "agni": ("divine", ["fire"], [(0.03, "whoosh")]),
    "timeline": ("archive", ["candle"], [(0.2, "bell"), (0.45, "bell"), (0.7, "bell")]),
    "manas_instruction": ("secret", ["crickets", "smallfire"], []),
    "into_fire": ("secret", ["smallfire"], [(0.2, "whoosh")]),
    "shadow_taken": ("danger", ["stormwind"], []),
    "manas_return": ("divine", ["fire"], [(0.35, "whoosh")]),
    "why": ("devot", [], [(0.05, "bell")]),
    "draupadi": ("mystic", ["wind"], [(0.6, "ignite")]),
    "helen": ("mystic", ["wind"], [(0.35, "rumble")]),
    "two_sitas": ("reflect", [], []),
    "outro": ("archive", ["candle"], [(0.85, "bell")]),
}

def main():
    music = np.zeros((N, 2)); fx = np.zeros((N, 2)); XF = 2.0
    for p in PLAN:
        s0, dur = p["start"], p["dur"]; mood, beds, events = CUES[p["id"]]
        drone, third, bright, pgain, fl, dr, bells = MOODS[mood]
        seg = int((dur + XF) * SR); t = np.arange(seg) / SR
        fade = np.minimum(1, t / XF) * np.minimum(1, (dur + XF - t) / XF)
        m = np.zeros((seg, 2))
        k = 0; tt = 0.0  # tanpura cycle: Pa Sa Sa Sa(low), one pluck every 1.25 s, alternating sides
        while tt < dur + XF:
            x = PLUCKS[k % 4]; i = int(tt * SR); x = x[: seg - i]
            m[i:i + len(x)] += x[:, None] * drone * [0.9, 0.6] if k % 2 else x[:, None] * drone * [0.6, 0.9]
            k += 1; tt += 1.25
        m += pad(dur + XF, third, bright)[:, None] * pgain * [1, 0.92]
        if fl:
            ph = flute(PHRASES[fl]); tt = 2.5
            while tt + len(ph) / SR < dur + 0.5:
                i = int(tt * SR); m[i:i + len(ph), 0] += ph * 0.55; m[i:i + len(ph), 1] += ph * 0.45; tt += len(ph) / SR + 6
        if dr:
            hit = drum(62 if dr != "run" else 80, 0.5 if dr == "boom" else 0.35); low = drum(48, 0.6, 0.1)
            step = {"boom": 4.0, "heart": 1.6, "run": 0.43, "war": 0.36}[dr]; tt = 0.5; n = 0
            while tt < dur:
                g = {"boom": 1.0, "heart": 0.7 if n % 2 == 0 else 0.45, "run": 0.5 if n % 2 else 0.8, "war": 1.0 if n % 4 == 0 else 0.45}[dr]
                x = (low if dr in ("war", "boom") and n % 4 == 0 else hit)[: seg - int(tt * SR)]
                i = int(tt * SR); m[i:i + len(x)] += x[:, None] * g * 0.35
                tt += 0.25 if dr == "heart" and n % 2 == 0 else (step - 0.25 if dr == "heart" else step); n += 1
        if bells:
            for j in range(bells):
                b = bell(SA * 4 * (1 if j == 0 else 1.5)); tt = 1.0 + j * dur / 2
                x = b[: seg - int(tt * SR)]; i = int(tt * SR); m[i:i + len(x)] += x[:, None] * 0.25 * [0.8, 1.0]
        m *= fade[:, None]
        i0 = int(max(0, s0 - XF / 2) * SR); m = m[: N - i0]; music[i0:i0 + len(m)] += m
        # effects
        f = np.zeros(seg)
        for b in beds:
            f += {"crickets": lambda: crickets(dur + XF), "wind": lambda: wind(dur + XF), "stormwind": lambda: wind(dur + XF, 2.2),
                  "birds": lambda: birds(dur + XF), "river": lambda: river(dur + XF), "fire": lambda: fire(dur + XF),
                  "smallfire": lambda: fire(dur + XF, 0.4), "candle": lambda: fire(dur + XF, 0.12)}[b]()
        f *= fade
        add(fx, f, max(0, s0 - XF / 2), 1.0)
        for fr, e in events:
            x = {"arrow": arrow, "rumble": rumble, "whoosh": whoosh, "ignite": ignite, "bell": lambda: bell(SA * 6)}[e]()
            add(fx, x, s0 + fr * dur, 0.9, rng.uniform(-0.4, 0.4))
        if s0 > 0: add(fx, whoosh(1.1, 250, 1800), s0 - 0.5, 0.35, rng.uniform(-0.3, 0.3))  # ink-bleed transition
    music = reverb(music, 3.2, 0.4); fx = reverb(fx, 1.8, 0.2)
    for name, x in (("music", music), ("sfx", fx)):
        x = x[: int(TOTAL * SR)] / (np.abs(x).max() + 1e-9) * 0.9
        sf.write(os.path.join(HERE, name + ".wav"), x.astype(np.float32), SR)
        print(name, f"{len(x) / SR:.1f}s")

if __name__ == "__main__":
    main()
