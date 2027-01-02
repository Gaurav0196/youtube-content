# Veo clips -> watermark removed, 1920x1080 sharpened JPG frames in clips_proc/<name>/
import numpy as np, cv2, glob, os, json
from concurrent.futures import ProcessPoolExecutor
x0, y0 = [int(v) for v in np.load("/projects/sandbox/youtube-content/tools/veo_wm_alpha.npy")]; A = np.load("veo_wm_alpha.npy"); h, w = A.shape
hp = lambda g: g - cv2.GaussianBlur(g, (0, 0), 6)
inner = A > 0.12; ring = (cv2.dilate((A > 0.02).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0) & (A < 0.02)
def read(f):
    cap = cv2.VideoCapture(f); fr = []
    while True:
        ok, x = cap.read()
        if not ok: break
        fr.append(x)
    return fr
def job(f):
    name = os.path.basename(f)[:-4]; fr = read(f)
    # locate: the watermark is static, so average the high-pass over time and match the template around the usual spot
    acc = np.mean([hp(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY).astype(np.float32)) for x in fr[::6]], 0)
    best = None
    for dx in range(-6, 7):
        for dy in range(-6, 7):
            s = float((acc[y0 + dy:y0 + dy + h, x0 + dx:x0 + dx + w] * hp(A)).sum())
            if best is None or s > best[0]: best = (s, dx, dy)
    X, Y = x0 + best[1], y0 + best[2]
    hq = lambda g: (g - cv2.GaussianBlur(g, (0, 0), 4)).astype(np.float32); th = hq(A.astype(np.float32)).ravel()
    P = [x[Y:Y + h, X:X + w].astype(np.float32) for x in fr[::8]]; bk = None
    for k in np.arange(0.6, 2.6, 0.1):
        for c in (150, 180, 200, 220, 240, 255):
            aa = np.clip(A * k, 0, .95)[..., None]; sc = 0
            for p in P: sc += abs(np.corrcoef(hq(((p - c * aa) / (1 - aa)).mean(2)).ravel(), th)[0, 1])
            if bk is None or sc < bk[0]: bk = (sc, k, c)
    A2 = np.clip(A * bk[1], 0, .95); aa = A2[..., None]; C = bk[2]
    edge = (cv2.dilate(cv2.morphologyEx((A2 > 0.05).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)), np.ones((3, 3), np.uint8)) > 0).astype(np.uint8) * 255
    out = f"clips_proc/{name}"; os.makedirs(out, exist_ok=True)
    cmask = (cv2.dilate((A2 > 0.02).astype(np.uint8), np.ones((5, 5), np.uint8)) * 255)
    cw = cv2.GaussianBlur((cmask > 0).astype(np.float32), (0, 0), 1.5)[..., None]
    ks = []
    for x in fr:
        p = x[Y:Y + h, X:X + w].astype(np.float32); bb = None
        for k in np.arange(max(0.4, bk[1] - 0.8), bk[1] + 0.81, 0.05):
            a3 = np.clip(A * k, 0, .95)[..., None]
            sc = abs(np.corrcoef(hq(((p - C * a3) / (1 - a3)).mean(2)).ravel(), th)[0, 1])
            if bb is None or sc < bb[0]: bb = (sc, k)
        ks.append(bb[1])
    ks = np.convolve(np.pad(ks, 6, mode="edge"), np.ones(13) / 13, "valid")
    for i, x in enumerate(fr):
        aa = np.clip(A * ks[i], 0, .95)[..., None]
        p = x[Y:Y + h, X:X + w].astype(np.float32)
        rec = cv2.inpaint(np.clip((p - C * aa) / (1 - aa), 0, 255).astype(np.uint8), edge, 3, cv2.INPAINT_TELEA)
        fill = cv2.inpaint(x[Y:Y + h, X:X + w], cmask, 5, cv2.INPAINT_TELEA)
        lr, lf = cv2.cvtColor(rec, cv2.COLOR_BGR2LAB), cv2.cvtColor(fill, cv2.COLOR_BGR2LAB)
        lr[..., 1:] = (lr[..., 1:] * (1 - cw) + lf[..., 1:] * cw).astype(np.uint8)
        x = x.copy(); x[Y:Y + h, X:X + w] = cv2.cvtColor(lr, cv2.COLOR_LAB2BGR)
        u = cv2.resize(x, (1920, 1080), interpolation=cv2.INTER_LANCZOS4)
        u = cv2.addWeighted(u, 1.45, cv2.GaussianBlur(u, (0, 0), 1.4), -0.45, 0)
        cv2.imwrite(f"{out}/f{i:04d}.jpg", u, [cv2.IMWRITE_JPEG_QUALITY, 94])
    return name, len(fr), (best[1], best[2]), (round(float(bk[1]), 2), int(C))
if __name__ == "__main__":
    cv2.setNumThreads(1)
    with ProcessPoolExecutor(7) as ex:
        info = {n: dict(frames=c, shift=s, k=k) for n, c, s, k in ex.map(job, sorted(glob.glob("clips/*.mp4")))}
    json.dump(info, open("clips_proc/info.json", "w"), indent=1); print(json.dumps(info))
