# Remove the Gemini / Google Flow "✦" watermark from still images by reverse alpha blending.
#   python flow_clean.py SRC_DIR DST_DIR [ALPHA.npy]
# ALPHA defaults to ep01-chhaya-sita/v2/wm_alpha.npy (96x96 alpha of the white ✦ mark).
# For each image the mark is located by template matching in the bottom-right corner, its strength is fitted,
# then  clean = (img - 255*a) / (1 - a)  and the thin residual edge is inpainted.
import sys, os, glob
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
def _repo_root(d):  # first parent folder that holds tools/ (works from the skill folder or an episode folder)
    while not os.path.isdir(os.path.join(d, "tools")): d = os.path.dirname(d)
    return d
ROOT = _repo_root(os.path.dirname(os.path.abspath(__file__)))
src, dst = sys.argv[1], sys.argv[2]
A = np.load(sys.argv[3] if len(sys.argv) > 3 else os.path.join(ROOT, "ep01-chhaya-sita/v2/wm_alpha.npy")).astype(np.float32)
h, w = A.shape
hp = lambda g: g - cv2.GaussianBlur(g, (0, 0), 3)
tA = hp(A)

def locate(img):
    H, W = img.shape[:2]
    g = hp(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32))
    # the mark's top-left sits ~176 px from the right and bottom edges at Flow's 1344x756 / 1376x768 sizes
    cx, cy = W - round(176 * W / 1360), H - round(176 * W / 1360)
    y0, x0 = max(0, cy - 12), max(0, cx - 12)
    r = cv2.matchTemplate(g[y0:cy + 12 + h, x0:cx + 12 + w], tA, cv2.TM_CCOEFF_NORMED)
    _, score, _, (x, y) = cv2.minMaxLoc(r)
    return x0 + x, y0 + y, score

def clean(img):
    X, Y, score = locate(img)
    if score < 0.12: return img, score, None   # no mark found
    p = img[Y:Y + h, X:X + w].astype(np.float32); best = None
    for k in np.arange(0.5, 2.01, 0.05):       # fit the strength: least residual star pattern wins
        a = np.clip(A * k, 0, 0.95)[..., None]; r = (p - 255 * a) / (1 - a)
        s = abs(np.corrcoef(hp(r.mean(2)).ravel(), tA.ravel())[0, 1])
        if best is None or s < best[0]: best = (s, k, r)
    a2 = np.clip(A * best[1], 0, 0.95)
    rec = np.clip(best[2], 0, 255).astype(np.uint8)
    edge = cv2.dilate(cv2.morphologyEx((a2 > 0.04).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)), np.ones((2, 2), np.uint8))
    rec = cv2.inpaint(rec, edge * 255, 3, cv2.INPAINT_TELEA)
    out = img.copy(); out[Y:Y + h, X:X + w] = rec
    return out, score, (X, Y, round(float(best[1]), 2))

if __name__ == "__main__":
    os.makedirs(dst, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(src, "*"))):
        im = cv2.imread(f)
        if im is None: continue
        out, score, info = clean(im)
        cv2.imwrite(os.path.join(dst, os.path.splitext(os.path.basename(f))[0] + ".png"), out)
        print(os.path.basename(f), "mark at", info if info else "not found", "score", round(float(score), 2), flush=True)
