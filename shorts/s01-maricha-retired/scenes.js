// Short 01: "Retired rakshasa vs Boss Ravana" (Maricha's two refusals, Valmiki Ramayana, Aranya Kanda)
// Vertical 1080x1920, about 42 s, built to loop: the last line ("Sir, ek suggestion...") runs into the first ("Sir, main RETIRED hoon.").
// World coordinates: (0,0) is the centre of the frame; x runs -540..540, y runs -960..960. The ground is at y = 520.
(function () {
  const { C, figure, tree, ground, hut, water, deer, chariot, cloud, moon, stars, motes, smooth, clamp, lerp, noise, withAlpha, rng, roundRect } = IA;
  const W = IA.W, H = IA.H, F = IA.FONT;
  const INK = '#120807', GY = 520;

  // ------------------------------------------------------------------ helpers
  const grad = (stops) => (c) => { const g = c.createLinearGradient(0, 0, 0, H); stops.forEach(([p, col]) => g.addColorStop(p, col)); c.fillStyle = g; c.fillRect(0, 0, W, H); };
  const L = (z, draw) => ({ z, draw });
  const scr = (x, y) => [W / 2 + x, H / 2 + y];
  const pop = (t, t0) => { const k = t - t0; if (k < 0) return 0; return k < 0.12 ? lerp(0.3, 1.14, k / 0.12) : k < 0.22 ? lerp(1.14, 1, (k - 0.1) / 0.12) : 1; };
  const on = (t, t0, t1) => t >= t0 && (t1 == null || t < t1);
  const lines = (s) => s.split('\n');

  function strokeText(c, s, x, y, size, col, stroke = '#000', sw) {
    c.font = `900 ${size}px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round';
    c.lineWidth = sw || size * 0.22; c.strokeStyle = stroke; c.strokeText(s, x, y); c.fillStyle = col; c.fillText(s, x, y);
  }
  // Big reel-style caption (screen space). Words wrapped in *stars* are drawn in yellow.
  function cap(c, t, t0, t1, s, y, o = {}) {
    if (!on(t, t0, t1)) return;
    const k = pop(t, t0), size = o.size || 66;
    c.save(); c.translate(W / 2, y); c.scale(k, k); c.rotate(o.rot || 0);
    lines(s).forEach((ln, i, a) => {
      const yy = (i - (a.length - 1) / 2) * size * 1.18;
      const hi = ln.startsWith('*'); strokeText(c, ln.replace(/\*/g, ''), 0, yy, size, hi ? '#ffd23f' : (o.col || '#fff'));
    });
    c.restore();
  }
  // Speech bubble with a tail pointing at (tx, ty). All coordinates are screen space.
  function bubble(c, t, t0, t1, s, x, y, tx, ty, o = {}) {
    if (!on(t, t0, t1)) return;
    const k = pop(t, t0), size = o.size || 54, ls = lines(s);
    c.save(); c.font = `900 ${size}px ${F}`;
    const w = Math.max(...ls.map((l) => c.measureText(l).width)) + 70, h = ls.length * size * 1.15 + 50;
    c.translate(x, y); c.scale(k, k);
    c.fillStyle = o.bg || '#fffaf0'; c.strokeStyle = '#000'; c.lineWidth = 7;
    c.beginPath(); const bx = Math.max(-w / 2 + 30, Math.min(w / 2 - 30, (tx - x) * 0.4));
    c.moveTo(bx - 28, h / 2 - 4); c.lineTo(tx - x, ty - y); c.lineTo(bx + 28, h / 2 - 4); c.closePath(); c.fill(); c.stroke();
    roundRect(c, -w / 2, -h / 2, w, h, 34); c.fill(); c.stroke();
    c.beginPath(); c.moveTo(bx - 24, h / 2 - 6); c.lineTo(bx + 24, h / 2 - 6); c.lineWidth = 10; c.strokeStyle = o.bg || '#fffaf0'; c.stroke();
    c.textAlign = 'center'; c.textBaseline = 'middle';
    ls.forEach((l, i) => { c.fillStyle = l.startsWith('*') ? '#c0261a' : '#111'; c.fillText(l.replace(/\*/g, ''), 0, (i - (ls.length - 1) / 2) * size * 1.15 + 3); });
    c.restore();
  }
  // Small "source" pill, so every joke that claims to be in the text shows where.
  function tag(c, t, t0, t1, s, y, o = {}) {
    const a = Math.min(smooth(t0, t0 + 0.25, t), t1 == null ? 1 : 1 - smooth(t1 - 0.2, t1, t)); if (a <= 0) return;
    const ls = lines(s), size = o.size || 32;
    c.save(); c.globalAlpha = a; c.font = `700 ${size}px ${F}`;
    const w = Math.max(...ls.map((l) => c.measureText(l).width)) + 60, h = ls.length * size * 1.3 + 30;
    c.fillStyle = 'rgba(15,8,5,0.82)'; roundRect(c, W / 2 - w / 2, y - h / 2, w, h, 18); c.fill();
    c.fillStyle = o.accent || '#d09a35'; c.fillRect(W / 2 - w / 2, y - h / 2, 8, h);
    c.textAlign = 'center'; c.textBaseline = 'middle';
    ls.forEach((l, i) => { c.fillStyle = i ? '#d9c49b' : '#f3e6c8'; c.fillText(l, W / 2 + 4, y + (i - (ls.length - 1) / 2) * size * 1.3); });
    c.restore();
  }
  const corner = (c, t, s, col = '#ffd23f') => { c.save(); c.globalAlpha = smooth(0, 0.15, t); c.fillStyle = '#000'; roundRect(c, 40, 80, 20 + s.length * 30, 80, 14); c.fill(); c.font = `900 46px ${F}`; c.fillStyle = col; c.textBaseline = 'middle'; c.fillText(s, 60, 122); c.restore(); };
  const flash = (c, t) => { if (t < 0.09) { c.fillStyle = `rgba(255,250,235,${0.55 * (1 - t / 0.09)})`; c.fillRect(0, 0, W, H); } };
  const horns = (c, S, u) => { // Maricha is a rakshasa: two small horns
    for (const a of [-0.55, 0.35]) {
      const d = S.hd + a, b = [S.head[0] + Math.sin(d) * 0.055 * u, S.head[1] - Math.cos(d) * 0.055 * u];
      c.beginPath(); c.moveTo(b[0] - 0.018 * u, b[1]); c.quadraticCurveTo(b[0] + Math.sin(d) * 0.05 * u, b[1] - 0.05 * u, b[0] + Math.sin(d + 0.4) * 0.06 * u, b[1] - 0.075 * u); c.lineTo(b[0] + 0.018 * u, b[1]); c.fill();
    }
  };
  const sweat = (c, x, y, t, n = 3) => { // screen space
    c.save(); c.fillStyle = '#9fd4ff'; c.strokeStyle = '#000'; c.lineWidth = 3;
    for (let i = 0; i < n; i++) { const ph = ((t * 1.6 + i / n) % 1), px = x + (i - 1) * 46 + Math.sin(i * 3) * 10, py = y + ph * 70;
      c.globalAlpha = 1 - ph; c.beginPath(); c.moveTo(px, py - 24); c.quadraticCurveTo(px + 15, py, px, py + 10); c.quadraticCurveTo(px - 15, py, px, py - 24); c.fill(); c.stroke(); }
    c.restore();
  };
  const maricha = (o) => Object.assign({ kind: 'sadhu', h: 440, col: INK, props: horns, staff: true }, o);
  const ravana = (o) => Object.assign({ kind: 'ravana', h: 600, col: INK }, o);
  // Approximate screen position of a standing figure's head (feet at world x, y; height h)
  const headAt = (x, y, h, seated) => scr(x, y - h * (seated ? 0.52 : 0.92));
  const drop = (t, t0, t1) => 1 - Math.pow(1 - clamp((t - t0) / (t1 - t0)), 3); // fast landing
  const thud = (t0, amt = 26) => (t) => (t > t0 && t < t0 + 0.35 ? amt * (1 - (t - t0) / 0.35) : 0);

  // ------------------------------------------------------------------ backgrounds
  const SEASIDE = grad([[0, '#1b1a33'], [0.45, '#5b3550'], [0.62, '#c66a4a'], [0.7, '#e9a363'], [1, '#2a1610']]);
  const FOREST = grad([[0, '#0e1620'], [0.6, '#22313a'], [1, '#121612']]);
  const RED = grad([[0, '#1a0605'], [0.5, '#6b1d14'], [1, '#2a0a07']]);
  const DARK = grad([[0, '#0c0705'], [1, '#1d120b']]);
  const GOLDBG = grad([[0, '#1a0f05'], [0.5, '#4a2c0c'], [1, '#1a0f05']]);
  const hermitage = (seed) => [
    L(10, (c, t) => { stars(c, t, 90, seed); moon(c, -260, -620, 52); }),
    L(6, (c, t, col) => { water(c, { y: -40, col: '#3b2437', line: '#f0b27a', t, h: 700, n: 60, x0: -1200, x1: 1200 }); }),
    L(3, (c, t, col) => { IA.palm(c, -520, 380, 760, col, t); IA.palm(c, 560, 400, 820, col, t + 2); }),
  ];
  const groundL = (seed, grass = 30) => (c, t) => ground(c, { y: GY, col: INK, seed, grass, t, x0: -1400, x1: 1400 });

  IA.EPISODE = [
    // ============================================================ 1. HOOK
    {
      id: 'hook', dur: 2.8, cut: true,
      bg: SEASIDE, fog: '#8a4a48', ink: INK, fogAmt: 0.75, paperAmt: 0.35, vignette: 0.6,
      camFn: (t) => ({ z: 1.0 + 0.07 * smooth(0.35, 0.5, t) + 0.02 * t, x: -40 * smooth(0.35, 0.6, t) }),
      shake: thud(0.35),
      layers: [
        ...hermitage(3),
        L(1, (c, t) => {
          groundL(4)(c, t); hut(c, -330, GY + 4, 1.05, INK, '#e89a50');
          figure(c, maricha({ x: -110, y: GY, dir: 1, t, pose: IA.sit({ ra: [0.9, 1.6], la: [0.9, 1.6], head: 0.05 }) }));
          const k = drop(t, 0, 0.35); chariot(c, 300, lerp(-1400, GY - 30, k), 0.9, t, INK);
          figure(c, ravana({ x: 250, y: lerp(-1370, GY, k), dir: -1, t, pose: { ra: [0.5, 0.5], la: [0.2, 0.4] } }));
        }),
      ],
      overlay: (c, t) => {
        flash(c, t);
        cap(c, t, 0.0, null, 'JAB RETIRED EMPLOYEE KO\n*BOSS WAPAS BULAYE', 290, { size: 60 });
        const [hx, hy] = headAt(-150, GY, 440, true);
        bubble(c, t, 0.55, null, 'Sir, main\n*RETIRED hoon.', 330, 820, hx + 30, hy - 60);
        sweat(c, hx - 10, hy - 70, t);
      },
    },
    // ============================================================ 2. MEETING 1
    {
      id: 'meeting1', dur: 4.6, cut: true,
      bg: SEASIDE, fog: '#8a4a48', ink: INK, fogAmt: 0.75, paperAmt: 0.35, vignette: 0.6,
      camFn: (t) => ({ z: 1.02 + 0.02 * t + 0.06 * smooth(2.8, 2.9, t) }),
      shake: thud(2.8, 30),
      layers: [
        ...hermitage(5),
        L(1, (c, t) => {
          groundL(6)(c, t); hut(c, -380, GY + 4, 1.05, INK, '#e89a50');
          figure(c, maricha({ x: -200, y: GY, dir: 1, t, pose: t < 2.2 ? { ra: [0.2, 0.3], la: [0.1, 0.4] } : { ra: [1.5, 0.1], la: [0.1, 0.4], lean: -0.08 } }));
          const walk = t > 3.3, rx = walk ? lerp(220, 900, smooth(3.3, 4.6, t)) : 220;
          figure(c, ravana({ x: rx, y: GY, dir: walk ? 1 : -1, t, pose: walk ? IA.walk((t - 3.3) * 5, 0.8) : { ra: [1.3 + 0.15 * Math.sin(t * 5), 0.2], la: [0.3, 0.6] } }));
        }),
      ],
      overlay: (c, t) => {
        flash(c, t); corner(c, t, 'MEETING #1');
        const [rx, ry] = headAt(220, GY, 600), [mx, my] = headAt(-200, GY, 440);
        bubble(c, t, 0.15, 2.2, 'Naya project: *SITA.\nTum GOLDEN DEER\nbanoge.', 600, 560, rx - 20, ry - 90, { size: 50 });
        bubble(c, t, 2.2, null, '*NAHI.', 330, 760, mx + 20, my - 60, { size: 90 });
        IA.stamp(c, t, 2.8, { x: W / 2, y: 470, lines: ['REJECTED'], w: 640, h: 170, size: 96, rot: -0.12, col: '#d42a1c' });
        tag(c, t, 3.4, null, 'Ravana sach mein wapas chala gaya.\nValmiki Ramayana · Aranya Kanda', 1700);
      },
    },
    // ============================================================ 3. MEETING 2
    {
      id: 'meeting2', dur: 2.7, cut: true,
      bg: SEASIDE, fog: '#8a4a48', ink: INK, fogAmt: 0.75, paperAmt: 0.35, vignette: 0.6,
      camFn: (t) => ({ z: 1.05 + 0.05 * smooth(0.25, 0.35, t) }),
      shake: thud(0.3, 34),
      layers: [
        ...hermitage(7),
        L(1, (c, t) => {
          groundL(8)(c, t); hut(c, -380, GY + 4, 1.05, INK, '#e89a50');
          const palm = smooth(0.9, 1.1, t); // facepalm
          figure(c, maricha({ x: -200, y: GY, dir: 1, t, staff: palm < 0.5, pose: { ra: [lerp(0.2, 2.75, palm), lerp(0.3, 2.0, palm)], la: [0.1, 0.4], head: 0.25 * palm, lean: 0.06 * palm } }));
          const k = drop(t, 0, 0.3); chariot(c, 330, lerp(-1400, GY - 30, k), 0.9, t, INK);
          figure(c, ravana({ x: 220, y: lerp(-1370, GY, k), dir: -1, t, pose: { ra: [0.6, 0.4], la: [0.2, 0.4] } }));
        }),
      ],
      overlay: (c, t) => {
        flash(c, t);
        cap(c, t, 0, null, '*MEETING #2', 300, { size: 92, rot: -0.03 });
        const [rx, ry] = headAt(220, GY, 600);
        bubble(c, t, 0.45, null, 'Maine\nphir socha...', 640, 620, rx - 20, ry - 90);
        cap(c, t, 1.35, null, 'Haan. Woh WAPAS aaya.', 1700, { size: 58 });
      },
    },
    // ============================================================ 4. THE POWERPOINT
    {
      id: 'powerpoint', dur: 5.2, cut: true,
      bg: DARK, fog: '#3a2a1c', ink: INK, fogAmt: 0.6, paperAmt: 0.45, vignette: 0.7,
      camFn: (t) => ({ z: 1.0 + 0.015 * t }),
      shake: thud(3.05, 14),
      layers: [
        L(1.6, (c, t) => { // projector beam
          c.save(); c.globalCompositeOperation = 'lighter'; const g = c.createLinearGradient(0, 700, 0, -400);
          g.addColorStop(0, 'rgba(255,230,170,0.18)'); g.addColorStop(1, 'rgba(255,230,170,0)'); c.fillStyle = g;
          c.beginPath(); c.moveTo(-30, 760); c.lineTo(-500, -560); c.lineTo(500, -560); c.lineTo(30, 760); c.fill(); c.restore();
        }),
        L(1, (c, t) => {
          // the slide
          c.fillStyle = '#efe2c2'; c.fillRect(-490, -640, 980, 860); c.strokeStyle = '#000'; c.lineWidth = 8; c.strokeRect(-490, -640, 980, 860);
          IA.text(c, 'MERA RAM KE SAATH', 0, -560, { size: 52, col: '#1a0f08', weight: 900 });
          IA.text(c, 'EXPERIENCE', 0, -495, { size: 52, col: '#c0261a', weight: 900 });
          c.fillStyle = '#3d6e8c'; c.fillRect(120, 100, 360, 110); // the ocean on the slide
          water(c, { y: 100, col: '#3d6e8c', line: '#cfe6f2', t, h: 110, n: 14, x0: 120, x1: 480 });
          c.fillStyle = '#5a3a1e'; c.fillRect(-480, 100, 600, 110);
          figure(c, { kind: 'prince', x: -390, y: 100, h: 210, dir: 1, col: '#1a0f08', t, bow: 'hand', quiver: true, pose: { ra: [1.45, 0.1], la: [1.55, 0], rl: [0.3, 0], ll: [-0.3, 0] } });
          // Maricha launched by one arrow: a parabola across the slide into the sea
          const k = smooth(0.7, 3.05, t), fx = lerp(-250, 330, k), fy = 90 - Math.sin(Math.PI * k) * 470;
          if (t < 3.05) {
            c.save(); c.translate(fx, fy - 60); c.rotate(k * 9);
            figure(c, maricha({ x: 0, y: 60, h: 150, dir: 1, t, staff: false, pose: { ra: [2.6, 0.2], la: [2.4, 0.3], rl: [0.6, -0.5], ll: [-0.4, -0.3] } }));
            c.restore();
            c.strokeStyle = '#1a0f08'; c.lineWidth = 5; c.beginPath(); c.moveTo(fx - 90, fy - 50); c.lineTo(fx - 20, fy - 50); c.stroke();
            c.setLineDash([14, 14]); c.lineWidth = 3; c.beginPath();
            for (let i = 0; i <= 30; i++) { const kk = (i / 30) * k; const x = lerp(-250, 330, kk), y = 90 - Math.sin(Math.PI * kk) * 470 - 60; i ? c.lineTo(x, y) : c.moveTo(x, y); }
            c.stroke(); c.setLineDash([]);
          } else { // splash
            const s = clamp((t - 3.05) / 0.6); c.fillStyle = '#cfe6f2';
            for (let i = 0; i < 9; i++) { const a = -Math.PI / 2 + (i - 4) * 0.28; c.beginPath(); c.arc(330 + Math.cos(a) * 130 * s, 100 + Math.sin(a) * 160 * s, 14 * (1 - s) + 4, 0, Math.PI * 2); c.fill(); }
          }
          const yoj = Math.round(100 * smooth(0.7, 3.05, t));
          IA.text(c, `${yoj} YOJAN`, 200, -380, { size: 60, col: '#c0261a', weight: 900 });
          // presenter
          ground(c, { y: GY + 180, col: INK, seed: 9, wave: 4, x0: -1200, x1: 1200 });
          figure(c, maricha({ x: -410, y: GY + 180, h: 280, dir: 1, t, staff: false, glow: 16, glowCol: '#d09a35', pose: { ra: [2.3 + 0.08 * Math.sin(t * 3), 0.1], la: [0.2, 0.5], head: -0.15 } }));
        }),
      ],
      overlay: (c, t) => {
        flash(c, t);
        cap(c, t, 0.5, null, 'Vishwamitra ka yagya.\n1 arrow. Seedha *SAMUDRA.', 1290, { size: 58 });
        tag(c, t, 3.3, null, 'Maricha khud sunata hai · Valmiki, Aranya Kanda', 1700, { size: 30 });
      },
    },
    // ============================================================ 5. EVERY TREE IS RAM
    {
      id: 'trees', dur: 4.4, cut: true,
      bg: FOREST, fog: '#2e4048', ink: INK, fogAmt: 0.8, paperAmt: 0.35, vignette: 0.7,
      camFn: (t) => ({ z: 1.0 + 0.03 * t }),
      shake: (t) => [1.0, 1.6, 2.2, 2.8].some((p) => t > p && t < p + 0.18) ? 12 : 0,
      layers: [
        L(8, (c, t) => { stars(c, t, 80, 11); moon(c, 300, -650, 40); }),
        L(4, (c, t, col) => IA.forest(c, { seed: 12, x0: -1200, x1: 1200, y: 360, gap: 200, h: 700, col, t })),
        L(1, (c, t) => {
          groundL(13, 34)(c, t);
          const spots = [[-430, 1.0], [430, 1.6], [-270, 2.2], [270, 2.8]];
          for (const [x, p] of spots) {
            if (t < p) tree(c, x, GY + 10, 900, 20 + x | 0, INK, t);
            else { const k = pop(t, p); c.save(); c.translate(x, GY); c.scale(k, k); figure(c, { kind: 'prince', x: 0, y: 0, h: 470, dir: x < 0 ? 1 : -1, col: INK, t, bow: 'hand', quiver: true, glow: 18, glowCol: '#ffd890', pose: { ra: [1.45, 0.1], la: [1.55, 0], rl: [0.3, 0], ll: [-0.3, 0] } }); c.restore(); }
          }
          const dir = Math.floor(t * 3) % 2 ? 1 : -1;
          figure(c, maricha({ x: 0, y: GY + 60, h: 400, dir, t, staff: false, glow: 22, glowCol: '#ff7a50', pose: { ra: [2.6, 0.3], la: [2.4, 0.4], hy: 0.5 + 0.03 * Math.abs(Math.sin(t * 14)) } }));
        }),
      ],
      overlay: (c, t) => {
        flash(c, t);
        cap(c, t, 0, null, 'SIDE EFFECT #1:\n*HAR PED MEIN\n*RAM DIKHTA HAI', 330, { size: 70 });
        tag(c, t, 3.0, null, 'Yeh Maricha ne khud kaha · Valmiki, Aranya Kanda', 1720, { size: 30 });
      },
    },
    // ============================================================ 6. THE LETTER "R"
    {
      id: 'r_words', dur: 6.6, cut: true,
      bg: SEASIDE, fog: '#8a4a48', ink: INK, fogAmt: 0.75, paperAmt: 0.35, vignette: 0.6,
      camFn: (t) => { const z = smooth(3.9, 4.15, t); return { z: lerp(1.0, 1.8, z), x: lerp(0, -260, z), y: lerp(0, 80, z) }; },
      shake: (t) => (t > 1.3 && t < 1.5) || (t > 2.3 && t < 2.55) ? 18 : 0,
      layers: [
        ...hermitage(9),
        L(1, (c, t) => {
          groundL(10)(c, t);
          const j1 = t > 1.3 && t < 1.9 ? Math.sin(Math.PI * (t - 1.3) / 0.6) * 170 : 0;
          const j2 = t > 2.3 && t < 3.1 ? Math.sin(Math.PI * (t - 2.3) / 0.8) * 300 : 0;
          const air = j1 + j2 > 0;
          figure(c, maricha({ x: -230, y: GY - j1 - j2, dir: 1, t, staff: !air, pose: air ? { ra: [2.7, 0.2], la: [2.5, 0.3], rl: [0.5, -1.0], ll: [-0.2, -1.2] } : t > 3.9 ? { ra: [0.1, 0.1], la: [0.05, 0.1] } : { ra: [0.4, 0.6], la: [0.2, 0.5] } }));
          const lean = smooth(3.2, 3.5, t) * 0.18;
          figure(c, ravana({ x: 230, y: GY, dir: -1, t, pose: { lean, ra: [0.9, 0.5], la: [0.3, 0.4] } }));
        }),
      ],
      overlay: (c, t) => {
        flash(c, t);
        cap(c, t, 0, 3.9, "SIDE EFFECT #2:\n*'R' SE SHURU HONE WALA\n*HAR SHABD", 300, { size: 58 });
        cap(c, t, 1.3, 2.3, 'RATH!', 760, { size: 150, rot: -0.1, col: '#ff5a3c' });
        cap(c, t, 2.3, 3.2, 'RATNA!', 760, { size: 150, rot: 0.08, col: '#ff5a3c' });
        const [rx, ry] = headAt(230, GY, 600), [mx, my] = headAt(-230, GY, 440);
        bubble(c, t, 3.2, 3.9, '...aur\n*RAVANA?', 640, 620, rx - 40, ry - 80, { size: 60 });
        if (t > 3.9) { // frozen close-up on Maricha
          bubble(c, t, 4.35, null, 'Sir...\naapka naam bhi\n*R se hai.', 540, 640, 590, 930, { size: 62 });
          sweat(c, 600, 900, t, 4);
          for (let i = 0; i < 5; i++) if (t > 5.4 + i * 0.08) strokeText(c, '?', 800 + i * 55, 420 - (i % 2) * 40 + Math.sin(t * 8 + i) * 6, 80, '#ffd23f');
          tag(c, t, 4.9, null, "'R' wala darr: Valmiki mein hai.\nRavana wala joke: humara.", 1700, { size: 32 });
        }
      },
    },
    // ============================================================ 7. THE THREAT
    {
      id: 'threat', dur: 5.4, cut: true,
      bg: RED, fog: '#7a2418', ink: INK, fogAmt: 0.7, paperAmt: 0.35, vignette: 0.75,
      camFn: (t) => ({ z: 1.5 + 0.03 * t, x: 170, y: 90 }),
      shake: (t) => (t < 1.4 ? 6 + 4 * Math.sin(t * 20) : 0) + (t > 3.4 && t < 3.6 ? 10 : 0),
      layers: [
        L(4, (c, t, col) => IA.columns(c, -900, 200, 7, 300, 700, col)),
        L(1, (c, t) => { groundL(14, 0)(c, t); figure(c, ravana({ x: 200, y: GY, dir: -1, t, pose: { ra: [1.6 + 0.1 * Math.sin(t * 9), 0.0], la: [0.4, 0.6], lean: 0.1 } })); }),
      ],
      overlay: (c, t) => {
        flash(c, t);
        bubble(c, t, 0.1, 1.6, 'Deer bano.\nYa *ABHI khatam.', 540, 360, 540, 640, { size: 66 });
        if (t > 1.6) {
          const a = smooth(1.6, 1.8, t); c.save(); c.globalAlpha = a;
          c.fillStyle = 'rgba(0,0,0,0.78)'; c.fillRect(0, 0, W, H);
          strokeText(c, 'CHOOSE YOUR ENDING', W / 2, 640, 62, '#ffd23f');
          const picked = t > 3.4;
          const box = (y, s1, s2, hi) => {
            c.fillStyle = hi ? '#ffd23f' : picked ? '#333' : '#f3e6c8'; roundRect(c, 110, y - 95, 860, 190, 26); c.fill();
            c.lineWidth = 6; c.strokeStyle = '#000'; c.stroke();
            c.font = `900 52px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = picked && !hi ? '#777' : '#111';
            c.fillText(s1, W / 2, s2 ? y - 28 : y); if (s2) { c.font = `700 38px ${F}`; c.fillText(s2, W / 2, y + 38); }
          };
          box(880, 'A) Ravana ke haath marna', null, false);
          box(1130, 'B) Ram ke haath marna', '(kam se kam izzat se)', picked);
          const k = smooth(2.2, 3.3, t), cx = lerp(840, 760, k), cy = lerp(1560, 1160, k), pr = t > 3.3 && t < 3.5 ? 0.85 : 1;
          c.save(); c.translate(cx, cy); c.scale(pr, pr); c.fillStyle = '#fff'; c.strokeStyle = '#000'; c.lineWidth = 5;
          c.beginPath(); c.moveTo(0, 0); c.lineTo(0, 80); c.lineTo(22, 60); c.lineTo(40, 98); c.lineTo(54, 90); c.lineTo(36, 54); c.lineTo(64, 54); c.closePath(); c.fill(); c.stroke(); c.restore();
          c.restore();
          tag(c, t, 3.8, null, 'Yeh bhi sach mein Valmiki mein hai.', 1500);
        }
      },
    },
    // ============================================================ 8. NEW ROLE
    {
      id: 'deer', dur: 4.0, cut: true,
      bg: GOLDBG, fog: '#6a4818', ink: INK, fogAmt: 0.6, paperAmt: 0.3, vignette: 0.7,
      camFn: (t) => ({ z: 1.08 - 0.02 * t, y: -40 }),
      layers: [
        L(3, (c, t) => { c.save(); c.globalCompositeOperation = 'lighter'; for (let i = 0; i < 24; i++) { const a = (i / 24) * Math.PI * 2 + t * 0.3; c.strokeStyle = 'rgba(255,200,90,0.10)'; c.lineWidth = 30; c.beginPath(); c.moveTo(0, 200); c.lineTo(Math.cos(a) * 1800, 200 + Math.sin(a) * 1800); c.stroke(); } c.restore(); }),
        L(1, (c, t) => {
          groundL(15, 20)(c, t);
          const puff = clamp(t / 0.45);
          if (puff < 1) { c.fillStyle = INK; const r = rng(4); for (let i = 0; i < 14; i++) { const a = r() * 6.28, d = puff * 260 * r(); c.globalAlpha = 1 - puff; c.beginPath(); c.arc(Math.cos(a) * d, 260 + Math.sin(a) * d, 90 * (1 - puff) + 30, 0, 6.28); c.fill(); } c.globalAlpha = 1; }
          deer(c, 0, GY, 2.1, t, { glow: 50 + 10 * Math.sin(t * 3), spots: '#fff7d0', dir: -1 });
          // employee-of-the-month rosette
          const k = pop(t, 0.9); if (k > 0) {
            c.save(); c.translate(-30, -120); c.scale(k, k); c.rotate(-0.08);
            c.fillStyle = '#a3261b'; c.beginPath(); c.moveTo(-60, 60); c.lineTo(-110, 300); c.lineTo(-50, 260); c.lineTo(-20, 320); c.lineTo(0, 70); c.fill();
            c.beginPath(); c.moveTo(60, 60); c.lineTo(110, 300); c.lineTo(50, 260); c.lineTo(20, 320); c.lineTo(0, 70); c.fill();
            c.fillStyle = '#ffd23f'; c.strokeStyle = '#000'; c.lineWidth = 6;
            c.beginPath(); for (let i = 0; i <= 40; i++) { const a = i / 40 * 6.28, r = 170 + (i % 2 ? 16 : 0); c.lineTo(Math.cos(a) * r, Math.sin(a) * r); } c.closePath(); c.fill(); c.stroke();
            IA.text(c, 'EMPLOYEE', 0, -50, { size: 46, col: '#111', weight: 900 }); IA.text(c, 'OF THE', 0, 0, { size: 36, col: '#111', weight: 800 }); IA.text(c, 'MONTH', 0, 50, { size: 56, col: '#a3261b', weight: 900 });
            c.restore();
          }
        }),
      ],
      overlay: (c, t) => {
        flash(c, t); motes(c, t, { n: 60, col: '#ffe08a', a: 0.7, size: 2.6, vy: -20 });
        cap(c, t, 0.3, null, '*NEW ROLE UNLOCKED', 300, { size: 76 });
        cap(c, t, 2.1, null, 'Aage kya hua...\naap jaante ho.', 1620, { size: 60 });
      },
    },
    // ============================================================ 9. THE LINE THAT MATTERS
    {
      id: 'quote', dur: 5.0, cut: true,
      bg: DARK, fog: '#2c1d14', ink: '#0a0604', paperAmt: 0.45, vignette: 0.8,
      camFn: (t) => ({ z: 1.0 + 0.02 * t }),
      layers: [
        L(1.2, (c, t) => { IA.candle(c, -380, 700, 1.3, t); IA.candle(c, 380, 700, 1.3, t + 2); }),
        L(1, (c, t) => { // Munshi Syahilal, the archive's ink-blot mascot
          const y = 420 + Math.sin(t * 3) * 10, s = pop(t, 2.9);
          if (s <= 0) return;
          c.save(); c.translate(0, y); c.scale(s, s * (1 + 0.04 * Math.sin(t * 6)));
          c.fillStyle = '#0a0604'; c.beginPath();
          for (let i = 0; i <= 40; i++) { const a = i / 40 * 6.28, r = 130 * (1 + 0.12 * noise(a * 3 + 1) + 0.05 * Math.sin(a * 7)); c.lineTo(Math.cos(a) * r, Math.sin(a) * r * 0.9); } c.fill();
          c.beginPath(); c.arc(-90, 110, 26, 0, 6.28); c.arc(110, 100, 18, 0, 6.28); c.fill();
          const blink = (t % 2.4) > 2.28 ? 0.1 : 1;
          for (const ex of [-42, 42]) { c.fillStyle = '#fff'; c.beginPath(); c.ellipse(ex, -20, 26, 32 * blink, 0, 0, 6.28); c.fill(); c.fillStyle = '#000'; c.beginPath(); c.arc(ex + 6, -14, 12 * blink, 0, 6.28); c.fill(); }
          c.restore();
        }),
      ],
      overlay: (c, t) => {
        flash(c, t);
        const a1 = smooth(0.1, 0.5, t), a2 = smooth(1.5, 1.9, t);
        c.save(); c.globalAlpha = a1;
        IA.text(c, 'HAAN MEIN HAAN MILANE WALE', W / 2, 360, { size: 50, col: '#f1e3c2', weight: 800 });
        IA.text(c, 'HAR JAGAH MILTE HAIN.', W / 2, 430, { size: 50, col: '#f1e3c2', weight: 800 });
        c.globalAlpha = a2;
        IA.text(c, 'KADVA SACH BOLNE WALA', W / 2, 560, { size: 56, col: '#ffd23f', weight: 900 });
        IA.text(c, 'DURLABH HAI.', W / 2, 640, { size: 84, col: '#ffd23f', weight: 900, shadow: 'rgba(255,200,80,0.5)' });
        c.globalAlpha = smooth(2.2, 2.6, t);
        IA.text(c, '— Maricha, Ravana se', W / 2, 760, { size: 36, col: '#d9c49b', weight: 600 });
        IA.text(c, 'Valmiki Ramayana · Aranya Kanda', W / 2, 810, { size: 30, col: '#a8936c', weight: 600 });
        c.restore();
        bubble(c, t, 3.3, null, 'Granth mein\n*HAI, bhai!', 760, 1160, 640, 1320, { size: 56 });
      },
    },
    // ============================================================ 10. LOOP / PART 2 TEASE
    {
      id: 'next', dur: 2.8, cut: true,
      bg: RED, fog: '#7a2418', ink: INK, fogAmt: 0.7, paperAmt: 0.35, vignette: 0.7,
      camFn: (t) => ({ z: 1.0 + 0.03 * t }),
      layers: [
        L(4, (c, t, col) => { IA.columns(c, -900, 200, 7, 300, 700, col); IA.city(c, { x: 0, y: -300, w: 2400, col, lights: '#f07a30', t, seed: 35 }); }),
        L(1, (c, t) => {
          groundL(16, 0)(c, t);
          figure(c, ravana({ x: 230, y: GY, dir: -1, t, pose: { ra: [1.5, 0.0], la: [0.3, 0.5] } }));
          const wx = lerp(-800, -260, smooth(0.5, 1.2, t)), walking = t < 1.2;
          figure(c, { kind: 'man', crown: 'small', x: wx, y: GY, h: 450, dir: 1, col: INK, t, pose: walking ? IA.walk(t * 6, 0.8) : { ra: [1.0, 0.6], la: [0.1, 0.3] } });
        }),
      ],
      overlay: (c, t) => {
        flash(c, t);
        const [rx, ry] = headAt(230, GY, 600), [vx, vy] = headAt(-260, GY, 450);
        bubble(c, t, 0.1, 1.3, '*NEXT!', 640, 620, rx - 30, ry - 80, { size: 96 });
        bubble(c, t, 1.3, null, 'Sir, ek\nsuggestion...', 380, 700, vx + 20, vy - 60, { size: 58 });
        tag(c, t, 1.25, null, 'VIBHISHANA', 1700, { accent: '#ffd23f' });
        cap(c, t, 1.8, null, '*PART 2?', 300, { size: 110, rot: -0.05 });
      },
    },
  ];
})();
