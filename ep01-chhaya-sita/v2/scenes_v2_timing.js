// Episode: असली सीता या छाया सीता? (The Real Sita or Her Shadow?)
// Each scene: id, chapter (YouTube chapter title), text (Hindi narration; sets duration at ~2.3 words/s),
// optional dur (seconds, overrides), cam {from,to}, bg, layers [{z, draw(c,t,col,S)}], overlay (screen space).
// After recording narration, put each scene's real length in `dur` (see README) and re-render.
(function () {
  const { C, figure, fire, tree, forest, ridge, ground, hut, water, deer, chariot, city, cloud, moon, stars, motes, lotus, text, stamp, label, quote, smooth, clamp, lerp, noise, withAlpha, rng } = IA;
  const W = IA.W, H = IA.H;
  const GHOST = '#9db3c6', GHOST_GLOW = '#d8e6f2';

  // ---------- backgrounds ----------
  const grad = (stops) => (c) => { const g = c.createLinearGradient(0, 0, 0, H); stops.forEach(([p, col]) => g.addColorStop(p, col)); c.fillStyle = g; c.fillRect(0, 0, W, H); };
  const sun = (x, y, r, col, a = 0.5) => (c) => { const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, IA.rgba(col, a)); g.addColorStop(1, IA.rgba(col, 0)); c.fillStyle = g; c.fillRect(0, 0, W, H); };
  const both = (...fns) => (c, t, S) => fns.forEach((f) => f(c, t, S));
  const DAY = grad([[0, '#efe2c4'], [0.6, '#e6d3ac'], [1, '#d9c197']]);
  const DUSK = grad([[0, '#3b2230'], [0.45, '#b4553a'], [0.7, '#e59a57'], [1, '#e8c48c']]);
  const NIGHT = grad([[0, '#0b0b18'], [0.6, '#1d1a2e'], [1, '#2b2233']]);
  const DARK = grad([[0, '#0d0806'], [1, '#1c120c']]);
  const RED = grad([[0, '#2a0f0c'], [0.5, '#7c2b1b'], [1, '#c8683a']]);

  // ---------- helpers ----------
  const L = (z, draw) => ({ z, draw });
  const push = (z0, z1, x0 = 0, x1 = 0, y0 = 0, y1 = 0) => ({ from: { x: x0, y: y0, z: z0 }, to: { x: x1, y: y1, z: z1 } });
  const ghost = (c, o, a = 0.62) => withAlpha(c, a, (cc) => figure(cc, Object.assign({}, o, { col: GHOST, glow: 26, glowCol: GHOST_GLOW })));
  const golden = (c, o, a = 1) => withAlpha(c, a, (cc) => figure(cc, Object.assign({}, o, { col: C.GOLD2, glow: 40, glowCol: '#ffcf70' })));
  const p = (S, t) => clamp(t / S.dur); // scene progress 0..1
  const at = (S, f) => S.dur * f;
  const Ram = (o) => Object.assign({ kind: 'prince', h: 340, bow: 'hand', quiver: true }, o);
  const Lak = (o) => Object.assign({ kind: 'prince', crown: 'small', h: 330, bow: 'back', quiver: true }, o);
  const Sita = (o) => Object.assign({ kind: 'sita', h: 305 }, o);
  const forestBack = (c, seed, y, h, col, t, accent) => forest(c, { seed, x0: -1500, x1: 1500, y, gap: h * 0.45, h, col, t, accent });
  const srcStamp = (c, t, S, f0, lines, o = {}) => stamp(c, t, at(S, f0), Object.assign({ x: 1500, y: 150, lines, w: 560, h: 130, until: o.untilF != null ? at(S, o.untilF) : undefined }, o));
  const fade = (t, a, b, S) => Math.min(smooth(at(S, a), at(S, a) + 0.8, t), 1 - smooth(at(S, b) - 0.8, at(S, b), t));

  IA.EPISODE = [
    // ===================================================================== 1. COLD OPEN
    {
      id: 'cold_open', dur: 16.32, chapter: 'क्या रावण असली सीता को ले गया था?',
      text: 'रावण ने सीता का हरण किया। यह कथा हम सबने बचपन से सुनी है। पर एक प्रसिद्ध रामायण कहती है कि रावण जिस सीता को लंका ले गया, वे असली सीता थीं ही नहीं।',
      bg: NIGHT, fog: '#2e2a45', ink: '#07060c', fogAmt: 0.85, paperAmt: 0.35, vignette: 0.75,
      cam: push(1.0, 1.18, -60, 40),
      layers: [
        L(12, (c, t) => { stars(c, t); moon(c, 420, -330, 60); }),
        L(6, (c, t, col) => ridge(c, { seed: 2, y: 80, amp: 180, col })),
        L(3, (c, t, col) => forestBack(c, 3, 200, 420, col, t)),
        L(1.6, (c, t, col) => forestBack(c, 5, 300, 520, col, t)),
        L(1, (c, t, col, S) => {
          ground(c, { y: 330, col, seed: 1, grass: 26, t });
          const x = lerp(-420, 120, smooth(0, 1, p(S, t)));
          deer(c, x, 340, 1.1, t, { glow: 60 + 20 * Math.sin(t * 2), spots: '#fff4c8', dir: 1, speed: 2.4 });
        }),
        L(0.55, (c, t, col) => { tree(c, -820, 560, 900, 91, col, t); tree(c, 880, 580, 820, 92, col, t); ground(c, { y: 470, col, seed: 4, grass: 60, t, wave: 30 }); }),
      ],
      overlay: (c, t) => motes(c, t, { n: 45, col: '#fff0a0', a: 0.7, size: 2.2, vx: 6, vy: -4 }),
    },
    // ===================================================================== 2. TITLE
    {
      id: 'title', dur: 6.74, text: 'तो फिर लंका में कौन थीं? और असली सीता कहाँ थीं?', min: 6.5,
      bg: DARK, fog: '#3a2a20', paperAmt: 0.3, vignette: 0.8,
      cam: push(1.08, 1.0),
      layers: [
        L(1.5, (c, t, col, S) => { fire(c, 0, 420, 900, 380, t, { intensity: 0.55 + 0.1 * Math.sin(t * 2), embers: 60 }); }),
        L(1, (c, t, col, S) => {
          figure(c, Sita({ x: -150, y: 380, h: 480, dir: 1, col: '#050302', t, pose: { ra: [0.1, 0.5], la: [-0.1, 0.5], head: -0.1 } }));
          ghost(c, Sita({ x: 150, y: 380, h: 480, dir: -1, t, pose: { ra: [0.1, 0.5], la: [-0.1, 0.5], head: -0.1 } }), 0.45 + 0.1 * Math.sin(t * 1.5));
        }),
      ],
      overlay: (c, t, S) => {
        const a = smooth(0.6, 1.8, t) * (1 - smooth(S.dur - 0.9, S.dur, t));
        text(c, 'THE INKED ARCHIVE  ·  FILE 02', W / 2, 150, { size: 26, col: C.GOLD, track: 10, alpha: a, weight: 700 });
        text(c, 'THE REAL SITA', W / 2, 250, { size: 92, col: '#f1e3c2', track: 8, alpha: a, weight: 800, shadow: 'rgba(0,0,0,.8)' });
        text(c, 'OR HER SHADOW?', W / 2, 350, { size: 64, col: GHOST_GLOW, track: 14, alpha: smooth(1.6, 2.8, t) * (1 - smooth(S.dur - 0.9, S.dur, t)), weight: 600, shadow: 'rgba(0,0,0,.8)' });
      },
    },
    // ===================================================================== 3. ARCHIVE
    {
      id: 'archive', dur: 31.87, chapter: 'दो ग्रंथ, एक कथा',
      text: 'द Inked Archive में आपका स्वागत है। आज हम एक ही कथा को दो ग्रंथों में खोलेंगे। पहला, महर्षि वाल्मीकि की रामायण, जो राम कथा का सबसे प्राचीन ग्रंथ माना जाता है। दूसरा, गोस्वामी तुलसीदास का रामचरितमानस, जिसकी रचना उन्होंने सन 1574 में आरंभ की। दोनों के बीच सदियों की दूरी है, और इसी दूरी में यह कथा बदल गई।',
      bg: DARK, fog: '#2c1d14', ink: '#0a0604', paperAmt: 0.45, vignette: 0.8,
      cam: push(1.0, 1.12, 0, 0, -20, 20),
      layers: [
        L(4, (c, t, col) => { // shelves of scrolls
          c.fillStyle = col;
          for (let r = 0; r < 5; r++) { c.fillRect(-1500, -500 + r * 190, 3000, 14); for (let i = 0; i < 46; i++) { const x = -1450 + i * 64 + (r % 2) * 30; c.beginPath(); c.ellipse(x, -520 + r * 190, 24, 24, 0, 0, Math.PI * 2); c.fill(); c.fillRect(x - 24, -545 + r * 190, 10, 44); } }
        }),
        L(1.2, (c, t) => { IA.candle(c, -620, 260, 1.4, t); IA.candle(c, 640, 250, 1.2, t + 3); }),
        L(1, (c, t, col, S) => {
          c.fillStyle = '#1a100a'; c.fillRect(-1300, 300, 2600, 600); // table
          const lift1 = smooth(at(S, 0.2), at(S, 0.32), t), lift2 = smooth(at(S, 0.5), at(S, 0.62), t);
          for (let i = 0; i < 6; i++) IA.leaf(c, -330, 250 - i * 14, 560, 92, null, 0);
          IA.leaf(c, -330, 250 - 6 * 14 - lift1 * 120, 560, 92, null, 0.25 * lift1 * (0.8 + 0.2 * Math.sin(t * 3)));
          for (let i = 0; i < 5; i++) IA.leaf(c, 360, 260 - i * 14, 520, 86, '#dcbf85', 0);
          IA.leaf(c, 360, 260 - 5 * 14 - lift2 * 120, 520, 86, '#dcbf85', 0.25 * lift2 * (0.8 + 0.2 * Math.sin(t * 3 + 1)));
        }),
      ],
      overlay: (c, t, S) => {
        motes(c, t, { n: 60, col: '#ffd08a', a: 0.35, size: 1.6, vx: 4, vy: -3 });
        text(c, 'VALMIKI RAMAYANA', 630, 700, { size: 40, col: C.GOLD2, track: 6, alpha: fade(t, 0.22, 1, S), weight: 800 });
        text(c, 'the oldest telling of the Rama story', 630, 750, { size: 24, col: '#d9c49b', alpha: fade(t, 0.22, 1, S), weight: 500 });
        text(c, 'RAMCHARITMANAS', 1320, 700, { size: 40, col: '#a9c6e0', track: 6, alpha: fade(t, 0.52, 1, S), weight: 800 });
        text(c, 'Goswami Tulsidas · begun 1574 CE', 1320, 750, { size: 24, col: '#c4d3df', alpha: fade(t, 0.52, 1, S), weight: 500 });
      },
    },
    // ===================================================================== 4. PANCHAVATI
    {
      id: 'panchavati', dur: 15.79, chapter: 'वाल्मीकि: पंचवटी और स्वर्ण मृग',
      text: 'शुरुआत वाल्मीकि से करते हैं। वनवास का समय है। पंचवटी में गोदावरी के किनारे एक पर्णकुटी है, जहाँ श्री राम, माता सीता और लक्ष्मण रहते हैं।',
      bg: both(DAY, sun(1400, 260, 700, '#f6c872', 0.5)), fog: '#e6d2a8', paperAmt: 1,
      cam: push(1.12, 1.0, 120, -40),
      layers: [
        L(9, (c, t, col) => { ridge(c, { seed: 7, y: 20, amp: 220, col }); }),
        L(5, (c, t, col) => { ridge(c, { seed: 8, y: 120, amp: 140, col }); cloud(c, -400, -300, 900, col, 3, 0.35); }),
        L(3, (c, t, col) => { forestBack(c, 11, 190, 380, col, t); }),
        L(2, (c, t, col) => { water(c, { y: 215, col: IA.mix(col, '#c9b48c', 0.5), line: '#f7ecd2', t, h: 120, n: 50 }); }),
        L(1, (c, t, col) => {
          ground(c, { y: 320, col, seed: 12, grass: 22, t });
          hut(c, 170, 330, 1.25, col);
          figure(c, Ram({ x: -330, y: 330, dir: 1, col, t, pose: { ra: [0.3, 0.4], la: [-0.05, 0.2] }, bow: 'back' }));
          figure(c, Sita({ x: -120, y: 330, dir: -1, col, t, pose: { ra: [0.35, 0.9 + 0.05 * Math.sin(t)], la: [-0.1, 0.3], head: 0.05 } }));
          figure(c, Lak({ x: 560, y: 330, dir: -1, col, t, pose: { ra: [0.05, 0.1], la: [0.6, 0.3] } }));
        }),
        L(0.55, (c, t, col) => { tree(c, -950, 600, 800, 33, col, t); ground(c, { y: 500, col, seed: 13, grass: 50, t, wave: 26 }); }),
      ],
      overlay: (c, t, S) => {
        label(c, t, at(S, 0.2), at(S, 0.95), ['PANCHAVATI', 'on the banks of the Godavari']);
        srcStamp(c, t, S, 0.08, ['VALMIKI RAMAYANA', 'ARANYA KANDA'], { col: '#8a5a12', untilF: 0.9 });
      },
    },
    // ===================================================================== 5. GOLDEN DEER
    {
      id: 'golden_deer', dur: 23.02,
      text: 'एक दिन कुटिया के पास एक अद्भुत हिरण दिखाई देता है। उसका शरीर सोने जैसा चमकता है और उस पर रत्नों जैसे बिंदु हैं। पर यह कोई हिरण नहीं। यह राक्षस मारीच है, जिसे रावण ने भेजा है, और जो माया से यह रूप धरकर आया है।',
      bg: both(DAY, sun(900, 300, 800, '#f3c46b', 0.45)), fog: '#e3cda0',
      cam: push(1.0, 1.2, 0, 60, 0, -30),
      layers: [
        L(6, (c, t, col) => ridge(c, { seed: 9, y: 60, amp: 200, col })),
        L(2.6, (c, t, col) => forestBack(c, 14, 230, 460, col, t)),
        L(1, (c, t, col, S) => {
          ground(c, { y: 330, col, seed: 15, grass: 24, t });
          const reveal = smooth(at(S, 0.62), at(S, 0.8), t);
          deer(c, 120 + Math.sin(t * 0.4) * 40, 340, 1.15, t, { glow: 50 + Math.sin(t * 3) * 15, spots: '#fff7d0', dir: -1 });
          if (reveal > 0) withAlpha(c, reveal * 0.55, (cc) => figure(cc, { kind: 'man', x: 150, y: 340, h: 420, dir: -1, col: '#160c08', t, pose: { ra: [0.6, 1.0], la: [0.4, 1.2], lean: 0.1 }, crown: 'small' }));
          figure(c, Sita({ x: -520, y: 330, dir: 1, col, t, pose: { ra: [1.25, 0.15], la: [-0.05, 0.4], head: -0.05 } }));
        }),
        L(0.5, (c, t, col) => { tree(c, 880, 620, 900, 41, col, t); tree(c, -960, 640, 700, 42, col, t); }),
      ],
      overlay: (c, t, S) => { motes(c, t, { n: 40, col: '#ffe9a0', a: 0.5 }); label(c, t, at(S, 0.62), at(S, 0.98), ['MARICHA', 'a rakshasa in disguise'], { accent: C.RED }); },
    },
    // ===================================================================== 6. CHASE
    {
      id: 'chase', dur: 18.19,
      text: 'सीता उस हिरण को पाना चाहती हैं। श्री राम उसके पीछे घने वन में जाते हैं और अंत में बाण चलाते हैं। मरते हुए मारीच राम की आवाज़ में पुकारता है: हा सीते! हा लक्ष्मण!',
      bg: both(DAY, sun(1500, 200, 900, '#e8a95a', 0.5)), fog: '#d9bf90',
      cam: (S) => push(1.05, 1.05, -200, -200 + S.dur * 150),
      layers: [
        L(5, (c, t, col) => ridge(c, { seed: 17, y: 60, amp: 220, col, x0: -1800, x1: 3500 })),
        L(2.4, (c, t, col) => forest(c, { seed: 18, x0: -1700, x1: 3600, y: 240, gap: 170, h: 440, col, t })),
        L(1, (c, t, col, S) => {
          ground(c, { y: 330, col, seed: 19, grass: 24, t, x0: -1700, x1: 3600 });
          const shot = at(S, 0.62), hit = t > shot + 0.35;
          const dx = lerp(150, 1000, smooth(0, shot, t)) + (hit ? 0 : 0);
          if (!hit) deer(c, dx + 200, 340, 1.05, t, { run: true, glow: 40, spots: '#fff7d0', speed: 11 });
          else withAlpha(c, 1 - smooth(shot + 0.35, shot + 1.6, t), (cc) => { cc.save(); cc.translate(dx + 200, 340); cc.rotate(-0.4 * smooth(shot + 0.35, shot + 1.0, t)); cc.translate(-(dx + 200), -340); deer(cc, dx + 200, 340, 1.05, t, { glow: 40, spots: '#fff7d0' }); cc.restore(); });
          const rx = lerp(-300, 560, smooth(0, shot, t));
          const running = t < shot - 0.3;
          figure(c, Ram({ x: rx, y: 330, dir: 1, col, t, bow: 'hand', bowAng: running ? 0 : 0.0, pose: running ? IA.run(t * 9) : { ra: [1.4, 0.2], la: [1.55, 0], lean: 0.05, rl: [0.35, 0], ll: [-0.3, 0], wind: 0.8 } }));
          if (t > shot && t < shot + 0.35) { const k = (t - shot) / 0.35; c.strokeStyle = C.INK; c.lineWidth = 4; c.beginPath(); c.moveTo(lerp(rx + 80, dx + 180, k), 220); c.lineTo(lerp(rx + 80, dx + 180, k) + 80, 220); c.stroke(); }
        }),
        L(0.5, (c, t, col) => { forest(c, { seed: 21, x0: -1700, x1: 4600, y: 700, gap: 700, h: 900, col, t }); }),
      ],
      overlay: (c, t, S) => { const a = fade(t, 0.72, 1.0, S); text(c, '“HA SITE! HA LAKSHMANA!”', W / 2, 180, { size: 58, col: '#2a0b06', track: 6, alpha: a, weight: 800 }); },
    },
    // ===================================================================== 7. LAKSHMAN LEAVES
    {
      id: 'lakshman_leaves', dur: 26.3,
      text: 'सीता घबरा जाती हैं और लक्ष्मण से जाने को कहती हैं। लक्ष्मण मना करते हैं, तो सीता उन्हें कठोर वचन कहती हैं। विवश होकर लक्ष्मण चले जाते हैं। ध्यान दीजिए, वाल्मीकि रामायण में यहाँ कोई लक्ष्मण रेखा नहीं खींची जाती। उसकी कहानी हम अगले अध्याय में खोलेंगे।',
      bg: both(DAY, sun(300, 300, 700, '#e8b46a', 0.35)), fog: '#e0c89c',
      cam: push(1.15, 1.0, 100, 0),
      layers: [
        L(6, (c, t, col) => ridge(c, { seed: 23, y: 50, amp: 200, col })),
        L(2.8, (c, t, col) => forestBack(c, 24, 220, 420, col, t)),
        L(1, (c, t, col, S) => {
          ground(c, { y: 330, col, seed: 25, grass: 22, t });
          hut(c, -380, 330, 1.2, col);
          const go = at(S, 0.38), walking = t > go;
          const lx = walking ? lerp(200, 1300, smooth(go, go + 7, t)) : 200;
          figure(c, Lak({ x: lx, y: 330, dir: walking ? 1 : -1, col, t, pose: walking ? IA.walk((t - go) * 6) : { ra: [0.3, 0.9], la: [0.1, 0.3], head: -0.1 } }));
          figure(c, Sita({ x: -80, y: 330, dir: 1, col, t, pose: walking ? { ra: [0.6, 0.2], la: [0.1, 0.9], head: 0.08 } : { ra: [1.0 + 0.2 * Math.sin(t * 2.5), 0.3], la: [-0.1, 0.4], head: 0.05, lean: 0.06 } }));
        }),
        L(0.55, (c, t, col) => { tree(c, 950, 620, 820, 51, col, t); ground(c, { y: 500, col, seed: 26, grass: 48, t, wave: 24 }); }),
      ],
      overlay: (c, t, S) => {
        srcStamp(c, t, S, 0.64, ['NO LAKSHMAN REKHA', 'IN VALMIKI’S TEXT'], { x: W / 2, y: 200, w: 640, h: 150, rot: -0.05, size: 44, size2: 30, lh: 52 });
      },
    },
    // ===================================================================== 8. THE ASCETIC
    {
      id: 'sadhu', dur: 19.13, chapter: 'रावण का छल',
      text: 'तभी एक संन्यासी कुटिया पर आता है। भगवा वस्त्र, हाथ में दंड और कमंडल। सीता उसे अतिथि मानकर आदर देती हैं, उसे आसन और भोजन देती हैं। पर वह संन्यासी रावण है।',
      bg: DUSK, fog: '#b66a48', ink: '#1a0c08', fogAmt: 0.8, paperAmt: 0.7,
      cam: push(1.0, 1.14, -80, 40),
      layers: [
        L(8, (c, t) => { sun(960, 560, 700, '#ffb070', 0.5)(c); }),
        L(5, (c, t, col) => ridge(c, { seed: 27, y: 100, amp: 180, col })),
        L(2.6, (c, t, col) => forestBack(c, 28, 240, 440, col, t)),
        L(1, (c, t, col, S) => {
          ground(c, { y: 330, col, seed: 29, grass: 22, t });
          hut(c, 420, 330, 1.2, col, '#f0a050');
          const sx = lerp(-900, -60, smooth(0, at(S, 0.45), t)), walking = t < at(S, 0.45);
          figure(c, { kind: 'sadhu', x: sx, y: 330, h: 330, dir: 1, col, t, pose: Object.assign(walking ? IA.walk(t * 4, 0.6) : {}, { lean: 0.22, ra: [0.9, 0.2], la: [0.5, 0.9] }) });
          figure(c, Sita({ x: 210, y: 330, dir: -1, col, t, pose: { ra: [0.7 + 0.2 * smooth(at(S, 0.5), at(S, 0.6), t), 0.6], la: [0.2, 0.9], head: 0.12, lean: 0.05 } }));
          const rev = smooth(at(S, 0.8), at(S, 0.95), t); // Ravana's true shadow looms behind
          if (rev > 0) withAlpha(c, rev * 0.5, (cc) => figure(cc, { kind: 'ravana', x: sx - 120, y: 340, h: 700, dir: 1, col: '#0a0403', t, pose: { ra: [0.6, 0.5], la: [0.3, 0.6] } }));
        }),
        L(0.55, (c, t, col) => { tree(c, -980, 640, 850, 61, col, t); }),
      ],
      overlay: (c, t, S) => motes(c, t, { n: 30, col: '#ffc080', a: 0.35 }),
    },
    // ===================================================================== 9. ABDUCTION (Valmiki)
    {
      id: 'abduction', dur: 19.61,
      text: 'रावण अपना असली रूप प्रकट करता है और सीता को बलपूर्वक अपने आकाशगामी रथ पर उठा ले जाता है। वाल्मीकि इस दृश्य को बिना किसी पर्दे के लिखते हैं। यहाँ रावण जिसे छूता है, वह स्वयं सीता हैं।',
      bg: RED, fog: '#8a3a26', ink: '#140604', fogAmt: 0.8, paperAmt: 0.6,
      cam: (S) => push(1.0, 1.08, -300, 300, 40, -40),
      shake: (t) => 3 * Math.max(0, Math.sin(t * 0.7)),
      layers: [
        L(10, (c, t, col) => { cloud(c, -600, -200, 1400, '#5c1f16', 7, 0.6); cloud(c, 700, 50, 1300, '#5c1f16', 8, 0.5); }),
        L(6, (c, t, col) => ridge(c, { seed: 31, y: 380, amp: 260, col })),
        L(1, (c, t, col, S) => {
          const k = t / S.dur, x = lerp(-900, 700, k), y = lerp(150, -200, k) + Math.sin(t * 1.3) * 12;
          for (let i = 0; i < 6; i++) cloud(c, x - 250 - i * 120, y + 30 + i * 8, 260, col, 40 + i, 0.25 * (1 - i / 6)); // trail
          chariot(c, x, y, 0.9, t, col);
          figure(c, { kind: 'ravana', x: x + 20, y: y - 20, h: 340, dir: 1, col, t, pose: { ra: [0.8, 0.5], la: [1.3, 0.2], wind: 1.5 } });
          figure(c, Sita({ x: x + 95, y: y - 24, h: 270, dir: -1, col, t, pose: { ra: [2.4, 0.4], la: [2.6, 0.2], lean: -0.25, head: -0.4, wind: 1.6 } }));
        }),
        L(0.45, (c, t) => { cloud(c, -300 + t * 20, 520, 1700, '#2c0c08', 9, 0.8); }),
      ],
      overlay: (c, t, S) => {
        motes(c, t, { n: 25, col: '#ffb080', a: 0.4, vx: 60, vy: 10 });
        srcStamp(c, t, S, 0.55, ['VALMIKI: RAVANA SEIZES', 'SITA HERSELF'], { x: 1430, y: 880, w: 640, size: 30, size2: 30, lh: 46, col: '#efcfb0' });
      },
    },
    // ===================================================================== 10. ASHOKA VATIKA
    {
      id: 'ashoka', dur: 16.03,
      text: 'लंका में सीता अशोक वाटिका में बंदी रहती हैं। रावण धमकाता है, लालच देता है, पर सीता अपने और रावण के बीच एक तिनका रखकर उससे बात करती हैं, और झुकती नहीं।',
      bg: NIGHT, fog: '#2a2640', ink: '#060509', paperAmt: 0.35, vignette: 0.7,
      cam: push(1.0, 1.15, 100, -40, 0, 20),
      layers: [
        L(12, (c, t) => { stars(c, t, 160, 4); moon(c, -500, -320, 46); }),
        L(4, (c, t, col) => city(c, { x: 200, y: 180, w: 2600, col, lights: '#f2a040', t, seed: 33 })),
        L(1, (c, t, col, S) => {
          ground(c, { y: 330, col, seed: 34, grass: 20, t });
          tree(c, -240, 340, 820, 71, col, t, '#c8402a');
          figure(c, Sita({ x: -160, y: 330, dir: 1, col, t, glow: 26, glowCol: '#c8c0e8', pose: IA.sit({ head: 0.35, lean: 0.12, ra: [0.9, 0.9], la: [0.7, 1.0] }) }));
          const rv = smooth(at(S, 0.25), at(S, 0.45), t);
          withAlpha(c, rv, (cc) => figure(cc, { kind: 'ravana', x: 520, y: 330, h: 420, dir: -1, col, t, pose: { ra: [0.9 + 0.2 * Math.sin(t * 2), 0.6], la: [0.2, 0.4] } }));
          c.strokeStyle = C.GOLD2; c.lineWidth = 3; c.globalAlpha = smooth(at(S, 0.55), at(S, 0.7), t); // the blade of grass
          c.shadowColor = C.GOLD2; c.shadowBlur = 14; c.beginPath(); c.moveTo(150, 330); c.quadraticCurveTo(140, 270, 162, 240); c.stroke(); c.globalAlpha = 1; c.shadowBlur = 0;
        }),
        L(0.5, (c, t, col) => { tree(c, 1180, 620, 800, 72, col, t, '#a0301f'); }),
      ],
      overlay: (c, t, S) => { motes(c, t, { n: 35, col: '#ffd27a', a: 0.6, size: 2 }); label(c, t, at(S, 0.1), at(S, 0.5), ['ASHOKA VATIKA', 'Lanka'], { accent: C.RED }); },
    },
    // ===================================================================== 11. WAR
    {
      id: 'war', dur: 11.66,
      text: 'फिर युद्ध होता है। वानर सेना समुद्र पर सेतु बाँधती है, और अंत में रावण श्री राम के बाण से मारा जाता है।',
      bg: RED, fog: '#93402a', ink: '#120504', paperAmt: 0.6,
      cam: push(1.0, 1.1, -200, 200),
      shake: (t) => 2 + 3 * Math.max(0, Math.sin(t * 1.5)),
      layers: [
        L(8, (c, t, col) => city(c, { x: 700, y: 120, w: 1400, col, lights: '#f07a30', t, seed: 35 })),
        L(4, (c, t, col) => { water(c, { y: 140, col: IA.mix(col, '#2a0c08', 0.3), line: '#e08a5a', t, h: 500, n: 80 }); }),
        L(2, (c, t, col, S) => { // the bridge with marching vanaras
          c.fillStyle = col; c.fillRect(-1700, 250, 2400, 26);
          for (let i = 0; i < 40; i++) { const x = ((i * 90 + t * 60) % 2400) - 1700; figure(c, { kind: 'vanara', x, y: 252, h: 130, dir: 1, col, t: t + i, seed: i, pose: IA.walk(t * 7 + i, 0.8) }); }
        }),
        L(1, (c, t, col, S) => {
          const fall = smooth(at(S, 0.6), at(S, 0.9), t);
          c.save(); c.translate(560, 380); c.rotate(fall * 1.2); c.translate(-560, -380);
          figure(c, { kind: 'ravana', x: 560, y: 380, h: 620, dir: -1, col, t, pose: { ra: [1.2 - fall, 0.4], la: [0.5, 0.3] } }); c.restore();
          const shot = at(S, 0.55); if (t > shot && t < shot + 0.4) { const k = (t - shot) / 0.4; c.strokeStyle = '#ffd890'; c.lineWidth = 6; c.shadowColor = '#ffd890'; c.shadowBlur = 20; c.beginPath(); c.moveTo(lerp(-700, 520, k), lerp(0, 60, k)); c.lineTo(lerp(-700, 520, k) - 160, lerp(0, 60, k) - 8); c.stroke(); c.shadowBlur = 0; }
          figure(c, Ram({ x: -620, y: 380, h: 420, dir: 1, col, t, pose: { ra: [1.45, 0.1], la: [1.55, 0], rl: [0.35, 0], ll: [-0.35, 0], wind: 1 } }));
        }),
      ],
      overlay: (c, t, S) => motes(c, t, { n: 50, col: '#ff9a50', a: 0.5, vx: 20, vy: -20 }),
    },
    // ===================================================================== 12. HARSH WORDS
    {
      id: 'harsh_words', dur: 22.75, chapter: 'वाल्मीकि: अग्नि परीक्षा',
      text: 'अब आता है वह क्षण, जो सदियों से पाठकों को बेचैन करता रहा है। युद्ध कांड में, सबके सामने, श्री राम सीता से कठोर वचन कहते हैं। वे कहते हैं कि यह युद्ध उन्होंने अपने कुल के सम्मान के लिए लड़ा, और सीता के चरित्र पर संदेह प्रकट करते हैं।',
      bg: grad([[0, '#1c1c28'], [0.6, '#4a4050'], [1, '#6a5a5a']]), fog: '#5a5262', ink: '#0a080c', paperAmt: 0.55,
      cam: push(1.0, 1.2, 0, 0, 0, 20),
      layers: [
        L(5, (c, t, col) => { for (let i = 0; i < 60; i++) figure(c, { kind: i % 3 ? 'vanara' : 'man', x: -1300 + i * 45, y: 180 + (i % 2) * 14, h: 170, dir: i % 2 ? 1 : -1, col, t: t + i, seed: i }); }),
        L(1, (c, t, col, S) => {
          ground(c, { y: 330, col, seed: 36, wave: 6 });
          figure(c, Ram({ x: 380, y: 330, h: 360, dir: -1, col, t, bow: 'back', pose: { ra: [0.9, 0.3], la: [0.0, 0.2], head: 0.05 } }));
          figure(c, Sita({ x: -320, y: 330, h: 300, dir: 1, col, t, pose: { ra: [0.5, 1.3], la: [0.3, 1.5], head: 0.45, lean: 0.08 } }));
        }),
      ],
      overlay: (c, t, S) => srcStamp(c, t, S, 0.25, ['VALMIKI RAMAYANA', 'YUDDHA KANDA'], { col: '#d7c6b0', untilF: 0.9 }),
    },
    // ===================================================================== 13. PYRE
    {
      id: 'pyre', dur: 21.72,
      text: 'सीता आहत होती हैं। वे लक्ष्मण से चिता तैयार करने को कहती हैं। फिर अग्नि से प्रार्थना करती हैं कि यदि मेरा मन कभी राम से विमुख न हुआ हो, तो अग्नि देव मेरी रक्षा करें। और वे प्रज्वलित अग्नि में प्रवेश कर जाती हैं।',
      bg: grad([[0, '#140c10'], [0.6, '#3a1c18'], [1, '#5a2a1c']]), fog: '#4a2a22', ink: '#070303', paperAmt: 0.45,
      cam: push(1.0, 1.15, -100, 60),
      layers: [
        L(5, (c, t, col) => { for (let i = 0; i < 50; i++) figure(c, { kind: i % 3 ? 'vanara' : 'man', x: -1300 + i * 55, y: 170, h: 160, dir: i % 2 ? 1 : -1, col, t: t + i, seed: i }); }),
        L(1, (c, t, col, S) => {
          ground(c, { y: 330, col, seed: 37, wave: 6 });
          const lit = smooth(at(S, 0.2), at(S, 0.4), t);
          IA.pyre(c, 330, 330, 360, '#140805');
          fire(c, 330, 280, 340, 430 * lit + 20, t, { intensity: 0.2 + 0.8 * lit, embers: 60 });
          figure(c, Lak({ x: -620, y: 330, dir: 1, col, t, pose: { head: 0.55, lean: 0.1, ra: [0.2, 0.9], la: [0.2, 1.0] } }));
          const go = at(S, 0.78), sx = lerp(-250, 280, smooth(go, S.dur + 1.0, t));
          const vis = 1 - smooth(S.dur - 0.5, S.dur + 0.8, t);
          withAlpha(c, vis, (cc) => figure(cc, Sita({ x: sx, y: 330, dir: 1, col, t, pose: t > go ? IA.walk((t - go) * 4, 0.55) : { ra: [0.9, 1.6], la: [0.9, 1.6], head: -0.2 } })));
        }),
      ],
      overlay: (c, t, S) => motes(c, t, { n: 40, col: '#ffa060', a: 0.5, vy: -30 }),
    },
    // ===================================================================== 14. AGNI
    {
      id: 'agni', dur: 35.04,
      text: 'तब स्वयं अग्नि देव प्रकट होते हैं। वे सीता को लेकर अग्नि से बाहर आते हैं, उन्हें निष्कलंक घोषित करते हैं, और राम को सौंप देते हैं। राम कहते हैं कि वे सीता की पवित्रता जानते थे, पर संसार के सामने यह प्रमाण आवश्यक था। ध्यान दीजिए, वाल्मीकि में सीता एक ही हैं। जिनका हरण हुआ, जिन्होंने लंका में कष्ट सहा, और जिन्होंने अग्नि में प्रवेश किया, वे सब एक ही सीता हैं।',
      bg: grad([[0, '#1a0c08'], [0.5, '#6a2414'], [1, '#c0602a']]), fog: '#7a3420', ink: '#0c0403', paperAmt: 0.4,
      cam: push(1.15, 1.0, 0, 0, -30, 0),
      layers: [
        L(1.3, (c, t, col, S) => { ground(c, { y: 330, col: '#1a0805', seed: 61, wave: 6 }); IA.pyre(c, 0, 330, 420, '#120604'); fire(c, 0, 290, 520, 620, t, { intensity: 1, embers: 90 }); }),
        L(1, (c, t, col, S) => {
          const rise = smooth(0, at(S, 0.25), t), step = smooth(at(S, 0.28), at(S, 0.5), t);
          withAlpha(c, rise, (cc) => figure(cc, { kind: 'agni', x: -40 + step * -80, y: 330 - (1 - rise) * 120, h: 480, dir: 1, col: '#ffb45a', glow: 50, glowCol: '#ff8a30', t, pose: { ra: [1.0, 0.2], la: [0.3, 0.5] } }));
          withAlpha(c, rise, (cc) => figure(cc, Sita({ x: 150 + step * 160, y: 330 - (1 - rise) * 100, dir: 1, col: '#1a0a05', glow: 30, glowCol: '#ffcf70', t, pose: { ra: [-0.3, 0.1], la: [0.3, 0.9], head: 0.1 } })));
        }),
        L(0.8, (c, t, col, S) => figure(c, Ram({ x: 700, y: 360, h: 440, dir: -1, col, t, bow: 'back', pose: { ra: [0.4, 0.4], la: [0.1, 0.3] } }))),
      ],
      overlay: (c, t, S) => {
        motes(c, t, { n: 60, col: '#ffb060', a: 0.5, vy: -40 });
        quote(c, t, at(S, 0.62), S.dur, 'IN VALMIKI, THERE IS ONLY ONE SITA', 'the one taken, the one who suffered, the one who walked into fire', { col: C.GOLD2 });
      },
    },
    // ===================================================================== 15. TIMELINE
    {
      id: 'timeline', dur: 30.84, chapter: 'कथा कैसे बदली: पुराण और अध्यात्म रामायण',
      text: 'अब इसी कथा को सदियों आगे चलकर देखिए। बीच के समय में कुछ ग्रंथों में एक नया विचार दिखने लगता है। कूर्म पुराण में अग्नि देव असली सीता को अपने पास छिपा लेते हैं और रावण के सामने एक माया सीता छोड़ देते हैं। अध्यात्म रामायण में यही योजना स्वयं श्री राम बनाते हैं। और फिर तुलसीदास इसे घर घर तक पहुँचा देते हैं।',
      bg: DARK, fog: '#3a2a1c', paperAmt: 0.5, vignette: 0.7,
      cam: (S) => push(1.02, 1.0, -100, 100),
      layers: [
        L(1, (c, t, col, S) => {
          const unroll = smooth(0, 2.2, t), x0 = -1000, x1 = lerp(x0, 1000, unroll);
          c.fillStyle = '#e6d4ac'; c.fillRect(x0, -170, x1 - x0, 340);
          c.fillStyle = 'rgba(120,80,40,0.25)'; for (let x = x0; x < x1; x += 7) c.fillRect(x, -170, 1, 340 * IA.hash(x));
          c.fillStyle = '#4a2c16'; c.fillRect(x0 - 24, -200, 30, 400); c.fillRect(x1 - 6, -200, 30, 400);
          c.strokeStyle = '#5a3a1e'; c.lineWidth = 4; c.beginPath(); c.moveTo(x0 + 40, 0); c.lineTo(x1 - 30, 0); c.stroke();
          const nodes = [[-720, 0.05, C.GOLD, 'VALMIKI RAMAYANA', 'one Sita, taken herself'], [-240, 0.3, '#5d86a8', 'KURMA PURANA', 'Agni hides the real Sita'], [240, 0.5, '#5d86a8', 'ADHYATMA RAMAYANA', 'Rama plans the illusion'], [720, 0.72, '#5d86a8', 'RAMCHARITMANAS', 'Tulsidas · 1574 CE']];
          for (const [x, f, cl, a, b] of nodes) {
            if (x > x1 - 40) continue;
            const on = smooth(at(S, f), at(S, f) + 0.7, t);
            const g = c.createRadialGradient(x, 0, 0, x, 0, 160); g.addColorStop(0, IA.rgba(cl, 0.5 * on)); g.addColorStop(1, IA.rgba(cl, 0));
            c.fillStyle = g; c.fillRect(x - 160, -160, 320, 320);
            c.fillStyle = on > 0.5 ? cl : '#5a3a1e'; c.beginPath(); c.arc(x, 0, 18 + 6 * on, 0, Math.PI * 2); c.fill();
            text(c, a, x, -80, { size: 34, col: '#2a1608', weight: 800, track: 3, alpha: 0.35 + 0.65 * on });
            text(c, b, x, 80, { size: 26, col: '#5a3a1e', weight: 500, alpha: on });
          }
        }),
      ],
      overlay: (c, t) => { motes(c, t, { n: 40, col: '#ffd08a', a: 0.3 }); text(c, 'GOLD = ORIGINAL TEXT   ·   BLUE = LATER TEXTS', W / 2, 960, { size: 24, col: '#cdb88f', track: 4, alpha: smooth(2, 3, t), weight: 600 }); },
    },
    // ===================================================================== 16. MANAS: THE INSTRUCTION
    {
      id: 'manas_instruction', dur: 20.09, chapter: 'रामचरितमानस: छाया सीता',
      text: 'रामचरितमानस के अरण्य कांड में, स्वर्ण मृग के आने से पहले ही, श्री राम एकांत में सीता से कहते हैं: तुम्ह पावक महुँ करहु निवासा, जौ लगि करौं निसाचर नासा। यानी, जब तक मैं राक्षसों का नाश करूँ, तब तक तुम अग्नि में निवास करो।',
      bg: both(grad([[0, '#1a2030'], [0.6, '#3a3a52'], [1, '#5a4a50']]), sun(960, 700, 600, '#ffa050', 0.35)), fog: '#4a4a62', ink: '#08080e', paperAmt: 0.5,
      cam: push(1.0, 1.18, 60, 0, 0, 30),
      layers: [
        L(10, (c, t) => { stars(c, t, 100, 7); moon(c, 500, -300, 40); }),
        L(4, (c, t, col) => forestBack(c, 43, 220, 460, col, t)),
        L(1, (c, t, col, S) => {
          ground(c, { y: 330, col, seed: 44, grass: 20, t });
          hut(c, -700, 330, 1.1, col, '#f0a050');
          fire(c, 0, 330, 120, 150, t, { intensity: 0.9, embers: 20 });
          figure(c, Ram({ x: -260, y: 330, dir: 1, col, t, bow: 'back', pose: { ra: [0.9 + 0.1 * Math.sin(t * 1.5), 0.5], la: [0.1, 0.3] } }));
          figure(c, Sita({ x: 250, y: 330, dir: -1, col, t, pose: { ra: [0.4, 1.4], la: [0.3, 1.5], head: 0.2 } }));
        }),
      ],
      overlay: (c, t, S) => {
        quote(c, t, at(S, 0.42), S.dur, 'tumha pāvaka mahũ karahu nivāsā · jau lagi karau̐ nisācara nāsā', '“Dwell within the fire, until I destroy the demons.”', { size: 40, col: '#bcd4ea' });
        srcStamp(c, t, S, 0.08, ['RAMCHARITMANAS', 'ARANYA KAND'], { col: '#9cc0de', untilF: 0.4 });
      },
    },
    // ===================================================================== 17. INTO THE FIRE, THE REFLECTION REMAINS
    {
      id: 'into_fire', dur: 19.18,
      text: 'सीता प्रभु के चरणों को हृदय में रखकर अग्नि में समा जाती हैं, और वहाँ अपना प्रतिबिंब छोड़ जाती हैं। वैसा ही रूप, वैसा ही शील, वैसी ही विनम्रता। तुलसीदास लिखते हैं कि यह रहस्य लक्ष्मण भी नहीं जानते थे।',
      bg: both(grad([[0, '#161a28'], [0.6, '#30304a'], [1, '#4a3c44']]), sun(960, 760, 700, '#ff9a40', 0.45)), fog: '#44445c', ink: '#07070c', paperAmt: 0.45,
      cam: push(1.1, 1.25, 0, 40, 0, 40),
      layers: [
        L(4, (c, t, col, S) => { forestBack(c, 45, 220, 460, col, t); figure(c, Lak({ x: -900, y: 200, h: 230, dir: 1, col: IA.mix(col, '#000', 0.2), t, pose: IA.walk(t * 3, 0.4) })); }),
        L(1, (c, t, col, S) => {
          ground(c, { y: 330, col, seed: 46, grass: 18, t });
          const into = smooth(at(S, 0.05), at(S, 0.35), t), rose = smooth(at(S, 0.3), at(S, 0.45), t);
          fire(c, 60, 330, 200 + rose * 120, 200 + rose * 320, t, { intensity: 1, embers: 40 });
          golden(c, Sita({ x: lerp(-180, 60, into), y: 330 - rose * 40, dir: 1, t, pose: into < 1 ? IA.walk(t * 3.5, 0.5) : { ra: [0.9, 1.6], la: [0.9, 1.6] } }), 1 - smooth(at(S, 0.38), at(S, 0.5), t));
          const g = smooth(at(S, 0.42), at(S, 0.62), t);
          ghost(c, Sita({ x: -180, y: 330, dir: 1, t, pose: { ra: [0.2, 0.5], la: [0.1, 0.5], head: 0.1 } }), 0.65 * g);
        }),
      ],
      overlay: (c, t, S) => {
        motes(c, t, { n: 50, col: '#ffd890', a: 0.5, vy: -20 });
        label(c, t, at(S, 0.5), at(S, 0.98), ['PRATIBIMBA', 'the reflection: same form, same grace'], { accent: '#8fb0cc' });
      },
    },
    // ===================================================================== 18. THE SHADOW IS TAKEN
    {
      id: 'shadow_taken', dur: 19.25,
      text: 'इसके बाद स्वर्ण मृग, लक्ष्मण का जाना, संन्यासी का आना, सब कुछ वैसा ही होता है। पर जिसे रावण उठाकर ले जाता है, वह सीता का प्रतिबिंब है। असली सीता तो पूरे समय अग्नि में सुरक्षित हैं।',
      bg: RED, fog: '#7a3424', ink: '#120504', paperAmt: 0.55,
      cam: push(1.0, 1.1, -200, 200, 30, -30),
      layers: [
        L(9, (c, t) => { cloud(c, -500, -200, 1400, '#5c1f16', 11, 0.5); }),
        L(6, (c, t, col) => ridge(c, { seed: 47, y: 380, amp: 240, col })),
        L(1, (c, t, col, S) => {
          const k = t / S.dur, x = lerp(-800, 500, k), y = lerp(80, -200, k) + Math.sin(t * 1.3) * 10;
          for (let i = 0; i < 6; i++) cloud(c, x - 250 - i * 120, y + 30 + i * 8, 260, col, 60 + i, 0.25 * (1 - i / 6));
          chariot(c, x, y, 0.85, t, col);
          figure(c, { kind: 'ravana', x: x + 20, y: y - 20, h: 320, dir: 1, col, t, pose: { ra: [0.8, 0.5], la: [1.3, 0.2], wind: 1.5 } });
          ghost(c, Sita({ x: x + 90, y: y - 22, h: 255, dir: -1, t, pose: { ra: [2.4, 0.4], la: [2.6, 0.2], lean: -0.25, head: -0.4, wind: 1.6 } }), 0.7);
        }),
        L(0.7, (c, t, col, S) => { // inset: the real Sita, safe in the fire
          const a = smooth(at(S, 0.55), at(S, 0.7), t);
          withAlpha(c, a, (cc) => { fire(cc, -560, 420, 240, 320, t, { intensity: 1, embers: 30 }); golden(cc, Sita({ x: -560, y: 400, h: 220, dir: 1, t, pose: IA.sit({ ra: [0.9, 1.6], la: [0.9, 1.6] }) }), 0.9); });
        }),
      ],
      overlay: (c, t, S) => { label(c, t, at(S, 0.6), at(S, 0.98), ['THE REAL SITA', 'safe within Agni'], { accent: C.GOLD, x: 110, y: 120 }); },
    },
    // ===================================================================== 19. MANAS: THE FIRE RETURNS HER
    {
      id: 'manas_return', dur: 27.24,
      text: 'और लंका कांड में, जब सीता अग्नि में प्रवेश करती हैं, तो तुलसीदास के अनुसार प्रतिबिंब और लोक का कलंक, दोनों उस प्रचंड अग्नि में जल जाते हैं। और अग्नि से वही असली सीता बाहर आती हैं, जिन्हें राम ने अग्नि को सौंपा था। यहाँ अग्नि परीक्षा, परीक्षा नहीं रह जाती। वह एक अदला बदली बन जाती है।',
      bg: grad([[0, '#160a08'], [0.5, '#5a2014'], [1, '#b0582a']]), fog: '#6a3020', ink: '#0c0403', paperAmt: 0.4,
      cam: push(1.0, 1.2, 0, 0, 0, -20),
      layers: [
        L(1.2, (c, t, col, S) => { ground(c, { y: 330, col: '#1a0805', seed: 62, wave: 6 }); IA.pyre(c, 0, 330, 420, '#120604'); fire(c, 0, 290, 520, 580, t, { intensity: 1, embers: 80 }); }),
        L(1, (c, t, col, S) => {
          const burn = smooth(at(S, 0.2), at(S, 0.45), t);
          ghost(c, Sita({ x: lerp(-420, -40, smooth(0, at(S, 0.2), t)), y: 330, dir: 1, t, pose: t < at(S, 0.2) ? IA.walk(t * 3.5, 0.5) : { ra: [0.9, 1.6], la: [0.9, 1.6] } }), 0.7 * (1 - burn));
          if (burn > 0 && burn < 1) { const r = rng(9); c.fillStyle = '#c8d8e6'; for (let i = 0; i < 80; i++) { const ph = burn + r() * 0.3; c.globalAlpha = (1 - burn) * 0.8; c.fillRect(-60 + (r() - 0.5) * 120 + ph * (r() - 0.5) * 200, 300 - r() * 300 - ph * 300, 3, 3); } c.globalAlpha = 1; }
          const out = smooth(at(S, 0.5), at(S, 0.7), t);
          golden(c, Sita({ x: lerp(0, 260, out), y: 330, dir: 1, t, pose: { ra: [0.1, 0.5], la: [0.2, 0.9], head: 0.05 } }), out);
        }),
      ],
      overlay: (c, t, S) => {
        motes(c, t, { n: 60, col: '#ffb060', a: 0.5, vy: -40 });
        srcStamp(c, t, S, 0.08, ['RAMCHARITMANAS', 'LANKA KAND'], { col: '#9cc0de', untilF: 0.45 });
        quote(c, t, at(S, 0.78), S.dur, 'NOT A TEST, BUT AN EXCHANGE', null, { col: C.GOLD2, size: 52 });
      },
    },
    // ===================================================================== 20. WHY
    {
      id: 'why', dur: 37.34, chapter: 'यह बदलाव क्यों आया?',
      text: 'यह बदलाव क्यों आया? भक्ति परंपरा में सीता केवल एक राजकुमारी नहीं, स्वयं लक्ष्मी हैं, जगत की माता। भक्तों के मन में दो प्रश्न थे। क्या कोई राक्षस सचमुच जगन्माता को छू सकता है? और क्या राम सचमुच उन पर संदेह कर सकते हैं? छाया सीता की कथा इन दोनों प्रश्नों का उत्तर देती है। देवी कभी रावण के हाथ नहीं आईं, और राम ने कभी संदेह नहीं किया। उन्होंने केवल अपनी लीला पूरी की।',
      bg: grad([[0, '#0e0a14'], [0.6, '#2a1c2a'], [1, '#3a2a2a']]), fog: '#3a2a38', ink: '#060408', paperAmt: 0.4, vignette: 0.75,
      cam: push(1.0, 1.15, 0, 0, 20, 0),
      layers: [
        L(3, (c, t) => { c.save(); c.globalCompositeOperation = 'lighter'; for (let i = 0; i < 36; i++) { const a = (i / 36) * Math.PI * 2 + t * 0.05; c.strokeStyle = 'rgba(240,190,90,0.10)'; c.lineWidth = 14; c.beginPath(); c.moveTo(0, -60); c.lineTo(Math.cos(a) * 1600, -60 + Math.sin(a) * 1600); c.stroke(); } c.restore(); }),
        L(1, (c, t, col, S) => {
          const halo = c.createRadialGradient(0, -80, 40, 0, -80, 330); halo.addColorStop(0, 'rgba(255,215,120,0.55)'); halo.addColorStop(0.7, 'rgba(255,190,90,0.18)'); halo.addColorStop(1, 'rgba(255,190,90,0)');
          c.fillStyle = halo; c.fillRect(-400, -460, 800, 800);
          c.strokeStyle = 'rgba(255,220,140,0.8)'; c.lineWidth = 4; c.beginPath(); c.arc(0, -80, 300, 0, Math.PI * 2); c.stroke();
          lotus(c, 0, 250, 1.3, '#c97a6a', '#e8a890');
          golden(c, Sita({ x: -30, y: 250, h: 360, dir: 1, t, pose: IA.sit({ ra: [1.0, 1.4], la: [0.6, 1.8], head: 0 }) }), 1);
          const reach = smooth(at(S, 0.3), at(S, 0.5), t), recoil = smooth(at(S, 0.52), at(S, 0.6), t);
          withAlpha(c, 0.85 * (1 - smooth(at(S, 0.7), at(S, 0.85), t)), (cc) => figure(cc, { kind: 'ravana', x: 900 - reach * 380 + recoil * 120, y: 380, h: 640, dir: -1, col: '#050205', t, pose: { ra: [1.5 - recoil * 0.6, 0.0], la: [0.4, 0.4], lean: 0.2 - recoil * 0.2 } }));
          if (recoil > 0 && recoil < 1) { c.strokeStyle = `rgba(255,230,160,${1 - recoil})`; c.lineWidth = 10; c.beginPath(); c.arc(0, -80, 300 + recoil * 60, -0.6, 0.6); c.stroke(); }
        }),
      ],
      overlay: (c, t, S) => { motes(c, t, { n: 60, col: '#ffe0a0', a: 0.5 }); label(c, t, at(S, 0.08), at(S, 0.3), ['SITA AS LAKSHMI', 'the view of the bhakti tradition'], { accent: C.GOLD }); },
    },
    // ===================================================================== 21. DRAUPADI
    {
      id: 'draupadi', dur: 25.92, chapter: 'छाया सीता का आगे क्या हुआ?',
      text: 'कहानी यहीं नहीं रुकती। ब्रह्मवैवर्त पुराण में छाया सीता का आगे का जीवन भी बताया गया है। वहाँ वे कठोर तपस्या करती हैं, और अगले युग में यज्ञ की अग्नि से द्रौपदी बनकर जन्म लेती हैं। यानी वह प्रतिबिंब, जिसने रामायण में दुख सहा, महाभारत की सबसे बड़ी नायिकाओं में से एक बन गया।',
      bg: grad([[0, '#121420'], [0.6, '#2e2a3c'], [1, '#4a3a3a']]), fog: '#3e3a50', ink: '#07060c', paperAmt: 0.45,
      cam: (S) => push(1.05, 1.05, -520, 520),
      layers: [
        L(6, (c, t, col) => ridge(c, { seed: 51, y: 120, amp: 220, col, x0: -2000, x1: 2000 })),
        L(1, (c, t, col, S) => {
          ground(c, { y: 330, col, seed: 52, grass: 18, t, x0: -2000, x1: 2000 });
          tree(c, -760, 340, 760, 81, col, t);
          ghost(c, Sita({ x: -560, y: 330, dir: 1, t, pose: IA.sit({ ra: [0.8, 1.7], la: [0.7, 1.8], head: 0.1 }) }), 0.7 * (1 - smooth(at(S, 0.5), at(S, 0.62), t)));
          const lit = smooth(at(S, 0.38), at(S, 0.5), t);
          c.fillStyle = col; c.fillRect(480, 300, 280, 34); // vedi
          fire(c, 620, 300, 200, 160 + lit * 340, t, { intensity: 0.5 + 0.5 * lit, embers: 50 });
          const rise = smooth(at(S, 0.5), at(S, 0.72), t);
          withAlpha(c, rise, (cc) => figure(cc, Object.assign(Sita({ x: 620, y: 300 - (1 - rise) * 80, h: 330, dir: -1, t, col: '#1a0806', glow: 40, glowCol: '#ff9a40', pose: { ra: [0.2, 0.4], la: [0.1, 0.6] } }), { kind: 'lady', veil: false, crown: 'small' })));
        }),
      ],
      overlay: (c, t, S) => {
        label(c, t, at(S, 0.1), at(S, 0.45), ['BRAHMAVAIVARTA PURANA', 'the later life of the shadow Sita'], { accent: '#8fb0cc' });
        label(c, t, at(S, 0.55), at(S, 0.98), ['DRAUPADI', 'born from the sacrificial fire'], { accent: C.EMBER, x: 1110 });
      },
    },
    // ===================================================================== 22. HELEN
    {
      id: 'helen', dur: 31.25, chapter: 'यूनान की छाया हेलेन',
      text: 'और सबसे अद्भुत बात। लगभग यही विचार भारत से हज़ारों किलोमीटर दूर, प्राचीन यूनान में भी मिलता है। ट्रॉय की हेलेन की कथा में, कवि स्टेसिकोरस और नाटककार यूरिपिडीज़ कहते हैं कि असली हेलेन कभी ट्रॉय गई ही नहीं। देवताओं ने हवा से उसका एक प्रतिरूप बनाया। दस वर्ष का पूरा युद्ध उसी छाया के लिए लड़ा गया, जबकि असली हेलेन मिस्र में सुरक्षित थी।',
      bg: both(DAY, sun(960, 300, 900, '#f0c070', 0.35)), fog: '#d8c49c',
      cam: (S) => push(1.0, 1.0, -700, 700),
      layers: [
        L(6, (c, t, col) => { ridge(c, { seed: 55, y: 60, amp: 160, col, x0: -2200, x1: 2200 }); }),
        L(3, (c, t, col) => { water(c, { y: 220, col: IA.mix(col, '#a89878', 0.4), line: '#f6ecd6', t, x0: -2200, x1: 2200, h: 700, n: 90 }); IA.ship(c, -200, 240, 0.5, col, t); IA.ship(c, 40, 250, 0.45, col, t + 2); IA.ship(c, 260, 236, 0.42, col, t + 4); }),
        L(1, (c, t, col, S) => {
          c.fillStyle = col; // Troy walls (left)
          c.fillRect(-1700, 60, 820, 300); for (let x = -1700; x < -880; x += 60) c.fillRect(x, 30, 34, 40);
          IA.columns(c, -1500, 60, 5, 110, 200, col);
          ghost(c, Object.assign(Sita({ x: -1000, y: 60, h: 280, dir: 1, t }), { kind: 'lady', veil: true }), 0.45 + 0.1 * Math.sin(t * 2));
          for (let i = 0; i < 10; i++) cloud(c, -1000 + Math.sin(t + i) * 30, -140 + i * 18 - (t * 10) % 40, 90, GHOST, 90 + i, 0.15);
          // Egypt (right)
          ground(c, { y: 330, col, seed: 56, wave: 8, x0: 600, x1: 2200 });
          IA.pyramids(c, 1350, 330, col); IA.palm(c, 820, 340, 380, col, t); IA.palm(c, 1900, 340, 420, col, t);
          golden(c, Object.assign(Sita({ x: 1180, y: 330, h: 300, dir: -1, t }), { kind: 'lady', veil: true }), 1);
        }),
      ],
      overlay: (c, t, S) => {
        label(c, t, at(S, 0.15), at(S, 0.45), ['HELEN OF TROY', 'Stesichorus (c. 600 BCE) · Euripides, Helen (412 BCE)'], { w: 860 });
        label(c, t, at(S, 0.55), at(S, 0.82), ['TROY: AN EIDOLON', 'a phantom made of air'], { accent: '#8fb0cc' });
        label(c, t, at(S, 0.8), at(S, 0.99), ['EGYPT: THE REAL HELEN', 'kept safe through the war'], { accent: C.GOLD, x: 1110 });
      },
    },
    // ===================================================================== 23. TWO SITAS
    {
      id: 'two_sitas', dur: 34.61, chapter: 'इस कथा की सीख',
      text: 'दो सभ्यताएँ, दो नायिकाएँ, और एक ही विचार। जब कोई कथा लोगों के हृदय के बहुत निकट होती है, तो वे उसके सबसे पीड़ादायक हिस्से के साथ जीने का रास्ता खोजते हैं। वाल्मीकि की सीता अपना दुख स्वयं सहती हैं और अपनी पवित्रता स्वयं सिद्ध करती हैं। तुलसीदास की सीता को वह दुख छू भी नहीं पाता। दोनों अपनी जगह सच्ची हैं, क्योंकि दोनों अपने समय की आस्था की कहानी कहती हैं।',
      bg: DARK, fog: '#2a1c14', paperAmt: 0.35, vignette: 0.8,
      cam: push(1.12, 1.0),
      layers: [
        L(1.4, (c, t) => { fire(c, -480, 420, 700, 420, t, { intensity: 0.7, embers: 40 }); c.save(); c.globalCompositeOperation = 'lighter'; const g = c.createRadialGradient(480, 0, 0, 480, 0, 600); g.addColorStop(0, 'rgba(255,210,120,0.35)'); g.addColorStop(1, 'rgba(255,210,120,0)'); c.fillStyle = g; c.fillRect(-120, -600, 1200, 1200); c.restore(); }),
        L(1, (c, t, col, S) => {
          c.strokeStyle = 'rgba(230,210,170,0.25)'; c.lineWidth = 2; c.beginPath(); c.moveTo(0, -500); c.lineTo(0, 500); c.stroke();
          figure(c, Sita({ x: -330, y: 360, h: 460, dir: 1, col: '#050302', t, glow: 22, glowCol: '#ff8a40', pose: { ra: [0.2, 0.4], la: [-0.1, 0.6], head: -0.05 } }));
          golden(c, Sita({ x: 330, y: 360, h: 460, dir: -1, t, pose: { ra: [0.2, 0.4], la: [-0.1, 0.6], head: -0.05 } }), 1);
        }),
      ],
      overlay: (c, t, S) => {
        text(c, 'VALMIKI', 560, 150, { size: 48, col: '#e8a070', track: 12, weight: 800, alpha: smooth(0.5, 1.5, t) });
        text(c, 'bears it, and proves it herself', 560, 205, { size: 26, col: '#d9c49b', alpha: smooth(at(S, 0.45), at(S, 0.5), t), weight: 500 });
        text(c, 'TULSIDAS', 1360, 150, { size: 48, col: C.GOLD2, track: 12, weight: 800, alpha: smooth(0.5, 1.5, t) });
        text(c, 'is never touched by it', 1360, 205, { size: 26, col: '#e8d6a8', alpha: smooth(at(S, 0.6), at(S, 0.65), t), weight: 500 });
      },
    },
    // ===================================================================== 24. OUTRO
    {
      id: 'outro', dur: 22.42, chapter: 'अगला अध्याय', min: 14,
      text: 'आपको किस सीता की कथा अधिक गहरी लगती है, वाल्मीकि की या तुलसीदास की? कमेंट में ज़रूर लिखें। अगले अध्याय में हम खोलेंगे लक्ष्मण रेखा का रहस्य, जो वाल्मीकि रामायण में है ही नहीं। The Inked Archive को सब्सक्राइब करें। जय सिया राम।', pad: 3,
      bg: DARK, fog: '#2c1d14', ink: '#0a0604', paperAmt: 0.45, vignette: 0.8,
      cam: push(1.15, 1.0, 0, 0, 20, 0),
      layers: [
        L(1.2, (c, t) => { IA.candle(c, -700, 300, 1.5, t); IA.candle(c, 700, 300, 1.5, t + 2); }),
        L(1, (c, t, col, S) => {
          c.fillStyle = '#1a100a'; c.fillRect(-1300, 330, 2600, 600);
          const close = smooth(at(S, 0.75), at(S, 0.85), t);
          for (let i = 0; i < 7; i++) IA.leaf(c, 0, 320 - i * 14, 620, 96, null, 0);
          IA.leaf(c, 0, 320 - 7 * 14 - (1 - close) * 110, 620, 96, null, 0.2 * (1 - close));
        }),
      ],
      overlay: (c, t, S) => {
        motes(c, t, { n: 60, col: '#ffd08a', a: 0.35 });
        text(c, 'WHICH SITA SPEAKS TO YOU?', W / 2, 190, { size: 60, col: '#f1e3c2', track: 8, weight: 800, alpha: fade(t, 0.02, 0.42, S) });
        text(c, 'VALMIKI  or  TULSIDAS  · tell us in the comments', W / 2, 260, { size: 30, col: '#d9c49b', track: 2, weight: 500, alpha: fade(t, 0.05, 0.42, S) });
        text(c, 'NEXT IN THE ARCHIVE', W / 2, 170, { size: 30, col: C.GOLD, track: 10, weight: 700, alpha: fade(t, 0.42, 0.74, S) });
        text(c, 'THE LAKSHMAN REKHA', W / 2, 250, { size: 80, col: '#f1e3c2', track: 8, weight: 800, alpha: fade(t, 0.44, 0.74, S), shadow: 'rgba(0,0,0,.7)' });
        text(c, 'THE INKED ARCHIVE', W / 2, 200, { size: 72, col: '#f1e3c2', track: 14, weight: 800, alpha: smooth(at(S, 0.76), at(S, 0.82), t) });
        text(c, 'Every era leaves a story behind.', W / 2, 270, { size: 30, col: '#d9c49b', track: 2, weight: 500, alpha: smooth(at(S, 0.8), at(S, 0.86), t) });
        const sa = smooth(at(S, 0.78), at(S, 0.84), t);
        if (sa > 0) { c.save(); c.globalAlpha = sa; c.fillStyle = '#a3261b'; IA.roundRect(c, W / 2 - 170, 860, 340, 80, 40); c.fill(); text(c, 'SUBSCRIBE', W / 2, 900, { size: 36, col: '#fff', track: 6, weight: 800 }); c.restore(); }
      },
    },
  ];

  // ---------------------------------------------------------------- thumbnail
  IA.thumbnail = () => {
    const cv = document.createElement('canvas'); cv.width = 1280; cv.height = 720; const c = cv.getContext('2d');
    c.scale(1280 / W, 720 / H);
    DARK(c);
    c.save(); c.translate(W / 2, H / 2);
    fire(c, -420, 540, 900, 600, 3.3, { intensity: 1, embers: 60 });
    figure(c, Sita({ x: -360, y: 540, h: 900, dir: 1, col: '#050302', t: 2, glow: 30, glowCol: '#ff8a40', pose: { head: -0.05, ra: [0.1, 0.4], la: [-0.1, 0.5] } }));
    withAlpha(c, 0.7, (cc) => figure(cc, Sita({ x: 360, y: 540, h: 900, dir: -1, t: 2, col: GHOST, glow: 40, glowCol: GHOST_GLOW, pose: { head: -0.05, ra: [0.1, 0.4], la: [-0.1, 0.5] } })));
    c.restore();
    c.globalCompositeOperation = 'multiply'; c.globalAlpha = 0.35; c.drawImage(IA.paper(), 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over';
    text(c, 'REAL', 470, 140, { size: 150, col: '#ffcf70', weight: 900, track: 6, shadow: '#000', blur: 30 });
    text(c, 'OR', W / 2, 140, { size: 70, col: '#f1e3c2', weight: 800, shadow: '#000', blur: 30 });
    text(c, 'SHADOW?', 1440, 140, { size: 150, col: GHOST_GLOW, weight: 900, track: 6, shadow: '#000', blur: 30 });
    return cv.toDataURL('image/png');
  };
})();
