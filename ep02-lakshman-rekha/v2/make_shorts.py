# Compose 1080x1920 Shorts from text-free landscape frames (.shN) rendered by `render.py range`.
#   python make_shorts.py N            -> final/shorts/shortN.mp4
#   python make_shorts.py still N T    -> chk_shortN.jpg (one composed frame at T seconds)
#   python make_shorts.py pansheet N   -> chk_panN.jpg (crop window drawn on source frames every 1.5 s, to tune "pan")
import os, sys, json, re, subprocess
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np, cv2
cv2.setNumThreads(1)
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
FF = os.path.join(HERE, "../../tools/ffmpeg")
W, H, FPS = 1080, 1920, 24
WIN_W, WIN_Y, WIN_H = 1080, 400, 960          # main picture window
CROP_W = round(1080 * WIN_W / WIN_H)           # source crop width for a 1080x960 window: 1215 px of the 1920 source
CAP_Y = 1475                                   # caption centre (inside Shorts safe zone)
END = 2.2                                      # end card seconds

SHORTS = {
    1: dict(ranges=[(0, 15.3), (296.9, 334.07)], hook=("रावण ले गया", "नकली सीता?!"), tag="तुलसीदास का छुपा रहस्य",
            pan=[(0, 960), (9.6, 960), (10.6, 1000), (15.2, 1000), (15.3, 1150), (22.5, 1150), (24, 1020), (35.1, 1020), (36.0, 650), (38.5, 650), (44, 1250), (45.3, 960)]),
    2: dict(ranges=[(82.62, 119.76)], hook=("लक्ष्मण रेखा", "थी ही नहीं?!"), tag="वाल्मीकि रामायण का सच",
            pan=[(0, 820), (3.8, 820), (4.6, 700), (15.4, 700), (16.2, 820), (32, 820), (33.5, 950)]),
    3: dict(ranges=[(199.38, 218.11), (334.07, 358.98)], hook=("अग्नि परीक्षा", "या अदला-बदली?"), tag="वाल्मीकि vs तुलसीदास",
            pan=[(0, 700), (6.5, 1313), (14.6, 1313), (15.3, 960), (18.7, 960), (19.2, 1180), (24, 1180), (26, 960), (29.5, 960), (30.5, 820)]),
    4: dict(ranges=[(390.4, 441.59)], hook=("छाया सीता बनीं", "द्रौपदी?!"), tag="+ ट्रॉय की हेलेन का रहस्य",
            pan=[(0, 900), (11, 900), (12, 960)]),
}

def F(n, sz, wt):
    f = ImageFont.truetype("fonts/" + n, sz)
    try: f.set_variation_by_axes([min(max(wt, a["minimum"]), a["maximum"]) for a in f.get_variation_axes()])
    except Exception: pass
    return f
F_HOOK, F_TAG, F_CAP, F_BRAND, F_END = F("NotoSansDevanagari.ttf", 118, 900), F("NotoSansDevanagari.ttf", 50, 700), \
    F("NotoSansDevanagari.ttf", 92, 850), F("Cinzel.ttf", 40, 700), F("NotoSansDevanagari.ttf", 84, 900)
YEL, WHT = (255, 208, 60), (255, 255, 255)

def words_timeline(ranges):
    """Script words with times in short-local seconds, taken from Whisper word times by char position."""
    plan = json.load(open("voice_el/plan.json")); tr = json.load(open("voice_el/transcripts.json"))
    sc = {s["id"]: s["text"] for s in json.load(open("audio/voice/scenes.json"))}
    out, off = [], 0.0
    for a, b in ranges:
        for p in plan:
            va = p["voiceAt"]
            if not (a - 0.01 <= p["start"] < b): continue
            ww = tr[p["id"]]["words"]; tot = sum(len(w["w"]) for w in ww); cum = np.cumsum([len(w["w"]) for w in ww]) / tot
            starts = np.array([w["s"] for w in ww]); ends = np.array([w["e"] for w in ww])
            text = sc[p["id"]].replace("द Inked Archive", "The Inked Archive")
            sw = text.split(); L = sum(len(x) for x in sw); acc = 0
            for x in sw:
                fr = (acc + 0.5) / L; acc += len(x)
                k = int(np.searchsorted(cum, fr)); k = min(k, len(ww) - 1)
                lo = cum[k - 1] if k else 0; q = (fr - lo) / max(cum[k] - lo, 1e-6)
                t = starts[k] + (ends[k] - starts[k]) * min(max(q - 0.5, 0), 0.5)  # near the word start
                out.append((off + va - a + t, x))
        off += b - a
    return out

def chunks(wt):
    res, cur = [], []
    for t, w in wt:
        cur.append((t, w))
        txt = " ".join(x for _, x in cur)
        if len(cur) >= 3 or len(txt) > 15 or re.search(r"[।?!,:]$", w):
            res.append(cur); cur = []
    if cur: res.append(cur)
    return res

def clean(w): return re.sub(r"[।,:;“”\"]", "", w)

def stroke_text(d, xy, s, f, fill, sw=9, anchor="mm"):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0))

_cap_cache = {}
def cap_img(chunk, hi):
    key = (tuple(w for _, w in chunk), hi)
    if key in _cap_cache: return _cap_cache[key]
    ws = [clean(w) for _, w in chunk]; d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    sp = 24; widths = [d0.textlength(w, font=F_CAP) for w in ws]; tw = sum(widths) + sp * (len(ws) - 1)
    im = Image.new("RGBA", (W, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = (W - tw) / 2
    for i, (w, wd) in enumerate(zip(ws, widths)):
        if i == hi:  # highlight pill behind the spoken word
            d.rounded_rectangle((x - 14, 38, x + wd + 14, 168), 22, fill=(200, 30, 30, 235))
        stroke_text(d, (x, 100), w, F_CAP, YEL if i == hi else WHT, sw=8, anchor="lm"); x += wd + sp
    a = np.asarray(im).astype(np.float32) / 255; _cap_cache[key] = a; return a

def over(canvas, rgba, y):
    h = rgba.shape[0]; a = rgba[..., 3:4]; seg = canvas[y:y + h]
    canvas[y:y + h] = seg * (1 - a) + rgba[..., :3][..., ::-1] * 255 * a  # canvas is BGR float

def hook_img(cfg):
    im = Image.new("RGBA", (W, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((W // 2, 46), "THE INKED ARCHIVE", font=F_BRAND, fill=(235, 200, 120), anchor="mm")
    stroke_text(d, (W // 2, 150), cfg["hook"][0], F_HOOK, WHT, sw=11)
    stroke_text(d, (W // 2, 285), cfg["hook"][1], F_HOOK, YEL, sw=11)
    return np.asarray(im).astype(np.float32) / 255

def tag_img(cfg):
    im = Image.new("RGBA", (W, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    tw = d.textlength(cfg["tag"], font=F_TAG); x0 = (W - tw) / 2 - 28
    d.rounded_rectangle((x0, 6, x0 + tw + 56, 84), 20, fill=(190, 20, 20, 240), outline=(255, 255, 255, 255), width=3)
    d.text((W // 2, 45), cfg["tag"], font=F_TAG, fill=WHT, anchor="mm")
    return np.asarray(im).astype(np.float32) / 255

def end_img():
    im = Image.new("RGBA", (W, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    stroke_text(d, (W // 2, 120), "पूरी कहानी", F_END, WHT, sw=10)
    stroke_text(d, (W // 2, 240), "चैनल पर देखें", F_END, YEL, sw=10)
    d.rounded_rectangle((W // 2 - 300, 330, W // 2 + 300, 440), 55, fill=(200, 20, 20, 255))
    d.text((W // 2, 385), "SUBSCRIBE", font=F("Cinzel.ttf", 64, 900), fill=WHT, anchor="mm")
    return np.asarray(im).astype(np.float32) / 255

def pan_x(pan, t):
    ts = [p[0] for p in pan]; xs = [p[1] for p in pan]
    if t <= ts[0]: return xs[0]
    for (t0, x0), (t1, x1) in zip(pan, pan[1:]):
        if t <= t1:
            q = (t - t0) / max(t1 - t0, 1e-6); q = q * q * (3 - 2 * q); return x0 + (x1 - x0) * q
    return xs[-1]

def compose(src, t, cfg, caps, HOOK, TAG, n_total, endq=0.0):
    bg = cv2.resize(src, (240, 135), interpolation=cv2.INTER_AREA)
    bg = cv2.resize(bg[:, 82:158], (270, 480)); bg = cv2.GaussianBlur(bg, (0, 0), 6)
    c = cv2.resize(bg, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) * 0.42
    cx = int(round(min(max(pan_x(cfg["pan"], t), CROP_W / 2), 1920 - CROP_W / 2)))
    win = cv2.resize(src[:, cx - CROP_W // 2: cx - CROP_W // 2 + CROP_W], (WIN_W, WIN_H), interpolation=cv2.INTER_AREA).astype(np.float32)
    c[WIN_Y:WIN_Y + WIN_H] = win
    # soft top/bottom edge of the window
    for k in range(40):
        a = k / 40; c[WIN_Y + k] = c[WIN_Y + k] * (0.55 + 0.45 * a); c[WIN_Y + WIN_H - 1 - k] = c[WIN_Y + WIN_H - 1 - k] * (0.55 + 0.45 * a)
    if endq > 0: c *= 1 - 0.6 * endq
    # hook with a quick pop in the first 0.3 s
    if t < 0.3:
        s = 1.25 - 0.25 * (t / 0.3) ** 0.6; hk = cv2.resize(HOOK, None, fx=s, fy=s)
        y0 = max(0, (hk.shape[0] - 400) // 2); x0 = (hk.shape[1] - W) // 2; hk = hk[y0:y0 + 400, x0:x0 + W]
        over(c, hk, 0)
    else: over(c, HOOK, 0)
    if t < 4.0 and endq == 0:  # tag badge under the window for the first seconds
        a = min(1, t / 0.2, (4.0 - t) / 0.3); tg = TAG.copy(); tg[..., 3] *= a; over(c, tg, WIN_Y + WIN_H - 120)
    if endq == 0:
        for ch in caps:
            t0 = ch[0][0]; t1 = ch[-1][0] + 0.9
            if t0 - 0.05 <= t <= t1:
                hi = max(i for i, (tw, _) in enumerate(ch) if tw <= t + 0.05) if t >= t0 else 0
                cap = cap_img(ch, hi); over(c, cap, CAP_Y - 100); break
    # progress bar
    pw = int(W * min(1, t / n_total)); c[H - 10:H, :pw] = (40, 190, 255)
    return np.clip(c, 0, 255).astype(np.uint8)

def build(n):
    cfg = SHORTS[n]; src_dir = f".sh{n}"; files = sorted(os.listdir(src_dir)); N = len(files)
    wt = words_timeline(cfg["ranges"]); caps = chunks(wt)
    # captions end where the next chunk begins
    HOOK, TAG, END_I = hook_img(cfg), tag_img(cfg), end_img()
    total = N / FPS + END; ne = int(END * FPS)
    os.makedirs("final/shorts", exist_ok=True); out = f"final/shorts/short{n}_video.mp4"
    p = subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-maxrate", "9M", "-bufsize", "18M", "-pix_fmt", "yuv420p",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out], stdin=subprocess.PIPE)
    last = None
    for k, f in enumerate(files):
        src = cv2.imread(os.path.join(src_dir, f)); last = src
        p.stdin.write(compose(src, k / FPS, cfg, caps, HOOK, TAG, total).tobytes())
    for k in range(ne):
        t = N / FPS + k / FPS; q = min(1, k / (0.4 * FPS))
        c = compose(last, t, cfg, caps, HOOK, TAG, total, endq=q).astype(np.float32)
        e = END_I.copy(); e[..., 3] *= q; over(c, e, WIN_Y + 200)
        p.stdin.write(np.clip(c, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    # audio: same ranges from the final mix, tiny fades at cuts, fade out over the end card
    parts, flt = [], []
    for i, (a, b) in enumerate(cfg["ranges"]):
        flt.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.06,afade=t=out:st={b - a - 0.08}:d=0.08[a{i}]")
        parts.append(f"[a{i}]")
    dur = sum(b - a for a, b in cfg["ranges"])
    flt.append("".join(parts) + f"concat=n={len(parts)}:v=0:a=1,apad=pad_dur={END},afade=t=out:st={dur + 0.2}:d={END - 0.2}[aout]")
    final = f"final/shorts/short{n}.mp4"
    subprocess.run([FF, "-y", "-loglevel", "error", "-i", "audio/final_mix_el.m4a", "-i", out, "-filter_complex", ";".join(flt),
                    "-map", "1:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final], check=True)
    os.remove(out); print(final, os.path.getsize(final) // 1e6, "MB", round(total, 1), "s")

if __name__ == "__main__":
    if sys.argv[1] == "still":  # still N t -> chk_short.jpg
        n, t = int(sys.argv[2]), float(sys.argv[3]); cfg = SHORTS[n]
        caps = chunks(words_timeline(cfg["ranges"])); src = cv2.imread(f".sh{n}/f{int(t * FPS):06d}.jpg")
        cv2.imwrite(f"chk_short{n}.jpg", compose(src, t, cfg, caps, hook_img(cfg), tag_img(cfg), 60), [cv2.IMWRITE_JPEG_QUALITY, 85])
    elif sys.argv[1] == "pansheet":
        n = int(sys.argv[2]); cfg = SHORTS[n]; N = len(os.listdir(f".sh{n}")); ts = np.arange(0.3, N / FPS, 1.5)
        tw, th, cols = 320, 180, 8; rows = (len(ts) + cols - 1) // cols; S = np.zeros((rows * th, cols * tw, 3), np.uint8)
        for i, t in enumerate(ts):
            im = cv2.imread(f".sh{n}/f{int(t * FPS):06d}.jpg"); cx = min(max(pan_x(cfg["pan"], t), CROP_W / 2), 1920 - CROP_W / 2)
            cv2.rectangle(im, (int(cx - CROP_W / 2), 0), (int(cx + CROP_W / 2), 1079), (0, 255, 255), 10)
            im = cv2.resize(im, (tw, th)); cv2.putText(im, f"{t:.1f}", (4, 22), 0, 0.7, (0, 255, 0), 2)
            S[(i // cols) * th:(i // cols + 1) * th, (i % cols) * tw:(i % cols + 1) * tw] = im
        cv2.imwrite(f"chk_pan{n}.jpg", S, [cv2.IMWRITE_JPEG_QUALITY, 80])
    else:
        build(int(sys.argv[1]))
