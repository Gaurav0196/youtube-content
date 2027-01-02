// The Inked Archive — 2.5D parallax ink renderer (canvas 2D, deterministic per frame)
(function () {
  const [W, H] = window.IA_SIZE || [1920, 1080], TAU = Math.PI * 2; // set window.IA_SIZE = [1080, 1920] for vertical Shorts
  const IA = (window.IA = { W, H, TAU, FPS: 30 });

  // ---------- math ----------
  IA.rng = (seed) => {
    let a = seed >>> 0;
    return () => {
      a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  };
  IA.clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  IA.lerp = (a, b, t) => a + (b - a) * t;
  IA.ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  IA.easeOut = (t) => 1 - Math.pow(1 - IA.clamp(t), 3);
  IA.smooth = (a, b, t) => { t = IA.clamp((t - a) / (b - a)); return t * t * (3 - 2 * t); };
  IA.hash = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
  IA.noise = (x) => {
    const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f);
    return IA.lerp(IA.hash(i), IA.hash(i + 1), u) * 2 - 1;
  };
  IA.fbm = (x) => IA.noise(x) * 0.6 + IA.noise(x * 2.1 + 7) * 0.28 + IA.noise(x * 4.3 + 3) * 0.12;

  // ---------- colour ----------
  const hexCache = {};
  IA.hex = (h) => hexCache[h] || (hexCache[h] = [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)));
  IA.mix = (a, b, t) => {
    const A = IA.hex(a), B = IA.hex(b);
    const r = A.map((v, i) => Math.round(v + (B[i] - v) * t));
    return '#' + r.map((v) => v.toString(16).padStart(2, '0')).join('');
  };
  IA.rgba = (h, a) => { const c = IA.hex(h); return `rgba(${c[0]},${c[1]},${c[2]},${a})`; };
  IA.C = {
    INK: '#1a120b', PAPER: '#eadcbf', PAPER2: '#dcc8a0', GOLD: '#d09a35', GOLD2: '#f3cf6a',
    EMBER: '#e2612b', RED: '#a3301f', NIGHT: '#15101a', DUSK: '#4a2a22', SEPIA: '#6b4a2e',
  };

  // ---------- canvases ----------
  const sprites = new Map();
  IA.sprite = (key, w, h, fn) => {
    if (!sprites.has(key)) {
      const cv = document.createElement('canvas');
      cv.width = Math.ceil(w); cv.height = Math.ceil(h);
      fn(cv.getContext('2d'), cv.width, cv.height);
      sprites.set(key, cv);
    }
    return sprites.get(key);
  };
  const mk = () => { const cv = document.createElement('canvas'); cv.width = W; cv.height = H; return cv; };
  const scratch = mk(), bufA = mk(), bufB = mk(), maskC = mk(), tmp = mk();

  // Draw fn onto a scratch layer (same transform) and composite with alpha, so
  // overlapping shapes of a translucent figure don't double up.
  IA.withAlpha = (c, alpha, fn, op) => {
    if (alpha >= 0.999 && !op) { fn(c); return; }
    if (alpha <= 0.001) return;
    const s = scratch.getContext('2d');
    s.setTransform(1, 0, 0, 1, 0, 0); s.clearRect(0, 0, W, H);
    s.setTransform(c.getTransform());
    fn(s);
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0);
    c.globalAlpha = alpha; if (op) c.globalCompositeOperation = op;
    c.drawImage(scratch, 0, 0); c.restore();
  };

  // ---------- paper ----------
  IA.paper = () => IA.sprite('paper', W, H, (c) => {
    const r = IA.rng(11);
    const sm = document.createElement('canvas'); sm.width = 64; sm.height = 36;
    const sc = sm.getContext('2d'); const id = sc.createImageData(64, 36);
    for (let i = 0; i < id.data.length; i += 4) { const v = 225 + r() * 30; id.data[i] = v; id.data[i + 1] = v * 0.985; id.data[i + 2] = v * 0.96; id.data[i + 3] = 255; }
    sc.putImageData(id, 0, 0);
    c.imageSmoothingEnabled = true; c.imageSmoothingQuality = 'high'; c.drawImage(sm, 0, 0, W, H);
    const img = c.getImageData(0, 0, W, H), d = img.data;
    for (let i = 0; i < d.length; i += 4) { const g = (r() - 0.5) * 22; d[i] += g; d[i + 1] += g; d[i + 2] += g; }
    c.putImageData(img, 0, 0);
    c.lineCap = 'round';
    for (let i = 0; i < 900; i++) {
      c.strokeStyle = `rgba(90,60,30,${0.03 + r() * 0.05})`; c.lineWidth = 0.6 + r();
      const x = r() * W, y = r() * H, a = r() * TAU, l = 8 + r() * 40;
      c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + Math.cos(a) * l * 0.5 + r() * 6, y + Math.sin(a) * l * 0.5, x + Math.cos(a) * l, y + Math.sin(a) * l); c.stroke();
    }
    for (let i = 0; i < 14; i++) { // faint stains
      const x = r() * W, y = r() * H, rad = 60 + r() * 220;
      const g = c.createRadialGradient(x, y, rad * 0.6, x, y, rad);
      g.addColorStop(0, 'rgba(150,110,60,0)'); g.addColorStop(0.85, `rgba(150,110,60,${0.04 + r() * 0.05})`); g.addColorStop(1, 'rgba(150,110,60,0)');
      c.fillStyle = g; c.fillRect(x - rad, y - rad, rad * 2, rad * 2);
    }
  });
  IA.grainTile = () => IA.sprite('grain', 256, 256, (c) => {
    const r = IA.rng(5), id = c.createImageData(256, 256);
    for (let i = 0; i < id.data.length; i += 4) { const v = r() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 18; }
    c.putImageData(id, 0, 0);
  });

  // ---------- timeline ----------
  const WPS = 2.3; // narration pace: Hindi words per second (~138 wpm)
  IA.build = (scenes) => {
    let t = 0;
    for (const S of scenes) {
      const words = (S.text || '').trim().split(/\s+/).filter(Boolean).length;
      S.dur = S.dur || Math.max(S.min || 5, words / WPS + (S.pad == null ? 1.2 : S.pad));
      S.start = t; t += S.dur;
      S.layers = (S.layers || []).slice().sort((a, b) => b.z - a.z);
    }
    IA.scenes = scenes; IA.total = t; IA.frames = Math.ceil(t * IA.FPS);
    return t;
  };

  const camAt = (S, t) => {
    if (S.camFn) { const cam = Object.assign({ x: 0, y: 0, z: 1 }, S.camFn(t, S)); if (S.shake) { const a = S.shake(t); cam.x += IA.noise(t * 23) * a; cam.y += IA.noise(t * 19 + 5) * a; } return cam; }
    const k = (typeof S.cam === 'function' ? S.cam(S) : S.cam) || { from: { x: 0, y: 0, z: 1 }, to: { x: 0, y: 0, z: 1 } };
    const p = IA.ease(IA.clamp(t / S.dur));
    const cam = { x: IA.lerp(k.from.x, k.to.x, p), y: IA.lerp(k.from.y, k.to.y, p), z: IA.lerp(k.from.z, k.to.z, p) };
    if (S.shake) { const a = S.shake(t); cam.x += IA.noise(t * 23) * a; cam.y += IA.noise(t * 19 + 5) * a; }
    // gentle handheld drift
    cam.x += IA.noise(t * 0.35 + S.start) * 6; cam.y += IA.noise(t * 0.3 + 9 + S.start) * 4;
    return cam;
  };

  IA.fogFor = (S, z) => IA.mix(S.ink || IA.C.INK, S.fog || IA.C.PAPER, IA.clamp((z - 1) / (z + 2)) * (S.fogAmt == null ? 0.9 : S.fogAmt));

  IA.renderScene = (c, S, t) => {
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0);
    if (S.bg) S.bg(c, t, S); else { c.fillStyle = IA.C.PAPER; c.fillRect(0, 0, W, H); }
    const cam = camAt(S, t);
    for (const L of S.layers) {
      c.save();
      c.translate(W / 2, H / 2);
      const s = 1 + (cam.z - 1) / L.z; c.scale(s, s);
      c.translate(-cam.x / L.z, -cam.y / L.z);
      L.draw(c, t, IA.fogFor(S, L.z), S);
      c.restore();
    }
    // paper texture & vignette
    c.save();
    c.globalCompositeOperation = 'multiply'; c.globalAlpha = S.paperAmt == null ? 1 : S.paperAmt;
    c.drawImage(IA.paper(), 0, 0); c.restore();
    const vg = c.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 1.0);
    vg.addColorStop(0, 'rgba(20,10,5,0)'); vg.addColorStop(1, `rgba(20,10,5,${S.vignette == null ? 0.55 : S.vignette})`);
    c.fillStyle = vg; c.fillRect(0, 0, W, H);
    if (S.overlay) S.overlay(c, t, S);
    c.restore();
  };

  const blob = (c, cx, cy, r, seed) => {
    c.beginPath();
    for (let i = 0; i <= 48; i++) {
      const a = (i / 48) * TAU;
      const rr = r * (1 + 0.18 * IA.noise(a * 2.3 + seed) + 0.08 * IA.noise(a * 7 + seed * 3));
      const x = cx + Math.cos(a) * rr, y = cy + Math.sin(a) * rr;
      i ? c.lineTo(x, y) : c.moveTo(x, y);
    }
    c.closePath();
  };

  const TR = 1.1; // ink-bleed transition seconds
  IA.renderFrame = (c, T) => {
    const sc = IA.scenes;
    let i = sc.findIndex((S) => T < S.start + S.dur); if (i < 0) i = sc.length - 1;
    const S = sc[i], t = T - S.start;
    if (i > 0 && t < TR && !S.cut) {
      const P = sc[i - 1];
      IA.renderScene(bufA.getContext('2d'), P, P.dur + t);
      IA.renderScene(bufB.getContext('2d'), S, t);
      const p = IA.easeOut(t / TR);
      const m = maskC.getContext('2d'); m.setTransform(1, 0, 0, 1, 0, 0); m.clearRect(0, 0, W, H); m.fillStyle = '#000';
      const r = IA.rng(i * 31 + 7);
      const blobs = [];
      for (let k = 0; k < 5; k++) blobs.push([W * (0.2 + r() * 0.6), H * (0.2 + r() * 0.6), (0.25 + r() * 0.4) * W * p * (1.1 + k * 0.08), i * 5 + k]);
      for (const b of blobs) { blob(m, ...b); m.fill(); }
      const tc = tmp.getContext('2d'); tc.setTransform(1, 0, 0, 1, 0, 0); tc.globalCompositeOperation = 'source-over';
      tc.clearRect(0, 0, W, H); tc.drawImage(bufB, 0, 0); tc.globalCompositeOperation = 'destination-in'; tc.drawImage(maskC, 0, 0); tc.globalCompositeOperation = 'source-over';
      c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(bufA, 0, 0); c.drawImage(tmp, 0, 0);
      c.strokeStyle = IA.rgba(IA.C.INK, 0.5 * (1 - p)); c.lineWidth = 10;
      for (const b of blobs) { blob(c, ...b); c.stroke(); }
    } else {
      IA.renderScene(c, S, t);
    }
    // film grain
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0);
    const f = Math.floor(T * IA.FPS);
    c.fillStyle = c.createPattern(IA.grainTile(), 'repeat');
    c.translate((f * 73) % 256, (f * 151) % 256); c.fillRect(-256, -256, W + 512, H + 512);
    c.restore();
    // global fade in/out
    const fade = IA.noFade ? 1 : Math.min(IA.smooth(0, 1.2, T), 1 - IA.smooth(IA.total - 1.5, IA.total, T));
    if (fade < 1) { c.fillStyle = `rgba(0,0,0,${1 - fade})`; c.fillRect(0, 0, W, H); }
    return S;
  };
})();
