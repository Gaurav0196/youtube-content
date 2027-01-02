# Cut characters out of the (2x upscaled) Flow images into RGBA sprites.
import numpy as np, os, cv2, glob, json
from PIL import Image
os.environ["U2NET_HOME"] = "/projects/sandbox/youtube-content/tools/u2net"
from rembg import remove, new_session
S = new_session("isnet-general-use")
SRC = "clean2x"; os.makedirs("sprites", exist_ok=True)
GHOST = {"pose_shadow_dissolving", "pose_shadow_meditating", "char_shadow_sita_B"}
GLOW = {"pose_agni_rising", "pose_sita_golden_radiant", "pose_sita_golden_meditating", "pose_draupadi_rising", "prop_deer_leaping", "prop_deer_standing", "prop_vimana"}
names = [os.path.basename(f)[:-4] for f in glob.glob(SRC + "/*.png")]
names = [n for n in names if n.startswith(("pose_", "prop_")) or n in ("char_sita_B", "char_ram_B", "char_shadow_sita_B")]
def mask(im):
    small = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    m = np.array(remove(small, session=S, only_mask=True, post_process_mask=True)).astype(np.float32) / 255
    return cv2.resize(m, im.size, interpolation=cv2.INTER_LINEAR)
for n in sorted(names):
    im = Image.open(f"{SRC}/{n}.png").convert("RGB"); rgb = np.array(im).astype(np.float32) / 255; lum = rgb.max(2); H = lum.shape[0]
    b = np.concatenate([lum[:80].ravel(), lum[-80:].ravel(), lum[:, :80].ravel(), lum[:, -80:].ravel()])
    if n in GHOST or n in GLOW:
        th = min(np.percentile(b, 98) + 0.04, 0.3); a = np.clip((lum - th) / 0.45, 0, 1) ** 1.1
        if n in GLOW:
            m = mask(im); keep = lum > (0.3 if n.startswith("prop_deer") or n == "pose_agni_rising" else 0.22)
            if n.startswith("pose_sita") or n == "pose_draupadi_rising":
                ys, xs = np.where(m > 0.5); top = ys.min(); hb = int(top + (ys.max() - top) * (0.55 if ("radiant" in n or "draupadi" in n) else 0.5))
                keep |= (np.arange(H)[:, None] < hb)
            mm = cv2.morphologyEx((m * keep > 0.5).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)).astype(np.float32) * m
            a = np.maximum(a, cv2.GaussianBlur(mm, (0, 0), 1.2))
        bgc = np.median(rgb[:80].reshape(-1, 3), 0)
        col = np.clip((rgb - bgc * (1 - a[..., None])) / np.maximum(a[..., None], 1e-3), 0, 1)
    else:
        a = mask(im); col = rgb
        # decontaminate the grey fringe: pull edge colours away from the background grey
        bgc = np.median(rgb[:80].reshape(-1, 3), 0); e = (a > 0.02) & (a < 0.98)
        col[e] = np.clip((rgb[e] - bgc * (1 - a[e, None])) / np.maximum(a[e, None], 0.15), 0, 1)
    a[-4:] = 0; a[:, :4] = 0; a[:, -4:] = 0
    ys, xs = np.where(a > 0.05); o = np.dstack([col, a])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    Image.fromarray((o * 255).astype(np.uint8)).save(f"sprites/{n}.png"); print(n, o.shape[:2], flush=True)
