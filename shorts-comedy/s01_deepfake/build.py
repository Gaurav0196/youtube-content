# Short s01: "रामायण का पहला Deepfake Scam" — a cyber-safety advisory built from Ep01 footage.
#   python build.py tts        -> vo/NN.wav (Edge TTS placeholder; replace with ElevenLabs takes vo/NN.wav of the same names)
#   python build.py still T    -> chk_still.jpg
#   python build.py video      -> out/s01_deepfake_scam.mp4
import os, sys, json, math, subprocess, re
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import butter, sosfilt, resample_poly

HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
R = os.path.abspath("../.."); EP = os.path.join(R, "ep01-chhaya-sita/v2"); FF = os.path.join(R, "tools/ffmpeg")
FONTS = os.path.join(EP, "fonts"); W, H, FPS, SR = 1080, 1920, 24, 48000
VOICE = "hi-IN-SwaraNeural"   # deadpan "official advisory" voice; the cloned cry is the channel's real ElevenLabs narrator

# ----------------------------------------------------------------------------- script
# seg: label, title, visual shots; lines spoken in order. "CRY" = the Ep01 ElevenLabs take "हा सीते! हा लक्ष्मण!"
SEGS = [
 dict(key="hook", label="चेतावनी", title="Case No. 3/45", red=True,
      lines=["सावधान।", "यह स्कैम, रामायण जितना पुराना है।"],
      shots=[(".sh1", 0.8, 1050, 1.0, 1.15)]),
 dict(key="s1", label="STEP 1", title="Too good to be true",
      lines=["पहला कदम। लालच।", "सोने का हिरण, रत्नों से जड़ा।", "असल में, राक्षस मारीच।"],
      shots=[(".sh1", 3.0, 1080, 1.0, 1.1), (".sh1", 6.2, 1120, 1.0, 1.08), ("@2", ".sh1", 10.4, 960, 1.0, 1.1)]),
 dict(key="s2", label="STEP 2", title="Voice cloning",
      lines=["दूसरा कदम। आवाज़ की नकल।", "मारीच, राम की आवाज़ में पुकारता है।", "CRY", "वाल्मीकि लिखते हैं, राघव जैसी आवाज़ बनाकर।"],
      shots=[(".sh2", 4.6, 700, 1.0, 1.08), ("@2", ".sh1", 12.0, 960, 1.05, 1.2), ("@3", ".sh2", 10.6, 760, 1.0, 1.1)]),
 dict(key="s3", label="STEP 3", title="Isolation",
      lines=["तीसरा कदम। घबराहट।", "परिवार का एक सदस्य, मदद को दौड़ता है।", "घर अकेला।"],
      shots=[(".sh2", 17.0, 760, 1.0, 1.08), ("@1", ".sh2", 27.5, 800, 1.0, 1.06), ("@2", ".sh2", 33.6, 1000, 1.0, 1.12)]),
 dict(key="s4", label="STEP 4", title="Trusted identity",
      lines=["चौथा कदम। भरोसेमंद चेहरा।", "भगवा, दंड, कमंडल।", "दरवाज़ा, ख़ुद खुल जाता है।"],
      shots=[("clip06", 0.0, 660, 1.0, 1.1)]),
 dict(key="turn", label="सबसे बड़ी बात", title="किसी ने नहीं सुना", red=True,
      lines=["लक्ष्मण ने पहली बार में पहचान लिया था।", "यह राम की आवाज़ नहीं, माया है।", "किसी ने नहीं सुना।"],
      shots=[(".sh2", 17.6, 1060, 1.55, 1.75)]),
 dict(key="advice", label="आज की सलाह", title="Call काटें. ख़ुद Call करें.",
      lines=["किसी अपने की, घबराई आवाज़ में कॉल आए?", "कॉल काटिए।", "ख़ुद कॉल कीजिए।"],
      shots=[("PHONE",)]),
]
GAP, CRY_SRC = 0.26, (os.path.join(EP, "voice_el/enh/06_chase.wav"), 11.95, 14.35)
END = 3.2

# ----------------------------------------------------------------------------- voice
def tts():
    os.makedirs("vo", exist_ok=True); n = 0
    exe = os.path.join(R, "tools/venv/bin/edge-tts")
    for s in SEGS:
        for ln in s["lines"]:
            n += 1
            if ln == "CRY": continue
            wav = f"vo/{n:02d}.wav"
            if os.path.exists(wav): continue
            subprocess.run([exe, "--voice", VOICE, "--rate=+4%", "--pitch=-2Hz", "--text", ln, "--write-media", "vo/tmp.mp3"], check=True, capture_output=True)
            subprocess.run([FF, "-y", "-loglevel", "error", "-i", "vo/tmp.mp3", "-af",
                            "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,aresample=48000",
                            "-ac", "1", wav], check=True)
            print(wav, ln, flush=True)
    os.remove("vo/tmp.mp3") if os.path.exists("vo/tmp.mp3") else None

def cry():
    x, sr = sf.read(CRY_SRC[0], dtype="float32"); x = x[int(CRY_SRC[1] * sr):int(CRY_SRC[2] * sr)]
    x = sosfilt(butter(4, [320, 3300], "bandpass", fs=sr, output="sos"), x)      # phone line
    x = np.round(x * 90) / 90                                                     # slight digital grit
    x = np.tanh(x * 2.2) / np.tanh(2.2)
    t = np.arange(len(x)) / sr; x *= 1 - 0.18 * (np.sin(2 * np.pi * 7 * t) > 0.92)  # tiny dropouts
    return x

def timeline():
    """[(t0, t1, seg_index, line_index, text)] and the voice track."""
    tl, t, n, clips = [], 0.35, 0, []
    for si, s in enumerate(SEGS):
        for li, ln in enumerate(s["lines"]):
            n += 1
            x = cry() if ln == "CRY" else sf.read(f"vo/{n:02d}.wav", dtype="float32")[0]
            if ln == "CRY": t += 0.9   # ring first
            if ln.startswith("किसी ने नहीं"): t += 0.6   # deadpan beat
            tl.append((t, t + len(x) / SR, si, li, ln)); clips.append((t, x)); t += len(x) / SR + GAP
        t += 0.22
    total = t + END
    v = np.zeros(int(total * SR) + SR, np.float32)
    for t0, x in clips: i = int(t0 * SR); v[i:i + len(x)] += x
    return tl, v, total

# ----------------------------------------------------------------------------- audio bed (all generated)
def bed(total, tl):
    n = int(total * SR) + SR; t = np.arange(n) / SR; rng = np.random.default_rng(4)
    drone = 0.05 * (np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 82.4 * t + np.sin(0.3 * t)))
    drone *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t) ** 2
    tick = np.zeros(n, np.float32); k = np.exp(-np.arange(int(0.03 * SR)) / (0.004 * SR)) * rng.standard_normal(int(0.03 * SR))
    for s in np.arange(0.4, total - END, 0.5): i = int(s * SR); tick[i:i + len(k)] += k * (0.06 if int(s * 2) % 2 == 0 else 0.035)
    tick = sosfilt(butter(2, 2500, "highpass", fs=SR, output="sos"), tick)
    fx = np.zeros(n, np.float32)
    def put(x, at, g=1.0):
        i = int(at * SR); fx[i:i + len(x)] += (x * g)[: max(0, n - i)]
    def thud():
        q = np.arange(int(0.35 * SR)) / SR; return (np.sin(2 * np.pi * (70 + 60 * np.exp(-q * 20)) * q) * np.exp(-q * 9) + 0.3 * rng.standard_normal(len(q)) * np.exp(-q * 40)).astype(np.float32)
    def keyclick():
        q = np.arange(int(0.025 * SR)) / SR; return (rng.standard_normal(len(q)) * np.exp(-q * 300)).astype(np.float32)
    def ring():
        q = np.arange(int(0.8 * SR)) / SR; y = (np.sin(2 * np.pi * 440 * q) + np.sin(2 * np.pi * 480 * q)) * 0.5 * ((q % 0.4) < 0.3); return y.astype(np.float32)
    def hangup():
        q = np.arange(int(0.6 * SR)) / SR; return (np.sin(2 * np.pi * 480 * q) * ((q % 0.2) < 0.1) * 0.6).astype(np.float32)
    seg_start = {}
    for t0, t1, si, li, ln in tl:
        seg_start.setdefault(si, t0)
        if ln == "CRY": put(ring(), t0 - 0.85, 0.35)
        else:
            for c in np.arange(t0, t0 + min(t1 - t0, 2.2), 0.055): put(keyclick(), c + rng.uniform(0, 0.02), 0.05)   # typewriter while the card types
    for si, st in seg_start.items():
        put(thud(), st - 0.2, 0.5 if SEGS[si].get("red") else 0.3)
    adv = [t0 for t0, t1, si, li, ln in tl if SEGS[si]["key"] == "advice" and li == 1][0]; put(hangup(), adv + 0.2, 0.25)
    m = np.stack([drone + tick + fx, drone + tick * 0.8 + fx], 1)
    fade = np.minimum(1, t / 0.4)[:, None] * np.clip((total - t) / 1.5, 0, 1)[:, None]
    return (m * fade).astype(np.float32)

# ----------------------------------------------------------------------------- graphics
def F(n, sz, wt=400):
    f = ImageFont.truetype(os.path.join(FONTS, n), sz)
    try: f.set_variation_by_axes([min(max(wt, a["minimum"]), a["maximum"]) for a in f.get_variation_axes()])
    except Exception: pass
    return f
HI = lambda sz, wt=700: F("NotoSansDevanagari.ttf", sz, wt)
NAVY, RED, PAPER, INK, GOLD = (15, 28, 61), (200, 24, 30), (242, 236, 222), (28, 28, 34), (230, 190, 110)
WIN_Y, WIN_H, CARD_Y = 330, 960, 1320

def header():
    im = Image.new("RGB", (W, WIN_Y), NAVY); d = ImageDraw.Draw(im)
    # generic shield mark (not any government emblem)
    d.polygon([(70, 70), (150, 70), (150, 150), (110, 190), (70, 150)], outline=GOLD, width=5)
    d.line([(92, 128), (106, 146), (132, 104)], fill=GOLD, width=7)
    d.text((180, 78), "साइबर सुरक्षा सलाह", font=HI(64, 800), fill=(255, 255, 255))
    d.text((182, 162), "एक शैक्षिक प्रस्तुति · THE INKED ARCHIVE", font=HI(30, 600), fill=GOLD)
    for i, c in enumerate([(255, 153, 51), (255, 255, 255), (19, 136, 8)]): d.rectangle((0, 250 + i * 8, W, 257 + i * 8), fill=c)
    d.text((W - 40, 300), "स्रोत: वाल्मीकि रामायण, अरण्य कांड", font=HI(24, 500), fill=(170, 180, 205), anchor="rm")
    return np.asarray(im)[..., ::-1].astype(np.float32)
HEADER = header()

def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        tst = (cur + " " + w).strip()
        if d.textlength(tst, font=font) <= maxw: cur = tst
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def card(seg, text, typed, red_mode, steps_done):
    bg = (120, 14, 20) if red_mode else PAPER; fg = (255, 255, 255) if red_mode else INK
    im = Image.new("RGB", (W, H - CARD_Y), (10, 16, 36)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 10, W - 40, 420), 18, fill=bg)
    lab = seg["label"]; lw = d.textlength(lab, font=HI(34, 800)) + 40
    d.rounded_rectangle((72, 36, 72 + lw, 92), 10, fill=(255, 255, 255) if red_mode else RED)
    d.text((92, 64), lab, font=HI(34, 800), fill=RED if red_mode else (255, 255, 255), anchor="lm")
    d.text((72 + lw + 24, 64), seg["title"], font=HI(40, 800), fill=(255, 220, 160) if red_mode else NAVY, anchor="lm")
    if text and text != "CRY":
        ws = text.split(); vis = " ".join(ws[:max(1, math.ceil(len(ws) * typed))])
        f = HI(54, 700); y = 130
        for ln in wrap(d, vis, f, W - 160)[:4]:
            d.text((80, y), ln, font=f, fill=fg); y += 74
        if typed < 1 and int(typed * 40) % 2 == 0:
            cx = 80 + (d.textlength(wrap(d, vis, f, W - 160)[-1], font=f) if vis else 0) + 8; d.rectangle((cx, y - 64, cx + 20, y - 10), fill=RED)
    # step tracker
    x = 250
    d.text((70, 520), "प्रगति", font=HI(28, 600), fill=(150, 160, 190))
    for k in range(4):
        on = k < steps_done; c = RED if on else (60, 70, 100)
        d.ellipse((x + k * 150, 505, x + k * 150 + 32, 537), fill=c); d.text((x + k * 150 + 44, 521), f"STEP {k + 1}", font=HI(24, 700), fill=(220, 220, 230) if on else (110, 120, 150), anchor="lm")
    return np.asarray(im)[..., ::-1].astype(np.float32)

def rgba(draw_fn, size):
    im = Image.new("RGBA", size, (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(im), im); return np.asarray(im).astype(np.float32) / 255
def over(c, a, x, y):
    h, w = a.shape[:2]; y0, x0 = max(0, y), max(0, x); y1, x1 = min(c.shape[0], y + h), min(c.shape[1], x + w)
    if y1 <= y0 or x1 <= x0: return
    s = a[y0 - y:y1 - y, x0 - x:x1 - x]; al = s[..., 3:4]
    c[y0:y1, x0:x1] = c[y0:y1, x0:x1] * (1 - al) + s[..., :3][..., ::-1] * 255 * al

def stamp(text, col=RED, rot=-12, size=96):
    def fn(d, im):
        f = HI(size, 900); tw = d.textlength(text, font=f)
        d.rounded_rectangle((10, 10, tw + 70, size + 60), 14, outline=col + (255,), width=9); d.text((40, size // 2 + 30), text, font=f, fill=col + (255,), anchor="lm")
    a = rgba(fn, (900, 260)); M = cv2.getRotationMatrix2D((450, 130), rot, 1.0)
    return cv2.warpAffine(a, M, (900, 260))
TAGS = {k: None for k in ["भगवा", "दंड", "कमंडल"]}
STAMPS = {"alert": stamp("ALERT"), "fake": stamp("FAKE PROFILE", size=70), "clone": stamp("VOICE CLONE", size=70, rot=8), "unverified": stamp("UNVERIFIED", size=70, rot=-8)}

def tag_box(label, tick=False):
    def fn(d, im):
        f = HI(40, 800); tw = d.textlength(label, font=f) + (56 if tick else 0)
        d.rectangle((0, 0, tw + 36, 64), fill=RED + (235,)); d.text((18, 32), label, font=f, fill=(255, 255, 255, 255), anchor="lm")
        if tick: x = tw - 20; d.line([(x, 34), (x + 12, 48), (x + 34, 16)], fill=(255, 255, 255, 255), width=7)
    return rgba(fn, (700, 70))

TAGS = {k: tag_box(k, tick=True) for k in TAGS}
def call_ui(t_in, amp, caller="राम", reveal=0.0):
    def fn(d, im):
        d.rounded_rectangle((0, 0, 760, 300), 40, fill=(18, 18, 22, 235))
        d.ellipse((40, 40, 150, 150), fill=(60, 120, 200, 255)); d.text((95, 95), "रा", font=HI(54, 800), fill=(255, 255, 255, 255), anchor="mm")
        d.text((180, 60), "Incoming call…", font=HI(30, 500), fill=(170, 170, 180, 255))
        d.text((180, 118), caller, font=HI(64, 800), fill=(255, 255, 255, 255), anchor="lm")
        if reveal > 0:
            d.text((180, 178), "असली caller: मारीच", font=HI(36, 800), fill=(255, 80, 80, int(255 * reveal)), anchor="lm")
        for k in range(22):   # live waveform
            hgt = 6 + amp * 70 * (0.5 + 0.5 * math.sin(k * 1.7 + t_in * 18))
            d.rounded_rectangle((60 + k * 30, 260 - hgt / 2 - 20, 74 + k * 30, 260 + hgt / 2 - 20), 6, fill=(90, 220, 140, 255))
    return rgba(fn, (760, 300))

def phone_card(t, t_cut, t_back):
    """the advice visual: a phone with the call being cut, then a call back."""
    im = Image.new("RGB", (W, WIN_H), (12, 20, 44)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((300, 60, 780, 900), 60, fill=(25, 25, 30), outline=(90, 95, 110), width=6)
    q = t - (t_cut - 1.4)
    if t < t_back - 0.1:
        d.text((540, 250), "Incoming call", font=HI(34, 500), fill=(170, 170, 180), anchor="mm"); d.text((540, 330), "“अपना”", font=HI(64, 800), fill=(255, 255, 255), anchor="mm")
        d.text((540, 420), "घबराई आवाज़ · पैसे चाहिए", font=HI(30, 600), fill=(255, 120, 120), anchor="mm")
        pulse = 1 + 0.08 * math.sin(q * 10) if t > t_cut - 0.6 else 1
        r = 60 * pulse; d.ellipse((420 - r, 720 - r, 420 + r, 720 + r), fill=(220, 40, 40)); d.line([(395, 695), (445, 745)], fill=(255, 255, 255), width=10); d.line([(445, 695), (395, 745)], fill=(255, 255, 255), width=10)
        d.ellipse((600, 660, 720, 780), fill=(40, 60, 45))
        if t > t_cut: d.text((420, 830), "CUT", font=HI(34, 800), fill=(255, 90, 90), anchor="mm")
    else:
        d.text((540, 250), "Calling…", font=HI(34, 500), fill=(170, 170, 180), anchor="mm"); d.text((540, 330), "सेव किया हुआ नंबर", font=HI(50, 800), fill=(255, 255, 255), anchor="mm")
        d.text((540, 420), "ख़ुद पुष्टि करें", font=HI(34, 700), fill=(120, 230, 150), anchor="mm")
        d.ellipse((480, 660, 600, 780), fill=(40, 180, 80)); d.line([(510, 722), (532, 746), (572, 694)], fill=(255, 255, 255), width=11)
    d.text((540, 940), "साइबर अपराध हेल्पलाइन: 1930  ·  cybercrime.gov.in", font=HI(32, 700), fill=GOLD, anchor="mm")
    return np.asarray(im)[..., ::-1].astype(np.float32)

# ----------------------------------------------------------------------------- frames
_cache = {}
def src_frame(src, t):
    if src == "clip06":
        d = os.path.join(EP, "clips_proc/clip06_sadhu_walks"); n = len(os.listdir(d)); k = min(int(t * 24 * 0.8), n - 1); f = os.path.join(d, f"f{k:04d}.jpg")
    else:
        d = os.path.join(EP, src); n = len(os.listdir(d)); f = os.path.join(d, f"f{min(int(t * 24), n - 1):06d}.jpg")
    im = _cache.get(f)
    if im is None:
        if len(_cache) > 60: _cache.clear()
        im = _cache[f] = cv2.imread(f)
    return im

def window(shot, q, dur):
    """shot = (src, t_start, cx, zoom0, zoom1): the source plays forward, with a slow push-in."""
    src, ts, cx, z0, z1 = shot
    im = src_frame(src, ts + q)
    z = z0 + (z1 - z0) * min(1, q / max(dur, 0.1)); cw = 1215 / z; ch = 1080 / z
    cx = min(max(cx, cw / 2), 1920 - cw / 2); cy = 540 if z < 1.2 else 600
    cy = min(max(cy, ch / 2), 1080 - ch / 2)
    M = np.float32([[W / cw, 0, -(cx - cw / 2) * W / cw], [0, WIN_H / ch, -(cy - ch / 2) * WIN_H / ch]])
    return cv2.warpAffine(im, M, (W, WIN_H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)

def seg_shots(si, tl):
    """expand shots with '@k' = start at line k of the segment -> [(t_abs_start, shot)]"""
    lines = [(t0, t1) for t0, t1, s, li, _ in tl if s == si]; out = []
    for sh in SEGS[si]["shots"]:
        if sh[0] == "PHONE": out.append((lines[0][0] - 0.3, sh)); continue
        if isinstance(sh[0], str) and sh[0].startswith("@"): out.append((lines[int(sh[0][1:])][0] - 0.15, sh[1:]))
        else: out.append((lines[0][0] - 0.3, sh))
    return out

def frame(T, tl, total, vamp):
    c = np.zeros((H, W, 3), np.float32); c[:WIN_Y] = HEADER
    segs_t = {}
    for t0, t1, si, li, ln in tl: segs_t.setdefault(si, [t0, t1]); segs_t[si][1] = t1
    if T >= total - END:   # end card
        e = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(e)
        d.text((W // 2, 700), "यह scam नया नहीं है।", font=HI(70, 800), fill=(255, 255, 255), anchor="mm")
        d.text((W // 2, 800), "सावधानी भी पुरानी है।", font=HI(70, 800), fill=GOLD, anchor="mm")
        d.text((W // 2, 1000), "स्रोत: वाल्मीकि रामायण · अरण्य कांड 3.42–3.46", font=HI(34, 600), fill=(190, 200, 220), anchor="mm")
        d.text((W // 2, 1180), "THE INKED ARCHIVE", font=F("Cinzel.ttf", 64, 800), fill=GOLD, anchor="mm")
        d.text((W // 2, 1260), "मूल ग्रंथ क्या कहता है · पूरी कहानी चैनल पर", font=HI(34, 600), fill=(220, 220, 230), anchor="mm")
        q = min(1, (T - (total - END)) / 0.4); return np.clip(np.asarray(e)[..., ::-1] * q + c * (1 - q), 0, 255).astype(np.uint8)
    si = max([s for s, (a, b) in segs_t.items() if a - 0.5 <= T] or [0]); seg = SEGS[si]
    cur = [x for x in tl if x[2] == si and x[0] - 0.05 <= T]; line = cur[-1] if cur else None
    # picture window
    shots = seg_shots(si, tl); st, shot = [x for x in shots if x[0] <= T + 1e-6][-1] if any(x[0] <= T for x in shots) else shots[0]
    if shot[0] == "PHONE":
        ls = [x for x in tl if x[2] == si]; win = phone_card(T, ls[1][0] + 0.2, ls[2][0])
    else:
        nxt = [x[0] for x in shots if x[0] > st]; dur = (nxt[0] if nxt else segs_t[si][1] + 0.6) - st
        win = window(shot, max(0, T - st), dur)
    if seg["key"] == "turn":   # cold desaturated push on Lakshman
        g = win.mean(2, keepdims=True); win = win * 0.35 + g * 0.65; win *= np.array([0.9, 0.9, 1.08], np.float32)
    if seg.get("red") and seg["key"] == "hook": win *= 0.55
    c[WIN_Y:WIN_Y + WIN_H] = win
    # scene-change flash
    for a, b in segs_t.values():
        if 0 <= T - (a - 0.35) < 0.12: c[WIN_Y:WIN_Y + WIN_H] = c[WIN_Y:WIN_Y + WIN_H] * 0.4 + 255 * 0.6 * (1 - (T - (a - 0.35)) / 0.12)
    # overlays
    key = seg["key"]; lt = lambda k: [x for x in tl if x[2] == si][k]
    def stamp_at(name, t_on, x, y):
        if T >= t_on:
            s = min(1, (T - t_on) / 0.12); a = STAMPS[name].copy(); sc = 1.6 - 0.6 * s
            a = cv2.resize(a, None, fx=sc, fy=sc); a[..., 3] *= min(1, s * 1.5); over(c, a, int(x - a.shape[1] / 2), int(y - a.shape[0] / 2))
    if key == "hook": stamp_at("alert", lt(0)[0] + 0.1, W // 2, WIN_Y + WIN_H // 2)
    if key == "s1" and T >= lt(2)[0] + 0.6:
        over(c, tag_box("मारीच · राक्षस"), 560, WIN_Y + 300); stamp_at("fake", lt(2)[0] + 1.2, W // 2, WIN_Y + 760)
    if key == "s2":
        cr = [x for x in tl if x[4] == "CRY"][0]
        if cr[0] - 0.9 <= T <= cr[1] + 1.2:
            i = int(T * SR); amp = float(np.abs(vamp[i:i + 1200]).mean() * 9) if cr[0] <= T <= cr[1] else 0.02
            ui = call_ui(T, min(1, amp), reveal=min(1, max(0, (T - cr[1] - 0.1) / 0.3)))
            sy = 1 - min(1, (T - (cr[0] - 0.9)) / 0.25); over(c, ui, 160, int(WIN_Y + 600 + 300 * sy))
        if T >= cr[1] + 0.2: stamp_at("clone", cr[1] + 0.2, W // 2, WIN_Y + 300)
    if key == "s4" and T >= lt(1)[0]:
        k = int((T - lt(1)[0]) / 0.9)
        for j, lab in enumerate(["भगवा", "दंड", "कमंडल"][:k + 1]): over(c, TAGS[lab], 60, WIN_Y + 80 + j * 90)
        if T >= lt(2)[0] + 0.8: stamp_at("unverified", lt(2)[0] + 0.8, W // 2, WIN_Y + 620)
    # card
    steps = {"hook": 0, "s1": 1, "s2": 2, "s3": 3, "s4": 4}.get(key, 4)
    text = line[4] if line else ""; typed = 1.0
    if line and line[4] != "CRY": typed = min(1, (T - line[0]) / max(0.6, (line[1] - line[0]) * 0.7))
    if line and line[4] == "CRY": text, typed = "“हा सीते! हा लक्ष्मण!”", 1.0
    c[CARD_Y:] = card(seg, text, typed, bool(seg.get("red")), steps)
    # vignette + grain
    return np.clip(c, 0, 255).astype(np.uint8)

def build_video():
    tl, v, total = timeline()
    m = bed(total, tl); n = min(len(m), len(v))
    # duck the bed under voice
    env = np.convolve(np.abs(v[:n]), np.ones(2400) / 2400, "same"); duck = 1 - 0.55 * np.clip(env * 12, 0, 1)
    mix = m[:n] * duck[:, None] + np.stack([v[:n], v[:n]], 1) * 0.95
    os.makedirs("out", exist_ok=True); sf.write("out/mix.wav", mix, SR, subtype="PCM_24")
    N = int(total * FPS); out = "out/video_only.mp4"
    p = subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-maxrate", "10M", "-bufsize", "20M", "-pix_fmt", "yuv420p",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out], stdin=subprocess.PIPE)
    for k in range(N): p.stdin.write(frame(k / FPS, tl, total, v).tobytes())
    p.stdin.close(); p.wait()
    final = "out/s01_deepfake_scam.mp4"
    subprocess.run([FF, "-y", "-loglevel", "error", "-i", out, "-i", "out/mix.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final], check=True)
    os.remove(out); print(final, round(os.path.getsize(final) / 1e6, 1), "MB", round(total, 1), "s")
    json.dump([dict(t0=round(a, 2), t1=round(b, 2), line=l) for a, b, _, _, l in tl], open("out/timeline.json", "w"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    if sys.argv[1] == "tts": tts()
    elif sys.argv[1] == "still":
        tl, v, total = timeline(); print("total", round(total, 1))
        ims = [frame(float(t), tl, total, v) for t in sys.argv[2].split(",")]
        cv2.imwrite("chk_still.jpg", cv2.resize(np.hstack(ims), None, fx=0.4, fy=0.4), [cv2.IMWRITE_JPEG_QUALITY, 85])
    elif sys.argv[1] == "video": build_video()
