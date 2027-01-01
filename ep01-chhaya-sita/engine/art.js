// The Inked Archive — ink-silhouette art library
(function () {
  const { TAU, W, H } = IA;
  const { noise, fbm, rng, clamp, lerp, C } = IA;
  const sin = Math.sin, cos = Math.cos;

  // ======================================================================
  // FIGURES
  // ======================================================================
  const POSE = {
    hx: 0, hy: 0.5, lean: 0, head: 0,
    ra: [0.08, 0.1], la: [-0.06, 0.12],      // near arm / far arm: [shoulder, elbow] radians from hanging-down, + = forward
    rl: [0.04, 0], ll: [-0.04, 0],            // near leg / far leg: [hip, knee]
    wind: 0.4,
  };
  IA.POSE = POSE;

  IA.walk = (ph, amp = 1) => {
    const s = sin(ph), s2 = sin(ph + Math.PI);
    return {
      rl: [0.36 * s * amp, -0.6 * Math.max(0, cos(ph)) * amp],
      ll: [0.36 * s2 * amp, -0.6 * Math.max(0, cos(ph + Math.PI)) * amp],
      ra: [-0.32 * s * amp, 0.25 + 0.15 * amp], la: [-0.32 * s2 * amp, 0.25 + 0.15 * amp],
      hy: 0.5 - 0.012 * Math.abs(cos(ph)) * amp, lean: 0.04 * amp,
    };
  };
  IA.run = (ph) => {
    const p = IA.walk(ph, 1.7);
    p.lean = 0.28; p.ra[1] = 1.3; p.la[1] = 1.3; p.hy = 0.47 + 0.02 * Math.abs(sin(ph));
    return p;
  };
  IA.sit = (o = {}) => Object.assign({ seated: true, hy: 0.1, rl: [1.45, -2.2], ll: [1.35, -2.35], ra: [0.5, 0.6], la: [0.4, 0.7] }, o);

  const dirv = (a) => [sin(a), cos(a)];           // angle measured from straight down, + toward facing
  const add = (p, v, s) => [p[0] + v[0] * s, p[1] + v[1] * s];

  function skeleton(P, u) {
    const hip = [P.hx * u, -P.hy * u];
    const up = [sin(P.lean), -cos(P.lean)], fw = [cos(P.lean), sin(P.lean)];
    const T = (a, b) => [hip[0] + up[0] * a * u + fw[0] * b * u, hip[1] + up[1] * a * u + fw[1] * b * u];
    const neck = T(0.33, 0.01);
    const sh = T(0.29, -0.005);
    const hd = P.lean + P.head;
    const head = [neck[0] + sin(hd) * 0.075 * u, neck[1] - cos(hd) * 0.075 * u];
    const arm = (A) => { const e = add(sh, dirv(A[0]), 0.165 * u); const w = add(e, dirv(A[0] + A[1]), 0.155 * u); return [sh, e, w]; };
    const leg = (L) => { const k = add(hip, dirv(L[0]), 0.245 * u); const a = add(k, dirv(L[0] + L[1]), 0.245 * u); return [hip, k, a]; };
    return { hip, neck, sh, head, hd, T, up, fw, ra: arm(P.ra), la: arm(P.la), rl: leg(P.rl), ll: leg(P.ll) };
  }
  IA.skeleton = skeleton;

  const seg = (c, a, b, w) => { c.lineWidth = w; c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.stroke(); };
  const poly = (c, pts) => { c.beginPath(); pts.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); c.closePath(); c.fill(); };
  const disc = (c, p, r) => { c.beginPath(); c.arc(p[0], p[1], r, 0, TAU); c.fill(); };

  function ribbon(c, pts, w0, w1) { // filled tapered ribbon through points
    const L = [], R = [];
    for (let i = 0; i < pts.length; i++) {
      const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)];
      let dx = b[0] - a[0], dy = b[1] - a[1]; const l = Math.hypot(dx, dy) || 1; dx /= l; dy /= l;
      const w = lerp(w0, w1, i / (pts.length - 1)) / 2;
      L.push([pts[i][0] - dy * w, pts[i][1] + dx * w]); R.push([pts[i][0] + dy * w, pts[i][1] - dx * w]);
    }
    poly(c, L.concat(R.reverse()));
  }
  IA.ribbon = ribbon;

  function drawBow(c, cx, cy, r, ang, u) {
    c.save(); c.translate(cx, cy); c.rotate(ang);
    c.lineWidth = 0.02 * u; c.beginPath(); c.arc(-r * 0.55, 0, r, -1.0, 1.0); c.stroke();
    const e1 = [-r * 0.55 + r * cos(-1.0), r * sin(-1.0)], e2 = [-r * 0.55 + r * cos(1.0), r * sin(1.0)];
    c.lineWidth = 0.004 * u; c.beginPath(); c.moveTo(e1[0], e1[1]); c.lineTo(e2[0], e2[1]); c.stroke();
    c.restore();
  }

  // o: { x, y, h, dir, kind, pose, col, t, glow, glowCol, crown, bow, props }
  const glowBuf = document.createElement('canvas'); glowBuf.width = W; glowBuf.height = H;
  IA.figure = (c, o) => {
    if (o.glow) { // draw flat, then glow the whole silhouette once (avoids inner glow seams)
      const g = glowBuf.getContext('2d');
      g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H); g.setTransform(c.getTransform());
      const S = drawFigure(g, Object.assign({}, o, { glow: 0 }));
      c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.shadowColor = o.glowCol || C.GOLD2; c.shadowBlur = o.glow;
      c.drawImage(glowBuf, 0, 0); c.shadowBlur = 0; c.drawImage(glowBuf, 0, 0); c.restore();
      return S;
    }
    return drawFigure(c, o);
  };
  const drawFigure = (c, o) => {
    const u = o.h || 300, t = o.t || 0, kind = o.kind || 'man';
    const P = Object.assign({}, POSE, o.pose || {});
    const fem = kind === 'sita' || kind === 'lady';
    const S = skeleton(P, u);
    const wind = P.wind * (0.6 + 0.4 * noise(t * 0.9 + (o.seed || 0)));
    c.save();
    c.translate(o.x || 0, o.y || 0); c.scale(o.dir || 1, 1);
    c.fillStyle = o.col || C.INK; c.strokeStyle = o.col || C.INK; c.lineCap = 'round'; c.lineJoin = 'round';
    if (o.glow) { c.shadowColor = o.glowCol || C.GOLD2; c.shadowBlur = o.glow; }
    const bulk = kind === 'ravana' ? 1.25 : fem ? 0.85 : 1;

    // --- behind-body items
    if (kind === 'prince' || kind === 'ravana') { // uttariya scarf trailing
      const a = S.T(0.27, -0.03), pts = [];
      for (let i = 0; i < 8; i++) { const k = i / 7; pts.push([a[0] - k * (0.18 + 0.12 * wind) * u, a[1] + k * 0.32 * u + sin(t * 2.2 + k * 4) * 0.02 * u * k]); }
      ribbon(c, pts, 0.03 * u, 0.012 * u);
    }
    if (kind === 'ravana') { // cloak
      const a = S.T(0.3, -0.05), b = S.T(0.25, 0.05);
      const sw = noise(t * 0.8) * 0.05 * u;
      poly(c, [a, b, [b[0] - 0.05 * u, 0], [a[0] - (0.28 + wind * 0.1) * u + sw, 0.0], [a[0] - 0.2 * u + sw, -0.2 * u]]);
    }
    if (o.quiver) { // on back
      const a = S.T(0.3, -0.06), b = S.T(0.02, -0.11);
      seg(c, a, b, 0.045 * u);
      for (let i = 0; i < 3; i++) seg(c, a, [a[0] - 0.03 * u + i * 0.02 * u, a[1] - 0.06 * u], 0.008 * u);
    }
    if (fem && o.veil !== false) { // pallu falling from head behind
      const top = [S.head[0] - 0.03 * u, S.head[1] - 0.04 * u], pts = [];
      const back = S.T(0.05, -0.08);
      for (let i = 0; i < 9; i++) { const k = i / 8; pts.push([lerp(top[0], back[0], k) - (k * k * (0.03 + wind * 0.06)) * u + sin(t * 1.7 + k * 3) * 0.01 * u * k, lerp(top[1], back[1], k) + k * k * 0.04 * u]); }
      ribbon(c, pts, 0.045 * u, 0.075 * u);
    }

    // --- far limbs
    const legW = [0.078 * u * bulk, 0.056 * u * bulk], armW = [0.046 * u * bulk, 0.036 * u * bulk];
    const limbLeg = (L) => { seg(c, L[0], L[1], legW[0]); seg(c, L[1], L[2], legW[1]); seg(c, L[2], [L[2][0] + 0.055 * u, L[2][1] + 0.005 * u], 0.03 * u); };
    const limbArm = (A) => { seg(c, A[0], A[1], armW[0]); seg(c, A[1], A[2], armW[1]); disc(c, A[2], 0.022 * u); };
    if (!P.seated) limbLeg(S.ll); limbArm(S.la);
    if (o.bow === 'hand') drawBow(c, S.la[2][0], S.la[2][1], 0.32 * u, o.bowAng || 0, u);

    // --- torso
    const b = (v) => v * bulk;
    const TT = (a, q) => S.T(a * 0.335, q);
    poly(c, [TT(0, b(-0.075)), TT(0, b(0.065)), TT(0.35, b(fem ? 0.04 : 0.05)), TT(0.72, b(fem ? 0.072 : 0.065)), TT(0.9, b(0.055)), TT(1.0, 0.022), TT(1.0, -0.02), TT(0.9, b(-0.065)), TT(0.5, b(-0.05))]);
    seg(c, S.neck, S.head, 0.045 * u);

    // --- head (profile)
    c.beginPath(); c.ellipse(S.head[0], S.head[1], 0.058 * u, 0.066 * u, S.hd, 0, TAU); c.fill();
    const hf = [sin(S.hd + 1.5), -cos(S.hd + 1.5)]; // forward from head
    const nose = add(S.head, hf, 0.068 * u);
    poly(c, [add(S.head, [sin(S.hd + 1.1), -cos(S.hd + 1.1)], 0.055 * u), nose, add(S.head, [sin(S.hd + 1.9), -cos(S.hd + 1.9)], 0.05 * u)]);
    const top = add(S.head, [sin(S.hd), -cos(S.hd)], 0.06 * u);

    if (kind === 'prince' || kind === 'ravana' || o.crown) {
      const ch = (kind === 'ravana' ? 0.15 : o.crown === 'small' ? 0.08 : 0.12) * u;
      const up = [sin(S.hd), -cos(S.hd)], rt = [cos(S.hd), sin(S.hd)];
      const p = (a, s) => [top[0] + up[0] * a + rt[0] * s, top[1] + up[1] * a + rt[1] * s];
      poly(c, [p(-0.01 * u, -0.055 * u), p(-0.01 * u, 0.05 * u), p(ch * 0.55, 0.035 * u), p(ch, 0.004 * u), p(ch, -0.004 * u), p(ch * 0.55, -0.04 * u)]);
      disc(c, p(ch + 0.012 * u, 0), 0.012 * u);
      // hair down the back
      const hb = add(S.head, [sin(S.hd - 1.6), -cos(S.hd - 1.6)], 0.04 * u);
      ribbon(c, [hb, [hb[0] - (0.03 + wind * 0.03) * u, hb[1] + 0.07 * u], [hb[0] - (0.05 + wind * 0.05) * u, hb[1] + 0.14 * u]], 0.06 * u, 0.02 * u);
    }
    if (fem) { disc(c, add(S.head, [sin(S.hd - 1.9), -cos(S.hd - 1.9)], 0.06 * u), 0.034 * u); }
    if (kind === 'sadhu') {
      const up = [sin(S.hd), -cos(S.hd)];
      ribbon(c, [add(top, up, -0.01 * u), add(top, up, 0.05 * u), add(add(top, up, 0.08 * u), [-1, 0], 0.01 * u)], 0.07 * u, 0.03 * u);
      const chin = add(S.head, [sin(S.hd + 2.6), -cos(S.hd + 2.6)], 0.05 * u);
      poly(c, [add(chin, [-1, 0], 0.03 * u), add(chin, [1, 0], 0.03 * u), [chin[0] + 0.005 * u, chin[1] + 0.11 * u]]);
    }
    if (kind === 'ravana') { // the other nine heads, fanning out behind and in front
      for (let k = 1; k <= 5; k++) for (const side of [-1, 1]) {
        if (side === 1 && k === 5) continue;
        const sc = Math.pow(0.9, k), px = S.head[0] + side * k * 0.085 * u, py = S.head[1] + k * k * 0.004 * u;
        c.beginPath(); c.ellipse(px, py, 0.055 * u * sc, 0.062 * u * sc, 0, 0, TAU); c.fill();
        poly(c, [[px - 0.045 * u * sc, py - 0.05 * u * sc], [px + 0.045 * u * sc, py - 0.05 * u * sc], [px, py - 0.15 * u * sc]]);
        poly(c, [[px + side * 0.05 * u * sc, py - 0.01 * u * sc], [px + side * 0.075 * u * sc, py + 0.01 * u * sc], [px + side * 0.045 * u * sc, py + 0.025 * u * sc]]);
      }
    }
    if (kind === 'agni') { // flame hair
      for (let i = 0; i < 7; i++) {
        const a = S.hd - 1.0 + i * 0.33, base = add(S.head, [sin(a), -cos(a)], 0.05 * u);
        const len = (0.12 + 0.06 * (0.5 + 0.5 * noise(t * 4 + i * 3))) * u;
        const tip = [base[0] + sin(a) * len * 0.6 + noise(t * 3 + i) * 0.03 * u - 0.04 * u, base[1] - len];
        poly(c, [add(base, [cos(a), sin(a)], -0.025 * u), [tip[0], tip[1]], add(base, [cos(a), sin(a)], 0.025 * u)]);
      }
    }
    if (kind === 'vanara') { // tail
      const a = S.T(0.02, -0.07), pts = [];
      for (let i = 0; i < 10; i++) { const k = i / 9; pts.push([a[0] - k * 0.25 * u + sin(t * 2 + k * 3) * 0.02 * u, a[1] - sin(k * 3.0) * 0.22 * u]); }
      ribbon(c, pts, 0.03 * u, 0.018 * u);
    }

    // --- lower garment
    const kneeF = [S.rl[1], S.ll[1]].sort((a, b) => b[0] - a[0]);
    const ankF = [S.rl[2], S.ll[2]].sort((a, b) => b[0] - a[0]);
    if (P.seated) {
      c.beginPath(); c.ellipse(S.hip[0] + 0.07 * u, S.hip[1] + 0.06 * u, 0.2 * u, 0.09 * u, 0, 0, TAU); c.fill();
      poly(c, [S.T(0.12, b(-0.08)), S.T(0.12, b(0.07)), [S.hip[0] + 0.22 * u, S.hip[1] + 0.1 * u], [S.hip[0] - 0.12 * u, S.hip[1] + 0.12 * u]]);
    } else if (fem || kind === 'sadhu') {
      const hem = Math.max(ankF[0][1], ankF[1][1]) - (kind === 'sadhu' ? 0.08 * u : 0.0);
      const fx = Math.max(ankF[0][0], kneeF[0][0]) + 0.07 * u, bx = Math.min(ankF[1][0], kneeF[1][0]) - 0.08 * u - wind * 0.05 * u;
      const pts = [S.T(0.12, b(-0.08)), S.T(0.12, b(0.07)), [S.hip[0] + 0.08 * u, S.hip[1] + 0.08 * u]];
      const n = 7; for (let i = 0; i <= n; i++) { const k = i / n; pts.push([lerp(fx, bx, k), hem + sin(k * 9 + t * 2) * 0.008 * u]); }
      pts.push([S.hip[0] - 0.1 * u, S.hip[1] + 0.05 * u]);
      poly(c, pts);
      if (kind === 'sadhu' && o.staff !== false) {
        const hand = S.ra[2]; seg(c, [hand[0] + 0.01 * u, hand[1] - 0.3 * u], [hand[0] + 0.01 * u, Math.max(0, hand[1] + 0.5 * u)], 0.018 * u);
        c.beginPath(); c.ellipse(S.la[2][0], S.la[2][1] + 0.04 * u, 0.04 * u, 0.035 * u, 0, 0, TAU); c.fill();
      }
    } else {
      const kd = 0.05 * u;
      poly(c, [S.T(0.1, b(-0.085)), S.T(0.1, b(0.075)), [kneeF[0][0] + kd, kneeF[0][1] + kd], [kneeF[1][0] - kd * 1.3, kneeF[1][1] + kd * 0.8]]);
    }

    // --- near limbs
    if (!P.seated) limbLeg(S.rl); limbArm(S.ra);
    if (o.bow === 'back') drawBow(c, S.T(0.2, -0.08)[0], S.T(0.2, -0.08)[1], 0.3 * u, -0.5, u);
    if (o.props) o.props(c, S, u);
    c.restore();
    return S;
  };

  // ======================================================================
  // CREATURES & OBJECTS
  // ======================================================================
  IA.deer = (c, x, y, s, t, o = {}) => {
    const ph = t * (o.speed || 9), run = o.run ? 1 : 0;
    c.save(); c.translate(x, y); c.scale((o.dir || 1) * s, s);
    c.fillStyle = o.col || C.GOLD; c.strokeStyle = o.col || C.GOLD; c.lineCap = 'round';
    if (o.glow) { c.shadowColor = C.GOLD2; c.shadowBlur = o.glow; }
    const bob = run ? sin(ph * 2) * 6 : sin(t * 1.5) * 1.5;
    c.translate(0, bob);
    const legs = [[40, 0], [30, Math.PI * 0.9], [-40, Math.PI * 0.3], [-50, Math.PI * 1.2]];
    for (const [lx, off] of legs) {
      const a = run ? sin(ph + off) * 0.7 : 0.05 * sin(t + off), b = run ? -Math.max(0, cos(ph + off)) * 1.2 : 0;
      const hip = [lx, -95], k = [hip[0] + sin(a) * 50, hip[1] + cos(a) * 50], f = [k[0] + sin(a + b) * 50, k[1] + cos(a + b) * 50];
      seg(c, hip, k, 11); seg(c, k, f, 6);
    }
    c.beginPath(); c.ellipse(0, -110, 70, 32, run ? sin(ph) * 0.05 : 0, 0, TAU); c.fill();
    const hx = run ? 95 : 80 + sin(t * 0.7) * 4, hy = run ? -170 : -185;
    ribbon(c, [[50, -120], [70, -150], [hx, hy]], 30, 18);
    c.beginPath(); c.ellipse(hx + 12, hy - 2, 24, 13, 0.35, 0, TAU); c.fill();
    poly(c, [[hx - 4, hy - 10], [hx - 20, hy - 30], [hx + 2, hy - 14]]);
    c.lineWidth = 4;
    for (const sd of [-1, 1]) { // antlers
      c.beginPath(); c.moveTo(hx, hy - 10); c.quadraticCurveTo(hx - 10 + sd * 6, hy - 50, hx - 25 + sd * 10, hy - 75); c.stroke();
      c.beginPath(); c.moveTo(hx - 6 + sd * 3, hy - 35); c.lineTo(hx + 10 + sd * 6, hy - 52); c.stroke();
    }
    ribbon(c, [[-68, -120], [-82, -128], [-88, -118]], 12, 4);
    if (o.spots) {
      c.shadowBlur = 0; c.fillStyle = o.spots;
      const r = rng(3); for (let i = 0; i < 14; i++) { const a = r() * TAU, rr = Math.sqrt(r()); disc(c, [cos(a) * rr * 55, -110 + sin(a) * rr * 22], 3 + r() * 3); }
    }
    c.restore();
  };

  IA.fire = (c, x, y, w, h, t, o = {}) => {
    const k = o.intensity == null ? 1 : o.intensity; if (k <= 0) return;
    c.save(); c.translate(x, y);
    const g = c.createRadialGradient(0, -h * 0.3, 0, 0, -h * 0.3, h * 1.8);
    g.addColorStop(0, `rgba(255,170,60,${0.45 * k})`); g.addColorStop(0.4, `rgba(230,90,30,${0.18 * k})`); g.addColorStop(1, 'rgba(200,60,20,0)');
    c.globalCompositeOperation = 'lighter'; c.fillStyle = g; c.fillRect(-h * 1.8, -h * 2.1, h * 3.6, h * 3.6);
    c.globalCompositeOperation = 'source-over';
    const layers = [[C.RED, 1.0], [C.EMBER, 0.8], ['#f6a23c', 0.58], ['#fde6a0', 0.32]];
    layers.forEach(([col, sc], li) => {
      c.fillStyle = col; c.globalAlpha = clamp(k * (li ? 0.95 : 0.85));
      const n = 9;
      for (let i = 0; i < n; i++) {
        const bx = ((i + 0.5) / n - 0.5) * w * sc, tongue = h * sc * (0.55 + 0.45 * (0.5 + 0.5 * noise(t * 3.1 + i * 7.3 + li))) * (1 - Math.abs(bx) / (w * 0.75)) * k;
        const sway = noise(t * 2.3 + i * 3.1) * w * 0.12, bw = (w * sc) / n * 1.9;
        c.beginPath(); c.moveTo(bx - bw, 0);
        c.bezierCurveTo(bx - bw * 0.8, -tongue * 0.45, bx + sway - bw * 0.2, -tongue * 0.7, bx + sway * 1.6, -tongue);
        c.bezierCurveTo(bx + sway + bw * 0.2, -tongue * 0.7, bx + bw * 0.8, -tongue * 0.45, bx + bw, 0);
        c.closePath(); c.fill();
      }
    });
    c.globalAlpha = 1;
    // embers
    const r = rng(o.seed || 2);
    c.globalCompositeOperation = 'lighter';
    for (let i = 0; i < (o.embers == null ? 40 : o.embers); i++) {
      const life = 2 + r() * 2, ph = ((t + r() * life) % life) / life, ex = (r() - 0.5) * w + noise(t + i) * 30 + sin(ph * 6 + i) * 20, ey = -ph * h * 2.2;
      c.fillStyle = `rgba(255,${150 + r() * 80},80,${(1 - ph) * k})`; disc(c, [ex, ey], 1.5 + r() * 2.5);
    }
    c.restore();
  };

  IA.pyre = (c, x, y, w, col) => {
    c.save(); c.translate(x, y); c.fillStyle = col; c.strokeStyle = col; c.lineCap = 'round';
    const r = rng(8);
    for (let row = 0; row < 4; row++) for (let i = 0; i < 6; i++) {
      const yy = -row * 18 - 8, xx = (i - 2.5) * (w / 6) * (1 - row * 0.12);
      c.lineWidth = 16; c.save(); c.translate(xx, yy); c.rotate((r() - 0.5) * 0.6 + (row % 2 ? 0.25 : -0.25));
      c.beginPath(); c.moveTo(-w / 7, 0); c.lineTo(w / 7, 0); c.stroke(); c.restore();
    }
    c.restore();
  };

  IA.chariot = (c, x, y, s, t, col) => {
    c.save(); c.translate(x, y); c.scale(s, s); c.fillStyle = col; c.strokeStyle = col; c.lineCap = 'round';
    poly(c, [[-120, 0], [110, 0], [140, -30], [-130, -30]]);
    poly(c, [[-100, -30], [-90, -150], [60, -150], [80, -30]]);
    poly(c, [[-115, -150], [80, -150], [40, -200], [-15, -240], [-70, -200]]);
    disc(c, [-15, -250], 10);
    c.lineWidth = 8; c.beginPath(); c.arc(-60, 10, 40, 0, TAU); c.stroke(); c.beginPath(); c.arc(70, 10, 40, 0, TAU); c.stroke();
    for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3 + t * 3; c.lineWidth = 4; seg(c, [-60, 10], [-60 + cos(a) * 40, 10 + sin(a) * 40], 4); seg(c, [70, 10], [70 + cos(a) * 40, 10 + sin(a) * 40], 4); }
    c.restore();
  };

  // ======================================================================
  // LANDSCAPE
  // ======================================================================
  IA.ridge = (c, o) => { // filled mountain ridge; o: {seed,y,amp,freq,col,x0,x1,bottom,t}
    const x0 = o.x0 == null ? -1600 : o.x0, x1 = o.x1 == null ? 1600 : o.x1;
    c.fillStyle = o.col; c.beginPath(); c.moveTo(x0, o.bottom || 900);
    for (let x = x0; x <= x1; x += 12) {
      const n = fbm(x * (o.freq || 0.003) + o.seed * 10), peak = Math.pow(Math.abs(IA.noise(x * (o.freq || 0.003) * 0.5 + o.seed)), 1.5);
      c.lineTo(x, o.y - (n * 0.5 + 0.5) * o.amp - peak * o.amp * 0.6);
    }
    c.lineTo(x1, o.bottom || 900); c.closePath(); c.fill();
  };

  IA.ground = (c, o) => { // o: {y, col, seed, grass, x0, x1}
    const x0 = o.x0 == null ? -1700 : o.x0, x1 = o.x1 == null ? 1700 : o.x1;
    c.fillStyle = o.col; c.strokeStyle = o.col; c.beginPath(); c.moveTo(x0, 1000);
    for (let x = x0; x <= x1; x += 16) c.lineTo(x, o.y + IA.noise(x * 0.004 + o.seed) * (o.wave || 18));
    c.lineTo(x1, 1000); c.closePath(); c.fill();
    if (o.grass) {
      const r = rng(o.seed * 13 + 1); c.lineCap = 'round';
      for (let x = x0; x <= x1; x += 9 + r() * 14) {
        const gy = o.y + IA.noise(x * 0.004 + o.seed) * (o.wave || 18), n = 2 + Math.floor(r() * 3);
        for (let j = 0; j < n; j++) {
          const hh = (10 + r() * o.grass), lean = (r() - 0.5) * 0.8 + noise((o.t || 0) * 0.8 + x * 0.01) * 0.25;
          c.lineWidth = 2 + r() * 2; c.beginPath(); c.moveTo(x + j * 3, gy + 2); c.quadraticCurveTo(x + j * 3 + lean * hh * 0.3, gy - hh * 0.6, x + j * 3 + lean * hh, gy - hh); c.stroke();
        }
      }
    }
  };

  function treeSprite(seed, h, col, accent) {
    return IA.sprite(`tree${seed}_${h | 0}_${col}_${accent}`, h * 1.4, h * 1.1, (c, w, hh) => {
      const r = rng(seed); c.fillStyle = col; c.strokeStyle = col; c.lineCap = 'round';
      const tips = [];
      const br = (x, y, a, len, wd, d) => {
        const x2 = x + sin(a) * len, y2 = y - cos(a) * len;
        c.lineWidth = wd; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + sin(a + 0.3) * len * 0.5, y - cos(a + 0.3) * len * 0.5, x2, y2); c.stroke();
        if (d <= 0 || len < 8) { tips.push([x2, y2]); return; }
        const n = 2 + (r() < 0.35 ? 1 : 0);
        for (let i = 0; i < n; i++) br(x2, y2, a + (r() - 0.5) * 1.3 + (i - (n - 1) / 2) * 0.5, len * (0.66 + r() * 0.15), wd * 0.66, d - 1);
      };
      br(w / 2, hh, (r() - 0.5) * 0.15, h * 0.3, h * 0.055, 6);
      for (const [x, y] of tips) {
        const n = 4 + Math.floor(r() * 4);
        for (let i = 0; i < n; i++) { c.beginPath(); c.arc(x + (r() - 0.5) * h * 0.12, y + (r() - 0.5) * h * 0.08, h * (0.02 + r() * 0.03), 0, TAU); c.fill(); }
      }
      if (accent) { c.fillStyle = accent; for (const [x, y] of tips) if (r() < 0.6) { c.beginPath(); c.arc(x + (r() - 0.5) * h * 0.08, y + (r() - 0.5) * h * 0.06, h * 0.004 + r() * h * 0.005, 0, TAU); c.fill(); } }
    });
  }
  IA.tree = (c, x, y, h, seed, col, t = 0, accent) => {
    const sp = treeSprite(seed, h, col, accent);
    c.save(); c.translate(x, y); c.transform(1, 0, noise(t * 0.5 + seed) * 0.02, 1, 0, 0);
    c.drawImage(sp, -sp.width / 2, -sp.height); c.restore();
  };
  IA.forest = (c, o) => { // row of trees
    const r = rng(o.seed);
    for (let x = o.x0; x < o.x1; x += o.gap * (0.6 + r() * 0.8)) IA.tree(c, x, o.y + r() * 10, o.h * (0.7 + r() * 0.5), (o.seed * 100 + x) | 0, o.col, o.t, o.accent);
  };

  IA.hut = (c, x, y, s, col, lamp) => {
    c.save(); c.translate(x, y); c.scale(s, s); c.fillStyle = col; c.strokeStyle = col; c.lineCap = 'round';
    c.fillRect(-120, -120, 240, 120);
    poly(c, [[-180, -110], [0, -260], [180, -110]]);
    const r = rng(4); c.lineWidth = 3;
    for (let i = 0; i < 60; i++) { const xx = -180 + i * 6; c.beginPath(); c.moveTo(xx, -112); c.lineTo(xx + (r() - 0.5) * 8, -95 - r() * 12); c.stroke(); }
    c.lineWidth = 10; seg(c, [-150, -110], [-150, 0], 10); seg(c, [150, -110], [150, 0], 10);
    if (lamp) {
      c.fillStyle = lamp; c.fillRect(-35, -90, 70, 90);
      const g = c.createRadialGradient(0, -40, 5, 0, -40, 220); g.addColorStop(0, 'rgba(255,190,90,0.35)'); g.addColorStop(1, 'rgba(255,160,60,0)');
      c.globalCompositeOperation = 'lighter'; c.fillStyle = g; c.fillRect(-220, -260, 440, 440);
    }
    c.restore();
  };

  IA.water = (c, o) => { // {y, col, line, t, x0, x1, h}
    c.fillStyle = o.col; c.fillRect(o.x0 || -1700, o.y, (o.x1 || 1700) - (o.x0 || -1700), o.h || 600);
    const r = rng(o.seed || 9); c.strokeStyle = o.line; c.lineCap = 'round';
    for (let i = 0; i < (o.n || 70); i++) {
      const yy = o.y + Math.pow(r(), 1.6) * (o.h || 400) * 0.8 + 6, len = 30 + r() * 120 * (1 + (yy - o.y) / 200);
      const xx = ((r() * 3400 + o.t * (10 + r() * 20)) % 3400) - 1700;
      c.globalAlpha = 0.25 + 0.5 * (0.5 + 0.5 * sin(o.t * 2 + i)); c.lineWidth = 2 + (yy - o.y) / 80;
      c.beginPath(); c.moveTo(xx, yy); c.lineTo(xx + len, yy); c.stroke();
    }
    c.globalAlpha = 1;
  };

  IA.city = (c, o) => { // Lanka skyline {x, y, w, col, lights, t, seed}
    const r = rng(o.seed || 21); c.fillStyle = o.col;
    const wins = [];
    let x = o.x - o.w / 2;
    while (x < o.x + o.w / 2) {
      const bw = 40 + r() * 90, bh = 80 + r() * 260 * (1 - Math.abs(x - o.x) / o.w);
      c.fillRect(x, o.y - bh, bw, bh + 400);
      const kind = r();
      if (kind < 0.45) { c.beginPath(); c.ellipse(x + bw / 2, o.y - bh, bw * 0.5, bw * 0.55, 0, Math.PI, TAU); c.fill(); poly(c, [[x + bw / 2 - 4, o.y - bh - bw * 0.5], [x + bw / 2, o.y - bh - bw * 0.95], [x + bw / 2 + 4, o.y - bh - bw * 0.5]]); }
      else if (kind < 0.8) { for (let k = 0; k < 4; k++) c.fillRect(x + k * 6, o.y - bh - 18 - k * 20, bw - k * 12, 20); poly(c, [[x + 20, o.y - bh - 96], [x + bw / 2, o.y - bh - 150], [x + bw - 20, o.y - bh - 96]]); }
      if (r() < 0.4) { c.fillRect(x + bw / 2 - 1.5, o.y - bh - 200, 3, 60); poly(c, [[x + bw / 2, o.y - bh - 200], [x + bw / 2 + 30 + noise(o.t * 2 + x) * 6, o.y - bh - 190], [x + bw / 2, o.y - bh - 180]]); }
      for (let k = 0; k < 4; k++) if (r() < 0.6) wins.push([x + 10 + r() * (bw - 20), o.y - bh * r() * 0.9, r()]);
      x += bw + r() * 10;
    }
    if (o.lights) { c.fillStyle = o.lights; for (const [wx, wy, p] of wins) { c.globalAlpha = 0.6 + 0.4 * sin(o.t * 3 + p * 20); c.fillRect(wx, wy, 6, 10); } c.globalAlpha = 1; }
  };

  IA.cloud = (c, x, y, w, col, seed, alpha = 1) => {
    const r = rng(seed); c.save(); c.globalAlpha = alpha; c.fillStyle = col;
    for (let i = 0; i < 14; i++) { const k = r(); c.beginPath(); c.ellipse(x + (k - 0.5) * w, y - sin(k * Math.PI) * w * 0.06 * r(), w * (0.06 + r() * 0.1), w * (0.04 + r() * 0.05), 0, 0, TAU); c.fill(); }
    c.restore();
  };

  IA.moon = (c, x, y, r, col = '#f4e6c4') => {
    const g = c.createRadialGradient(x, y, r * 0.8, x, y, r * 4); g.addColorStop(0, 'rgba(244,230,196,0.35)'); g.addColorStop(1, 'rgba(244,230,196,0)');
    c.fillStyle = g; c.fillRect(x - r * 4, y - r * 4, r * 8, r * 8); c.fillStyle = col; disc(c, [x, y], r);
  };
  IA.stars = (c, t, n = 140, seed = 1) => {
    const r = rng(seed); c.fillStyle = '#f4e6c4';
    for (let i = 0; i < n; i++) { const x = (r() - 0.5) * 3000, y = -700 + r() * 800; c.globalAlpha = 0.3 + 0.7 * (0.5 + 0.5 * sin(t * (1 + r() * 2) + i)); disc(c, [x, y], 0.8 + r() * 1.8); }
    c.globalAlpha = 1;
  };

  IA.motes = (c, t, o = {}) => { // dust / fireflies in screen space
    const r = rng(o.seed || 77); const n = o.n || 50;
    c.save(); c.globalCompositeOperation = 'lighter';
    for (let i = 0; i < n; i++) {
      const x = ((r() * W + t * (o.vx || 8) * (0.5 + r()) + noise(t * 0.3 + i) * 60) % W + W) % W, y = ((r() * H + t * (o.vy || -6) * (0.5 + r()) + noise(t * 0.25 + i * 3) * 40) % H + H) % H;
      const a = (o.a || 0.5) * (0.4 + 0.6 * (0.5 + 0.5 * sin(t * (1 + r() * 2) + i * 2)));
      const rad = (o.size || 2) * (0.5 + r());
      const g = c.createRadialGradient(x, y, 0, x, y, rad * 4); g.addColorStop(0, IA.rgba(o.col || '#ffd890', a)); g.addColorStop(1, IA.rgba(o.col || '#ffd890', 0));
      c.fillStyle = g; c.fillRect(x - rad * 4, y - rad * 4, rad * 8, rad * 8);
    }
    c.restore();
  };

  IA.lotus = (c, x, y, s, col, col2) => {
    c.save(); c.translate(x, y); c.scale(s, s);
    const petal = (a, len, wd, cl) => { c.save(); c.rotate(a); c.fillStyle = cl; c.beginPath(); c.moveTo(0, 0); c.quadraticCurveTo(wd, -len * 0.5, 0, -len); c.quadraticCurveTo(-wd, -len * 0.5, 0, 0); c.fill(); c.restore(); };
    for (let i = -3; i <= 3; i++) petal(i * 0.42, 150, 40, col);
    for (let i = -2; i <= 2; i++) petal(i * 0.38, 110, 32, col2 || col);
    c.restore();
  };

  IA.columns = (c, x, y, n, gap, hgt, col) => {
    c.fillStyle = col;
    for (let i = 0; i < n; i++) { const cx = x + i * gap; c.fillRect(cx - 22, y - hgt, 44, hgt); c.fillRect(cx - 34, y - hgt - 18, 68, 18); c.fillRect(cx - 34, y - 14, 68, 14); }
    c.fillRect(x - 50, y - hgt - 48, (n - 1) * gap + 100, 30);
    poly(c, [[x - 60, y - hgt - 48], [x + (n - 1) * gap / 2, y - hgt - 130], [x + (n - 1) * gap + 60, y - hgt - 48]]);
  };
  IA.ship = (c, x, y, s, col, t) => {
    c.save(); c.translate(x, y + sin(t * 1.3 + x) * 4 * s); c.rotate(sin(t * 1.1 + x) * 0.02); c.scale(s, s); c.fillStyle = col; c.strokeStyle = col;
    poly(c, [[-160, -40], [170, -40], [130, 0], [-120, 0]]);
    poly(c, [[170, -40], [200, -90], [185, -40]]);
    c.fillRect(-6, -260, 12, 220);
    c.beginPath(); c.moveTo(-100, -240); c.quadraticCurveTo(0, -210 + noise(t + x) * 10, 100, -240); c.lineTo(100, -80); c.quadraticCurveTo(0, -60, -100, -80); c.closePath(); c.fill();
    c.lineWidth = 4; for (let i = 0; i < 7; i++) seg(c, [-110 + i * 38, -20], [-130 + i * 38 + sin(t * 2 + i) * 8, 30], 4);
    c.restore();
  };
  IA.pyramids = (c, x, y, col) => {
    c.fillStyle = col;
    poly(c, [[x - 320, y], [x - 80, y - 240], [x + 160, y]]);
    poly(c, [[x + 60, y], [x + 230, y - 170], [x + 400, y]]);
    poly(c, [[x - 520, y], [x - 400, y - 110], [x - 280, y]]);
  };
  IA.palm = (c, x, y, h, col, t) => {
    c.save(); c.fillStyle = col; c.strokeStyle = col; c.lineCap = 'round';
    const top = [x + h * 0.15 + noise(t * 0.5 + x) * 5, y - h];
    c.lineWidth = h * 0.04; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + h * 0.02, y - h * 0.5, top[0], top[1]); c.stroke();
    for (let i = 0; i < 8; i++) {
      const a = -Math.PI / 2 + (i - 3.5) * 0.42 + noise(t * 0.7 + i) * 0.05, pts = [];
      for (let k = 0; k <= 6; k++) { const d = k / 6; pts.push([top[0] + cos(a) * h * 0.45 * d, top[1] + sin(a) * h * 0.45 * d + d * d * h * 0.22]); }
      ribbon(c, pts, h * 0.05, h * 0.005);
    }
    c.restore();
  };

  // ======================================================================
  // TYPOGRAPHY & ARCHIVE GRAPHICS (screen space)
  // ======================================================================
  const FONT = '"Noto Sans", "Lato", sans-serif';
  IA.FONT = FONT;
  IA.text = (c, s, x, y, o = {}) => {
    c.save();
    c.font = `${o.weight || 600} ${o.size || 40}px ${o.font || FONT}`;
    c.textAlign = o.align || 'center'; c.textBaseline = 'middle';
    if ('letterSpacing' in c) c.letterSpacing = (o.track || 0) + 'px';
    c.globalAlpha = o.alpha == null ? 1 : o.alpha;
    if (o.shadow) { c.shadowColor = o.shadow; c.shadowBlur = o.blur || 18; }
    c.fillStyle = o.col || C.INK; c.fillText(s, x, y);
    c.restore();
  };

  IA.stamp = (c, t, t0, o) => { // red seal slamming onto the page
    const k = t - t0; if (k < 0) return;
    const out = o.until != null ? 1 - IA.smooth(o.until, o.until + 0.6, t) : 1; if (out <= 0) return;
    const s = k < 0.18 ? lerp(1.8, 0.95, k / 0.18) : k < 0.3 ? lerp(0.95, 1, (k - 0.18) / 0.12) : 1;
    const a = clamp(k / 0.12) * out;
    c.save(); c.translate(o.x, o.y); c.rotate(o.rot == null ? -0.06 : o.rot); c.scale(s, s); c.globalAlpha = a * 0.92;
    const col = o.col || '#a3261b', w = o.w || 560, h = o.h || 150;
    c.strokeStyle = col; c.fillStyle = col;
    c.lineWidth = 6; roundRect(c, -w / 2, -h / 2, w, h, 14); c.stroke();
    c.lineWidth = 2; roundRect(c, -w / 2 + 12, -h / 2 + 12, w - 24, h - 24, 8); c.stroke();
    const lines = o.lines; const n = lines.length;
    lines.forEach((ln, i) => IA.text(c, ln, 0, (i - (n - 1) / 2) * (o.lh || 44), { size: i === 0 ? o.size || 34 : (o.size2 || 26), col, weight: i === 0 ? 800 : 600, track: 3 }));
    // worn texture: knock out specks
    c.globalCompositeOperation = 'destination-out';
    const r = rng(o.seed || 5); for (let i = 0; i < 120; i++) { c.globalAlpha = 0.5; c.beginPath(); c.arc((r() - 0.5) * w, (r() - 0.5) * h, 1 + r() * 3, 0, TAU); c.fill(); }
    c.restore();
  };
  function roundRect(c, x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
  IA.roundRect = roundRect;

  IA.label = (c, t, t0, t1, lines, o = {}) => { // lower-third parchment label
    const a = Math.min(IA.smooth(t0, t0 + 0.5, t), 1 - IA.smooth(t1 - 0.5, t1, t)); if (a <= 0) return;
    const x = o.x || 110, y = o.y || 880, w = o.w || 700;
    c.save(); c.globalAlpha = a; c.translate(lerp(-30, 0, a), 0);
    c.fillStyle = 'rgba(234,220,191,0.92)'; roundRect(c, x, y, w, 30 + lines.length * 44, 6); c.fill();
    c.fillStyle = o.accent || C.GOLD; c.fillRect(x, y, 8, 30 + lines.length * 44);
    lines.forEach((ln, i) => IA.text(c, ln, x + 34, y + 36 + i * 44, { size: i ? 26 : 30, align: 'left', weight: i ? 500 : 800, col: i ? C.SEPIA : C.INK, track: i ? 1 : 2 }));
    c.restore();
  };

  IA.quote = (c, t, t0, t1, line1, line2, o = {}) => { // centred verse with translation
    const a = Math.min(IA.smooth(t0, t0 + 0.8, t), 1 - IA.smooth(t1 - 0.6, t1, t)); if (a <= 0) return;
    const y = o.y || 170;
    c.save(); c.globalAlpha = a;
    const g = c.createLinearGradient(0, y - 90, 0, y + 110); g.addColorStop(0, 'rgba(15,8,4,0)'); g.addColorStop(0.5, 'rgba(15,8,4,0.55)'); g.addColorStop(1, 'rgba(15,8,4,0)');
    c.fillStyle = g; c.fillRect(0, y - 90, W, 200);
    IA.text(c, line1, W / 2, y, { size: o.size || 46, col: o.col || C.GOLD2, weight: 600, track: 1, shadow: 'rgba(0,0,0,0.6)' });
    if (line2) IA.text(c, line2, W / 2, y + 60, { size: 28, col: '#eadcbf', weight: 500, alpha: a, track: 1 });
    c.restore();
  };

  IA.leaf = (c, x, y, w, h, col, glow) => { // palm-leaf manuscript leaf
    c.save(); c.translate(x, y);
    const g = c.createLinearGradient(0, -h / 2, 0, h / 2); g.addColorStop(0, '#d9b877'); g.addColorStop(0.5, col || '#e7cc8e'); g.addColorStop(1, '#b8924f');
    c.fillStyle = g; roundRect(c, -w / 2, -h / 2, w, h, h / 2); c.fill();
    c.strokeStyle = 'rgba(70,40,15,0.5)'; c.lineWidth = 2; c.stroke();
    c.fillStyle = 'rgba(60,35,15,0.55)';
    const r = rng((w + h) | 0);
    for (let row = 0; row < 4; row++) for (let x2 = -w / 2 + 40; x2 < w / 2 - 40; x2 += 10 + r() * 14) if (Math.abs(x2 + w * 0.25) > 18 && Math.abs(x2 - w * 0.25) > 18) c.fillRect(x2, -h / 2 + 14 + row * (h - 24) / 4, 4 + r() * 8, 3);
    c.fillStyle = '#3a2412'; disc(c, [-w * 0.25, 0], 6); disc(c, [w * 0.25, 0], 6);
    if (glow) { c.globalCompositeOperation = 'lighter'; c.fillStyle = `rgba(255,200,100,${glow})`; roundRect(c, -w / 2, -h / 2, w, h, h / 2); c.fill(); }
    c.restore();
  };

  IA.candle = (c, x, y, s, t) => {
    c.save(); c.translate(x, y); c.scale(s, s);
    const g = c.createRadialGradient(0, -70, 0, 0, -70, 420); g.addColorStop(0, 'rgba(255,190,90,0.45)'); g.addColorStop(1, 'rgba(255,150,50,0)');
    c.globalCompositeOperation = 'lighter'; c.fillStyle = g; c.fillRect(-420, -490, 840, 840); c.globalCompositeOperation = 'source-over';
    c.fillStyle = '#2a1a10'; c.beginPath(); c.ellipse(0, 0, 45, 14, 0, 0, TAU); c.fill(); c.fillRect(-18, -50, 36, 50);
    const f = 1 + noise(t * 6) * 0.15;
    c.fillStyle = '#ffd27a'; c.beginPath(); c.moveTo(-9, -52); c.quadraticCurveTo(-10, -70 * f, noise(t * 5) * 4, -92 * f); c.quadraticCurveTo(10, -70 * f, 9, -52); c.fill();
    c.restore();
  };
})();
