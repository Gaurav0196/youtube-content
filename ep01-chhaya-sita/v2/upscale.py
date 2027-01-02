# 2x sharp upscale of the cleaned Flow images: Real-ESRGAN anime 4x, then area-downscale to 2x.
import torch, numpy as np, cv2, glob, os, sys, time
from spandrel import ModelLoader
torch.set_num_threads(8)
m = ModelLoader().load_from_file("/projects/sandbox/youtube-content/tools/esrgan/RealESRGAN_x4plus_anime_6B.pth").model.eval().to(torch.bfloat16)
os.makedirs("clean2x", exist_ok=True)
T, O = 384, 24
def up(im):
    H, W = im.shape[:2]; out = np.zeros((H * 4, W * 4, 3), np.float32); wsum = np.zeros((H * 4, W * 4, 1), np.float32)
    x = torch.from_numpy(im[:, :, ::-1].copy()).permute(2, 0, 1)[None].float() / 255
    for y0 in range(0, H, T - 2 * O):
        for x0 in range(0, W, T - 2 * O):
            ya, xa = max(0, min(y0, H - T)), max(0, min(x0, W - T))
            with torch.no_grad(): y = m(x[:, :, ya:ya + T, xa:xa + T].to(torch.bfloat16)).float().clamp(0, 1)[0].permute(1, 2, 0).numpy()
            w = np.ones((T * 4, T * 4, 1), np.float32); r = np.linspace(0, 1, O * 4)
            w[:O * 4] *= r[:, None, None] if ya > 0 else 1; w[-O * 4:] *= r[::-1][:, None, None] if ya + T < H else 1
            w[:, :O * 4] *= r[None, :, None] if xa > 0 else 1; w[:, -O * 4:] *= r[::-1][None, :, None] if xa + T < W else 1
            out[ya * 4:(ya + T) * 4, xa * 4:(xa + T) * 4] += y * w; wsum[ya * 4:(ya + T) * 4, xa * 4:(xa + T) * 4] += w
            if x0 + T >= W: break
        if y0 + T >= H: break
    out = (out / np.maximum(wsum, 1e-6))[:, :, ::-1]
    return cv2.resize((out * 255).clip(0, 255).astype(np.uint8), (W * 2, H * 2), interpolation=cv2.INTER_AREA)
t0 = time.time(); fs = sorted(glob.glob("clean/*.png")); todo = [f for f in fs if not os.path.exists("clean2x/" + os.path.basename(f))]
for i, f in enumerate(todo):
    if time.time() - t0 > float(sys.argv[1]) * 60: print("time limit"); break
    cv2.imwrite("clean2x/" + os.path.basename(f), up(cv2.imread(f)))
    if i % 8 == 0: print(i + 1, "/", len(todo), round(time.time() - t0), "s", flush=True)
print("done", len(os.listdir("clean2x")), "of", len(fs))
