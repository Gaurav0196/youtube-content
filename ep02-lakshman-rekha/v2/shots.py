# Episode shot list. Times are fractions of the scene (scene lengths come from the narration).
# sprite: n=name, x/y = feet position (fraction of frame), h = height (fraction of frame height), d = depth (1 near),
#         x1/y1/h1 = end values, fi/fo = fade in/out (fraction of the shot), anim, flip, tint, glow, glowcol, rot
NIGHT, DUSK, RED, FIRE, COLD, DAY = (0.62, 0.7, 0.95), (1.0, 0.8, 0.66), (1.0, 0.66, 0.55), (1.0, 0.85, 0.7), (0.8, 0.86, 1.0), (1.0, 0.98, 0.94)
GOLD, BLUE, WHITE = (245, 210, 130), (200, 225, 250), (240, 236, 228)

def cam(z0=1.0, z1=1.08, x0=0, x1=0, y0=0, y1=0, par=1.0): return dict(z0=z0, z1=z1, x0=x0, x1=x1, y0=y0, y1=y1, par=par)
def S(n, x, y, h, **k): return dict(n=n, x=x, y=y, h=h, **k)
def T(s, t, x=0.5, y=0.13, size=58, col=GOLD, **k): return dict(s=s, t=t, x=x, y=y, size=size, col=col, **k)
def stamp(s, t, x=0.77, y=0.12, size=40): return dict(s=s, t=t, x=x, y=y, size=size, col=GOLD, font="sans", box=(200, 150, 70))
def fire_glow(x, y, r=0.3, amt=0.3): return ("glow", dict(x=x, y=y, r=r, amt=amt, col=(1.0, 0.5, 0.15), flick=0.3))
def embers(x, y, w=0.2, n=60, **k): return ("embers", dict(x=x, y=y, w=w, n=n, **k))
def ten_heads(x, y, h, t, a=0.5):  # Ravana's ten-headed shadow: one silhouette fanned out
    return [S("pose_ravana_reaching", x, y, h, rot=r, dark=(0.04, 0.01, 0.02), a=a * (1 if r == 0 else 0.55), fi=t, shadow=False, anim="none", d=0.5)
            for r in (-15, 15, -8, 8, 0)]

SCENES = {
    # "scene_id": {"shots": [dict(span=(0, 1), bg="bg_name", cam=cam(1.0, 1.08), sprites=[...], fx=[...])], "texts": [...]},
}

CLIPS = {
    # "scene_id": [("clipNN_name", t0, t1, clip_in, speed)],   # seconds within the scene
}
