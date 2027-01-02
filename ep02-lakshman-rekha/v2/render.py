# Ep01 v2 renderer: 2.5D depth-parallax backgrounds, layered character cut-outs, effects, Hindi titles.
#   python render.py stills 12.5,40,...        -> v2/stills/*.jpg
#   python render.py sheet                     -> v2/shot_sheet.jpg (one frame per shot)
#   python render.py frames [workers]          -> v2/.frames/*.jpg
import os, sys, json, math, glob
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np, cv2
cv2.setNumThreads(1)
from PIL import Image, ImageDraw, ImageFont
from shots import SCENES, CLIPS

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "images")
W, H, FPS, M = 1920, 1080, 24, 1.10
NO_TEXT = os.environ.get("NO_TEXT") == "1"
SHORT = [x for x in os.environ.get("SHORT_SCENES", "").split(",") if x]  # shorts: ink only between these, no global fade
BW, BH = int(W * M) // 2 * 2, int(H * M) // 2 * 2
BS = 1.3
PLAN = json.load(open(os.path.join(HERE, "voice_el/plan.json")))
DUR = {p["id"]: p["dur"] for p in PLAN}
START = {p["id"]: p["start"] for p in PLAN}
TOTAL = PLAN[-1]["start"] + PLAN[-1]["dur"]
ORDER = [p["id"] for p in PLAN]
TR, XF = 1.0, 0.8  # ink transition between scenes, crossfade between shots

def ease(p): p = min(1, max(0, p)); return p * p * (3 - 2 * p)
def lerp(a, b, p): return a + (b - a) * p
def smooth(a, b, x): return ease((x - a) / (b - a)) if b != a else float(x >= a)
def noise1(x, seed=0):
    i = np.floor(x); f = x - i
    h = lambda n: (np.sin(n * 127.1 + seed * 311.7) * 43758.5453) % 1
    return lerp(h(i), h(i + 1), f * f * (3 - 2 * f)) * 2 - 1

# ------------------------------------------------------------------ assets (cached per process)
_bg, _sp, _txt = {}, {}, {}
def bg(name):
    if name not in _bg:
        im = cv2.imread(os.path.join(IMG, "clean2x", name + ".png"))
        im = cv2.resize(im, (int(BW * BS), int(BH * BS)), interpolation=cv2.INTER_AREA)
        dp = os.path.join(IMG, "depth", name + ".png")
        d = cv2.imread(dp, -1).astype(np.float32) / 65535 if os.path.exists(dp) else np.full(im.shape[:2], 0.5, np.float32)
        d = cv2.GaussianBlur(cv2.resize(d, (BW, BH)), (0, 0), 18)
        y0, x0 = (BH - H) // 2, (BW - W) // 2
        _bg[name] = (im, d[y0:y0 + H, x0:x0 + W].copy())
    return _bg[name]

def sprite(name):
    if name not in _sp:
        s = cv2.imread(os.path.join(IMG, "sprites", name + ".png"), -1).astype(np.float32) / 255
        rgb, a = s[..., :3], s[..., 3:]
        pm = rgb * a
        glow = cv2.GaussianBlur(pm, (0, 0), max(6, s.shape[0] / 40))
        _sp[name] = (pm, a, glow)
    return _sp[name]

FONTS = {"hi": "fonts/TiroDevanagariHindi-Regular.ttf", "sans": "fonts/NotoSansDevanagari.ttf", "en": "fonts/Cinzel.ttf"}
def text_img(s, size, color, font="hi", shadow=True, box=None):
    key = (s, size, color, font, shadow, box)
    if key in _txt: return _txt[key]
    f = ImageFont.truetype(os.path.join(HERE, FONTS[font]), size, layout_engine=ImageFont.Layout.RAQM)
    lines = s.split("\n"); d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    bbs = [d0.textbbox((0, 0), l, font=f) for l in lines]; lh = int(size * 1.45)
    tw = max(b[2] - b[0] for b in bbs); th = lh * len(lines)
    pad = int(size * 0.9) if box else int(size * 0.5)
    im = Image.new("RGBA", (tw + 2 * pad, th + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if not box and font != "en":
        from PIL import ImageFilter
        pl = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(pl).rounded_rectangle([pad // 3, pad // 3, im.width - pad // 3, im.height - pad // 3], radius=pad, fill=(8, 5, 3, 150))
        im = Image.alpha_composite(im, pl.filter(ImageFilter.GaussianBlur(pad / 3))); d = ImageDraw.Draw(im)
    if box:
        d.rounded_rectangle([4, 4, im.width - 5, im.height - 5], radius=int(size * 0.35), fill=(18, 10, 6, 190), outline=box + (235,), width=max(2, size // 14))
    for k, (l, b) in enumerate(zip(lines, bbs)):
        x = pad + (tw - (b[2] - b[0])) // 2 - b[0]; y = pad + k * lh + (lh - size) // 2 - int(size * 0.1)
        if shadow and not box:
            sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x, y + 3), l, font=f, fill=(0, 0, 0, 230))
            from PIL import ImageFilter
            im = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(size / 9)), im); d = ImageDraw.Draw(im)
        d.text((x, y), l, font=f, fill=color + (255,))
    a = np.array(im).astype(np.float32) / 255
    out = (cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2BGR) * a[..., 3:], a[..., 3:])
    _txt[key] = out; return out

YS, XS = np.mgrid[0:H, 0:W].astype(np.float32)
def _gauss_tile(r):
    y, x = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32); return np.exp(-(x * x + y * y) / (2 * (r / 2.5) ** 2))[..., None]
DOT = {r: _gauss_tile(r) for r in (3, 5, 8, 12, 18, 30)}
rngg = np.random.default_rng(3)
GRAIN = (rngg.standard_normal((512, 512, 1)).astype(np.float32) * 0.022)
_fog = cv2.resize(cv2.GaussianBlur(rngg.random((90, 160)).astype(np.float32), (0, 0), 5), (W * 2, H))
FOG = ((_fog - _fog.min()) / (_fog.max() - _fog.min()))[..., None]
_ink = cv2.GaussianBlur(rngg.random((54, 96)).astype(np.float32), (0, 0), 3)
_ink = cv2.resize(_ink, (W, H)) + 0.25 * cv2.resize(cv2.GaussianBlur(rngg.random((216, 384)).astype(np.float32), (0, 0), 2), (W, H))
INK = ((_ink - _ink.min()) / (_ink.max() - _ink.min()))
VIG = np.clip(1 - 0.55 * (((XS - W / 2) / (W * 0.62)) ** 2 + ((YS - H / 2) / (H * 0.62)) ** 2), 0, 1)[..., None]

def blit_add(canvas, x, y, tile, col, a):
    r = tile.shape[0] // 2; x, y = int(x), int(y)
    x0, y0, x1, y1 = max(0, x - r), max(0, y - r), min(W, x + r + 1), min(H, y + r + 1)
    if x0 >= x1 or y0 >= y1: return
    canvas[y0:y1, x0:x1] += tile[y0 - (y - r):y1 - (y - r), x0 - (x - r):x1 - (x - r)] * np.array(col, np.float32) * a

def comp(canvas, pm, a, x, y, alpha=1.0, add=None, sub=False):
    """Composite premultiplied image with top-left at (x,y). sub=True shifts by the fractional part (smooth motion)."""
    if sub:
        fx, fy = x - math.floor(x), y - math.floor(y)
        if fx > 0.01 or fy > 0.01:
            Mt = np.float32([[1, 0, fx], [0, 1, fy]]); sz = (pm.shape[1] + 1, pm.shape[0] + 1)
            pm = cv2.warpAffine(pm, Mt, sz, flags=cv2.INTER_LINEAR); a = cv2.warpAffine(a, Mt, sz, flags=cv2.INTER_LINEAR)
            if a.ndim == 2: a = a[..., None]
            if pm.ndim == 2: pm = pm[..., None]
        x, y = math.floor(x), math.floor(y)
    h, w = a.shape[:2]; x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x0 >= x1 or y0 >= y1: return
    sp, sa = pm[y0 - y:y1 - y, x0 - x:x1 - x], a[y0 - y:y1 - y, x0 - x:x1 - x]
    reg = canvas[y0:y1, x0:x1]
    if add is not None: reg += sp * alpha * add
    else: reg *= 1 - sa * alpha; reg += sp * alpha

# ------------------------------------------------------------------ camera
def cam_at(shot, p):
    c = shot.get("cam", {}); e = ease(p)
    z = lerp(c.get("z0", 1.0), c.get("z1", 1.06), e)
    px = lerp(c.get("x0", 0), c.get("x1", 0), e); py = lerp(c.get("y0", 0), c.get("y1", 0), e)
    return z, px, py, c.get("par", 1.0)

def layer_w(d, par):  # how strongly a point at depth d (1 = near) follows zoom and pan
    return 0.55 + 0.7 * d * par, 0.35 + 1.1 * d * par

def world_to_screen(x, y, d, z, px, py, par):
    wz, wp = layer_w(d, par); zf = 1 + (z - 1) * wz
    return W / 2 + (x - W / 2 + px * wp) * zf, H / 2 + (y - H / 2 + py * wp) * zf, zf

def render_bg(shot, z, px, py, par, t, shake):
    im, d = bg(shot["bg"])
    wz, wp = layer_w(d, par); zf = 1 + (z - 1) * wz
    mx = BW / 2 + (XS - W / 2) / zf - px * wp + shake[0]
    my = BH / 2 + (YS - H / 2) / zf - py * wp + shake[1]
    out = cv2.remap(im, (mx * BS).astype(np.float32), (my * BS).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32) / 255
    g = shot.get("grade")
    if g: out *= np.array(g[::-1], np.float32)  # grade given as RGB
    return out

# ------------------------------------------------------------------ characters
def draw_sprite(c, s, p, t, cam):
    z, px, py, par = cam
    fi, fo = s.get("fi"), s.get("fo")
    al = s.get("a", 1.0)
    if fi: al *= smooth(fi[0], fi[1], p)
    if fo: al *= 1 - smooth(fo[0], fo[1], p)
    if al <= 0.003: return
    pm, a, glow = sprite(s["n"])
    mp = ease(p) if s.get("ease", True) else min(1, max(0, p))
    x = lerp(s["x"], s.get("x1", s["x"]), mp) * W; y = lerp(s["y"], s.get("y1", s["y"]), mp) * H
    h = lerp(s["h"], s.get("h1", s["h"]), mp) * H
    anim = s.get("anim", "breathe"); rot = lerp(s.get("rot", 0), s.get("rot1", s.get("rot", 0)), mp)
    ph = s.get("x", 0) * 7
    sy = 1.0
    if anim == "breathe": sy = 1 + 0.006 * math.sin(t * 2 * math.pi / 3.6 + ph); rot += 0.35 * math.sin(t * 0.9 + ph)
    elif anim == "float": y -= 10 * math.sin(t * 1.3 + ph); rot += 0.8 * math.sin(t * 0.7 + ph)
    elif anim == "walk": y -= abs(math.sin(t * math.pi * 1.9)) * h * 0.012; rot += 1.2 * math.sin(t * math.pi * 1.9)
    elif anim == "run": y -= abs(math.sin(t * math.pi * 3.2)) * h * 0.03; rot += 2.0 * math.sin(t * math.pi * 3.2)
    X, Y, zf = world_to_screen(x, y, s.get("d", 0.85), z, px, py, par)
    th = max(4, int(h * zf * sy)); tw = max(4, int(a.shape[1] * th / a.shape[0] / sy))
    if th > 2.6 * H: return
    interp = cv2.INTER_AREA if th < a.shape[0] else cv2.INTER_LINEAR
    spm, sa, sg = cv2.resize(pm, (tw, th), interpolation=interp), cv2.resize(a, (tw, th), interpolation=interp)[..., None], None
    if s.get("flip"): spm, sa = spm[:, ::-1], sa[:, ::-1]
    tint = np.array(s.get("tint", (1, 1, 1))[::-1], np.float32)
    spm = spm * tint
    if s.get("dark"): spm = spm * 0 + np.array(s["dark"][::-1], np.float32) * sa  # silhouette
    ox, oy = X - tw / 2, Y - th
    if rot:
        Mx = cv2.getRotationMatrix2D((tw / 2, th), rot, 1.0); pad = int(th * 0.35)
        Mx[:, 2] += pad
        spm = cv2.warpAffine(spm, Mx, (tw + 2 * pad, th + 2 * pad)); sa = cv2.warpAffine(sa, Mx, (tw + 2 * pad, th + 2 * pad))[..., None]
        ox -= pad; oy -= pad
    if s.get("shadow", not s.get("glow_only")) and anim not in ("float",) and not s.get("dark"):
        sw, shh = int(tw * 0.75), max(6, int(th * 0.05))
        e = np.zeros((shh * 2, sw), np.float32); cv2.ellipse(e, (sw // 2, shh), (sw // 2 - 2, shh // 2), 0, 0, 360, 1, -1)
        e = cv2.GaussianBlur(e, (0, 0), shh / 2.5)[..., None] * 0.45 * al
        comp(c, np.zeros((shh * 2, sw, 3), np.float32), e, X - sw / 2, Y - shh)
    comp(c, spm, sa, ox, oy, al, sub=True)
    gl = s.get("glow", 0)
    if gl:
        g = cv2.resize(glow, (tw, th)) if not rot else cv2.GaussianBlur(spm, (0, 0), max(4, th / 40))
        if s.get("flip") and not rot: g = g[:, ::-1]
        gc = s.get("glowcol")
        if gc: g = g.mean(2, keepdims=True) * np.array(gc[::-1], np.float32)
        comp(c, g, np.ones(g.shape[:2] + (1,), np.float32), ox, oy, gl * al * 0.7, add=1.0, sub=True)

# ------------------------------------------------------------------ effects
def fx(c, e, p, t, cam, T):
    k = e[0]; o = e[1] if len(e) > 1 else {}
    on = 1.0
    if "t" in o: on = smooth(o["t"][0], o["t"][0] + o.get("ramp", 0.04), p) * (1 - smooth(o["t"][1] - o.get("ramp", 0.04), o["t"][1], p))
    if on <= 0: return
    z, px, py, par = cam
    r = np.random.default_rng(o.get("seed", 7))
    if k == "embers":
        n = o.get("n", 60); cx, cy, sw = o.get("x", 0.5) * W, o.get("y", 0.8) * H, o.get("w", 0.35) * W
        base = r.random(n); xs = r.uniform(-1, 1, n); sp = r.uniform(60, 180, n); wob = r.uniform(0, 6.3, n); sz = r.choice([3, 3, 5, 5, 8], n)
        col = o.get("col", (1.0, 0.55, 0.15))
        for i in range(n):
            life = (T * sp[i] / H * 1.2 + base[i]) % 1
            x = cx + xs[i] * sw * (0.4 + life) + 18 * math.sin(T * 1.7 + wob[i]); y = cy - life * H * o.get("hgt", 0.9)
            blit_add(c, x, y, DOT[sz[i]], col[::-1], on * (1 - life) * 1.3)
    elif k == "fireflies":
        n = o.get("n", 35); fxs, fys = r.uniform(0, W, n), r.uniform(o.get("y0", 0.35) * H, o.get("y1", 0.9) * H, n); ph = r.uniform(0, 30, n)
        for i in range(n):
            x = fxs[i] + 60 * noise1(T * 0.2 + ph[i], 1); y = fys[i] + 40 * noise1(T * 0.25 + ph[i], 2)
            blink = max(0, math.sin(T * 1.4 + ph[i])) ** 2
            blit_add(c, x, y, DOT[8], (0.45, 1.0, 0.85), on * blink * 0.9)
            blit_add(c, x, y, DOT[3], (0.8, 1.0, 1.0), on * blink)
    elif k == "motes":
        n = o.get("n", 40); mxs, mys = r.uniform(0, W, n), r.uniform(0, H, n); ph = r.uniform(0, 30, n)
        col = o.get("col", (1.0, 0.85, 0.55))
        for i in range(n):
            x = (mxs[i] + T * 8 + 30 * noise1(T * 0.1 + ph[i], 3)) % W; y = (mys[i] - T * 5 + 20 * noise1(T * 0.13 + ph[i], 4)) % H
            blit_add(c, x, y, DOT[3], col[::-1], on * 0.35 * (0.5 + 0.5 * math.sin(T + ph[i])))
    elif k == "petals":
        n = o.get("n", 30); pxs = r.uniform(0, W, n); sp = r.uniform(40, 90, n); ph = r.uniform(0, 30, n); base = r.random(n)
        for i in range(n):
            y = ((T * sp[i] / H + base[i]) % 1) * (H + 80) - 40; x = pxs[i] + 80 * math.sin(T * 0.6 + ph[i])
            blit_add(c, x, y, DOT[5], (0.75, 0.6, 1.0), on * 0.8)
    elif k == "fog":
        col = np.array(o.get("col", (0.6, 0.65, 0.75))[::-1], np.float32)
        off = int((T * o.get("speed", 14)) % W)
        f = FOG[:, off:off + W]; hmask = np.clip((YS[..., None] / H - o.get("top", 0.45)) / 0.4, 0, 1)
        a = f * hmask * o.get("amt", 0.35) * on
        c *= 1 - a; c += col * a
    elif k == "glow":  # flickering light source, positioned in the world
        X, Y, zf = world_to_screen(o["x"] * W, o["y"] * H, o.get("d", 0.7), z, px, py, par)
        fl = 1 + o.get("flick", 0.25) * noise1(T * 6, 5) + 0.1 * noise1(T * 17, 6)
        rad = o.get("r", 0.25) * W * zf
        g = np.exp(-(((XS - X) ** 2 + ((YS - Y) * 1.15) ** 2) / (2 * (rad / 2) ** 2)))[..., None]
        c += g * np.array(o.get("col", (1.0, 0.55, 0.2))[::-1], np.float32) * o.get("amt", 0.35) * fl * on
    elif k == "flash":
        a = o.get("amt", 0.8) * math.exp(-max(0, (p - o["at"])) * o.get("decay", 12)) * (p >= o["at"])
        c += np.array(o.get("col", (1, 0.9, 0.7))[::-1], np.float32) * a
    elif k == "arrow":
        t0, t1 = o["at"]; q = (p - t0) / (t1 - t0)
        if 0 <= q <= 1.15:
            x0, y0, x1, y1 = o["p"]; qq = min(q, 1)
            hx, hy = lerp(x0, x1, qq) * W, lerp(y0, y1, qq) * H; tx, ty = lerp(x0, x1, max(0, qq - 0.18)) * W, lerp(y0, y1, max(0, qq - 0.18)) * H
            layer = np.zeros((H, W), np.float32); cv2.line(layer, (int(tx), int(ty)), (int(hx), int(hy)), 1.0, 6, cv2.LINE_AA)
            layer = cv2.GaussianBlur(layer, (0, 0), 5) * 2.5 + layer
            c += layer[..., None] * np.array(o.get("col", (1.0, 0.85, 0.4))[::-1], np.float32) * (1 - max(0, q - 1) / 0.15)
    elif k == "line":  # glowing line drawn over time (Lakshman rekha, blade of grass)
        pts = np.array(o["pts"], np.float32) * [W, H]; q = smooth(o["at"][0], o["at"][1], p)
        n = max(2, int(len(pts) * q + 1)); layer = np.zeros((H, W), np.float32)
        cv2.polylines(layer, [pts[:n].astype(np.int32)], False, 1.0, o.get("w", 4), cv2.LINE_AA)
        layer = cv2.GaussianBlur(layer, (0, 0), 7) * 2 + layer
        c += layer[..., None] * np.array(o.get("col", (1.0, 0.8, 0.3))[::-1], np.float32) * on * (0.85 + 0.15 * math.sin(T * 5))
    elif k == "ash":  # particles drifting up-right from a moving point
        n = o.get("n", 70); base = r.random(n); dx = r.uniform(-0.3, 1, n); sp = r.uniform(0.5, 1.5, n)
        cx, cy = lerp(o["x"], o.get("x1", o["x"]), ease(p)) * W, o["y"] * H
        for i in range(n):
            life = (T * 0.35 * sp[i] + base[i]) % 1
            x = cx + dx[i] * life * 260 + r.uniform(-60, 60); y = cy - life * 380 * sp[i] + r.uniform(-120, 40)
            blit_add(c, x, y, DOT[5], o.get("col", (0.75, 0.85, 1.0))[::-1], on * (1 - life) * 0.8)
    elif k == "grade":
        c *= np.array(o["col"][::-1], np.float32)
    elif k == "rays":
        X, Y = o.get("x", 0.5) * W, o.get("y", -0.1) * H
        ang = np.arctan2(YS - Y, XS - X); rr = np.hypot(XS - X, YS - Y)
        v = (0.5 + 0.5 * np.sin(ang * o.get("k", 24) + T * 0.3)) ** 6 * np.exp(-rr / (H * 0.9))
        c += v[..., None] * np.array(o.get("col", (1, 0.85, 0.5))[::-1], np.float32) * o.get("amt", 0.15) * on

def draw_text(c, tx, p, T):
    s, x, y = tx["s"], tx.get("x", 0.5), tx.get("y", 0.15)
    t0, t1 = tx.get("t", (0.05, 0.95))
    a = smooth(t0, t0 + 0.04, p) * (1 - smooth(t1 - 0.04, t1, p))
    if a <= 0: return
    pm, al = text_img(s, int(tx.get("size", 56) * (1.3 if tx.get("font", "hi") != "en" else 1.15)), tx.get("col", (245, 215, 140)), tx.get("font", "hi"), True, tx.get("box"))
    yy = y * H - pm.shape[0] / 2 + (1 - ease(smooth(t0, t0 + 0.05, p))) * 18
    comp(c, pm, al, x * W - pm.shape[1] / 2, yy, a)

# ------------------------------------------------------------------ frame assembly
def shot_frame(scene, si, t, T):
    sc = SCENES[scene]; dur = DUR[scene]; shot = sc["shots"][si]
    a, b = shot["span"]; p = (t / dur - a) / (b - a)
    cam = cam_at(shot, p)
    sh = (0, 0)
    if shot.get("shake"):
        amp = shot["shake"] * (1 if "shake_at" not in shot else smooth(shot["shake_at"][0], shot["shake_at"][0] + 0.03, p) * (1 - smooth(shot["shake_at"][1] - 0.05, shot["shake_at"][1], p)))
        sh = (amp * noise1(T * 9, 11), amp * noise1(T * 8, 12))
    c = render_bg(shot, *cam, t, sh)
    for e in shot.get("fx_back", []): fx(c, e, p, t, cam, T)
    for s in shot.get("sprites", []): draw_sprite(c, s, p, t, cam)
    for e in shot.get("fx", []): fx(c, e, p, t, cam, T)
    return c

_clipcache = {}
def clip_frame(name, ct):
    d = os.path.join(HERE, "clips_proc", name)
    if name not in _clipcache: _clipcache[name] = sorted(glob.glob(d + "/*.jpg"))
    fs = _clipcache[name]; x = min(max(ct * 24, 0), len(fs) - 1.001); i = int(x); f = x - i
    a = cv2.imread(fs[i]).astype(np.float32) / 255
    if f > 0.05 and i + 1 < len(fs): a = a * (1 - f) + cv2.imread(fs[i + 1]).astype(np.float32) / 255 * f
    return a

def scene_frame(scene, t, T):
    sc = SCENES[scene]; dur = DUR[scene]; f = t / dur; shots = sc["shots"]
    i = max([k for k, s in enumerate(shots) if s["span"][0] <= f] or [0])
    c = shot_frame(scene, i, t, T)
    if i > 0:  # crossfade from previous shot
        w = (t - shots[i]["span"][0] * dur) / XF
        if w < 1: c = c * ease(w) + shot_frame(scene, i - 1, t, T) * (1 - ease(w))
    for cl in CLIPS.get(scene, []):  # (clip, t0, t1, clip_in, speed) in scene seconds
        name, t0, t1, cin, spd = cl
        if t0 - 0.5 <= t <= t1 + 0.5:
            w = min(1.0, (t - (t0 - 0.5)) / 0.5 if t0 > 0.05 else 1.0, ((t1 + 0.5) - t) / 0.5)
            if w > 0:
                v = clip_frame(name, cin + (min(max(t, t0), t1) - t0) * spd)
                for e in sc.get("clip_fx", []): fx(v, e, f, t, (1.0, 0, 0, 1.0), T)
                c = v * ease(w) + c * (1 - ease(w))
    if not NO_TEXT:
        for tx in sc.get("texts", []): draw_text(c, tx, f, T)
    return c

def frame(T):
    i = max(k for k, s in enumerate(ORDER) if START[s] <= T + 1e-6) if T > 0 else 0
    scene = ORDER[i]; t = T - START[scene]
    c = scene_frame(scene, t, T)
    if i > 0 and t < TR and (not SHORT or ORDER[i - 1] in SHORT):  # ink-bleed from previous scene
        prev = ORDER[i - 1]; cp = scene_frame(prev, DUR[prev] + t, T)
        q = ease(t / TR); m = np.clip((q * 1.25 - INK) / 0.12, 0, 1)
        edge = np.clip(1 - np.abs(q * 1.25 - INK - 0.06) / 0.06, 0, 1) * (1 - q)
        c = c * m[..., None] + cp * (1 - m[..., None]); c *= 1 - 0.6 * edge[..., None]
    c *= VIG * 0.35 + 0.65
    f = int(T * FPS)
    g = np.tile(np.roll(GRAIN, (f * 73) % 512, axis=(0)), (3, 4, 1))[:H, :W]; c += g
    if not SHORT:
        fade = min(smooth(0, 1.0, T), 1 - smooth(TOTAL - 1.5, TOTAL, T)); c *= fade
    return (np.clip(c, 0, 1) * 255).astype(np.uint8)

def shot_times():
    out = []
    for s in ORDER:
        for k, sh in enumerate(SCENES[s]["shots"]):
            a, b = sh["span"]; out.append((f"{s}#{k}", START[s] + DUR[s] * (a + (b - a) * 0.6)))
    return out

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "stills":
        os.makedirs(os.path.join(HERE, "stills"), exist_ok=True)
        for T in map(float, sys.argv[2].split(",")):
            cv2.imwrite(os.path.join(HERE, "stills", f"t{T:07.2f}.jpg"), frame(T), [cv2.IMWRITE_JPEG_QUALITY, 88])
    elif mode == "sheet":
        from concurrent.futures import ProcessPoolExecutor
        st = shot_times(); only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
        if only: st = [x for x in st if x[0].split("#")[0] in only]
        with ProcessPoolExecutor(8) as ex: ims = list(ex.map(frame, [t for _, t in st]))
        tw, th, cols = 480, 270, 4; rows = (len(ims) + cols - 1) // cols
        sheet = np.zeros((rows * th, cols * tw, 3), np.uint8)
        for k, ((nm, t), im) in enumerate(zip(st, ims)):
            x, y = (k % cols) * tw, (k // cols) * th; sheet[y:y + th, x:x + tw] = cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)
            cv2.rectangle(sheet, (x, y), (x + 230, y + 22), (0, 0, 0), -1); cv2.putText(sheet, f"{nm} {t:.0f}s", (x + 4, y + 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
        cv2.imwrite(os.path.join(HERE, sys.argv[3] if len(sys.argv) > 3 else "shot_sheet.jpg"), sheet, [cv2.IMWRITE_JPEG_QUALITY, 85])
    elif mode == "frames":
        from concurrent.futures import ProcessPoolExecutor
        workers = int(sys.argv[2]) if len(sys.argv) > 2 else 8
        out = os.path.join(HERE, ".frames"); os.makedirs(out, exist_ok=True)
        N = int(math.ceil(TOTAL * FPS)); todo = [f for f in range(N) if not os.path.exists(os.path.join(out, f"f{f:06d}.jpg"))]
        def job(chunk):
            for f in chunk:
                cv2.imwrite(os.path.join(out, f"f{f:06d}.jpg"), frame(f / FPS), [cv2.IMWRITE_JPEG_QUALITY, 93])
            return len(chunk)
        chunks = [todo[i:i + 60] for i in range(0, len(todo), 60)]
        import time; t0 = time.time(); done = 0
        with ProcessPoolExecutor(workers) as ex:
            for n in ex.map(job, chunks):
                done += n
                if done % 1200 < 60: print(f"{done}/{len(todo)} frames, {(time.time() - t0) / done * 1000:.0f} ms/frame", flush=True)
        print("frames done", N)
    elif mode == "range":  # range OUTDIR a1:b1,a2:b2 [workers]  -> OUTDIR/f%06d.jpg numbered consecutively
        from concurrent.futures import ProcessPoolExecutor
        out = os.path.join(HERE, sys.argv[2]); os.makedirs(out, exist_ok=True)
        ts = []
        for r in sys.argv[3].split(","):
            a, b = map(float, r.split(":")); ts += [a + k / FPS for k in range(int(round((b - a) * FPS)))]
        todo = [(k, t) for k, t in enumerate(ts) if not os.path.exists(os.path.join(out, f"f{k:06d}.jpg"))]
        def job2(ch):
            for k, t in ch: cv2.imwrite(os.path.join(out, f"f{k:06d}.jpg"), frame(t), [cv2.IMWRITE_JPEG_QUALITY, 94])
            return len(ch)
        with ProcessPoolExecutor(int(sys.argv[4]) if len(sys.argv) > 4 else 8) as ex: n = sum(ex.map(job2, [todo[i:i + 40] for i in range(0, len(todo), 40)]))
        print("range done", len(ts), "rendered", n)
