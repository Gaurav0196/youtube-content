# Depth maps for the parallax renderer (Depth-Anything-V2-Small, runs offline from tools/hf).
#   python depth.py IMAGES_DIR            reads IMAGES_DIR/clean/bg_*.png -> IMAGES_DIR/depth/<name>.png (uint16, 1 = near)
import os, sys, glob
def _repo_root(d):  # first parent folder that holds tools/ (works from the skill folder or an episode folder)
    while not os.path.isdir(os.path.join(d, "tools")): d = os.path.dirname(d)
    return d
ROOT = _repo_root(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("HF_HOME", os.path.join(ROOT, "tools/hf")); os.environ.setdefault("HF_HUB_OFFLINE", "1")
import numpy as np, cv2, torch
from PIL import Image
from transformers import pipeline

img_dir = sys.argv[1]; out = os.path.join(img_dir, "depth"); os.makedirs(out, exist_ok=True)
pipe = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device=-1)
torch.set_num_threads(8)
for f in sorted(glob.glob(os.path.join(img_dir, "clean", "bg_*.png"))):
    name = os.path.basename(f); dst = os.path.join(out, name)
    if os.path.exists(dst): continue
    im = Image.open(f).convert("RGB")
    d = np.asarray(pipe(im)["predicted_depth"].squeeze().float().numpy(), np.float32)  # larger = nearer
    d = cv2.resize(d, im.size, interpolation=cv2.INTER_CUBIC)
    d = (d - np.percentile(d, 1)) / max(np.percentile(d, 99) - np.percentile(d, 1), 1e-6)
    cv2.imwrite(dst, (np.clip(d, 0, 1) * 65535).astype(np.uint16)); print(name, flush=True)
