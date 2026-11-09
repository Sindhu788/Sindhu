/* SINDHU sign-in backdrop: a glowing neural brain seen from the side (facing left), canvas 2D, no library, no network.
   Static layers (haze, silhouette glow, folds, links) are drawn once per resize into an offscreen canvas; each frame adds the
   breathing core, flickering neurons, pulses running along links, short lightning bolts and broken arcs turning both ways.
   Max 60 fps (30 while dimmed), paused in a hidden tab, <= 250 nodes on phones, one still frame for reduced motion.
   Exposes window.SXBrain.create(canvas, {low, still}) -> {start, stop, dim, redraw}. */
(function () {
  "use strict";
  const TAU = Math.PI * 2;
  const EDGE = "#3CC8FF";
  // outline in brain units: x to the right, y down; the frontal lobe is on the left (negative x)
  const CERE = [[-0.82, 0.16], [-0.95, -0.04], [-0.92, -0.30], [-0.77, -0.52], [-0.51, -0.67], [-0.17, -0.74], [0.18, -0.72],
    [0.48, -0.62], [0.73, -0.44], [0.90, -0.20], [0.95, 0.04], [0.86, 0.20], [0.66, 0.23], [0.45, 0.21], [0.27, 0.30],
    [-0.02, 0.38], [-0.30, 0.40], [-0.52, 0.32], [-0.63, 0.18], [-0.71, 0.12]];
  const STEM = [[0.27, 0.27], [0.46, 0.24], [0.47, 0.44], [0.45, 0.62], [0.45, 0.80], [0.34, 0.81], [0.33, 0.62], [0.31, 0.45]];
  const CB = { x: 0.65, y: 0.37, rx: 0.26, ry: 0.15, rot: -0.1 };          // cerebellum, lower right
  const CORE_AT = [-0.06, -0.2], RING_AT = [0, -0.02];
  const FISSURES = [
    [[-0.62, 0.14], [-0.38, 0.03], [-0.1, -0.04], [0.16, -0.1], [0.34, -0.21]],   // lateral
    [[0.05, -0.73], [0.0, -0.53], [-0.08, -0.37], [-0.06, -0.2], [-0.14, -0.04]],  // central
    [[0.6, -0.53], [0.66, -0.4], [0.7, -0.27]]];
  const RINGS = [[1.02, 0.07, 7, 0.34, 1.2], [1.08, -0.045, 4, 0.22, 2.2], [1.15, 0.028, 11, 0.18, 1]]; // radius, rad/s, parts, alpha, width

  function rng(seed) {
    let s = seed >>> 0;
    return () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; };
  }

  function smooth(path, pts, s, ox, oy, closed) {           // Catmull-Rom through the points
    const n = pts.length, P = i => closed ? pts[(i + n) % n] : pts[Math.max(0, Math.min(n - 1, i))];
    path.moveTo(ox + P(0)[0] * s, oy + P(0)[1] * s);
    for (let i = 0; i < (closed ? n : n - 1); i++) {
      const p0 = P(i - 1), p1 = P(i), p2 = P(i + 1), p3 = P(i + 2);
      path.bezierCurveTo(ox + (p1[0] + (p2[0] - p0[0]) / 6) * s, oy + (p1[1] + (p2[1] - p0[1]) / 6) * s,
        ox + (p2[0] - (p3[0] - p1[0]) / 6) * s, oy + (p2[1] - (p3[1] - p1[1]) / 6) * s, ox + p2[0] * s, oy + p2[1] * s);
    }
    if (closed) path.closePath();
    return path;
  }
  function shapes(s, ox, oy) {
    const cb = new Path2D();
    cb.ellipse(ox + CB.x * s, oy + CB.y * s, CB.rx * s, CB.ry * s, CB.rot, 0, TAU);
    return { cere: smooth(new Path2D(), CERE, s, ox, oy, true), cb, stem: smooth(new Path2D(), STEM, s, ox, oy, true) };
  }

  // ---------- model (unit coordinates, built once)
  function build(N, seed) {
    const R = rng(seed), S = 1000, sh = shapes(S, 0, 0), tc = document.createElement("canvas").getContext("2d");
    const inC = (x, y) => tc.isPointInPath(sh.cere, x * S, y * S);
    const inB = (x, y) => tc.isPointInPath(sh.cb, x * S, y * S);
    const inS = (x, y) => tc.isPointInPath(sh.stem, x * S, y * S);
    const nB = Math.round(N * 0.12), nS = Math.round(N * 0.06);
    const plan = [[0, N - nB - nS, [-0.96, -0.76, 0.96, 0.42], 0.72, (x, y) => inC(x, y)],
      [1, nB, [0.38, 0.2, 0.92, 0.54], 0.78, (x, y) => inB(x, y) && !inC(x, y)],
      [2, nS, [0.27, 0.22, 0.48, 0.81], 0.8, (x, y) => inS(x, y) && !inC(x, y) && !inB(x, y)]];
    const xs = [], ys = [], rg = [];
    for (const [region, count, box, fill, inside] of plan) {
      const bw = box[2] - box[0], bh = box[3] - box[1];
      let minD = Math.sqrt(bw * bh * fill / count) * 0.62, placed = 0, tries = 0;
      const mine = [];
      while (placed < count && tries < count * 600) {
        tries++;
        if (tries % (count * 40) === 0) minD *= 0.9;          // relax the spacing if the shape is full
        const x = box[0] + R() * bw, y = box[1] + R() * bh;
        if (!inside(x, y)) continue;
        let near = false;
        for (let k = 0; k < mine.length; k++) {
          const j = mine[k], dx = xs[j] - x, dy = ys[j] - y;
          if (dx * dx + dy * dy < minD * minD) { near = true; break; }
        }
        if (near) continue;
        mine.push(xs.length); xs.push(x); ys.push(y); rg.push(region); placed++;
      }
    }
    const n = xs.length, adj = Array.from({ length: n }, () => []), links = [], seen = new Set();
    for (let i = 0; i < n; i++) {                               // 3 nearest neighbours in the same part, each pair once
      const best = [[0.03, -1], [0.03, -1], [0.03, -1]];        // squared max link length
      for (let j = 0; j < n; j++) {
        if (j === i || rg[j] !== rg[i]) continue;
        const dx = xs[j] - xs[i], dy = ys[j] - ys[i], d = dx * dx + dy * dy;
        if (d < best[2][0]) { best[2] = [d, j]; best.sort((a, b) => a[0] - b[0]); }
      }
      for (const [, j] of best) {
        if (j < 0) continue;
        const key = i < j ? i * 4096 + j : j * 4096 + i;
        if (seen.has(key)) continue;
        seen.add(key); links.push(i, j); adj[i].push(j); adj[j].push(i);
      }
    }
    const base = new Float32Array(n), sp = new Float32Array(n), ph = new Float32Array(n), sz = new Float32Array(n), core = new Float32Array(n);
    for (let i = 0; i < n; i++) {
      const dx = (xs[i] - CORE_AT[0]) / 1.25, dy = ys[i] - CORE_AT[1];
      core[i] = Math.exp(-(dx * dx + dy * dy) / 0.12);
      base[i] = 0.32 + 0.6 * core[i] + R() * 0.15;
      sp[i] = R() < 0.2 ? 2.5 + R() * 3 : 0.5 + R() * 1.6;
      ph[i] = R() * TAU; sz[i] = 0.8 + R() * 1.1 + 0.6 * core[i];
    }
    const folds = [];                                         // meandering lines inside the cerebrum = gyri
    for (let k = 0; k < 30; k++) {
      let x, y, guard = 0;
      do { x = -0.9 + R() * 1.8; y = -0.7 + R() * 1.08; } while (!inC(x, y) && ++guard < 50);
      const line = [x, y], turn = R() * TAU, dir = R() < 0.5 ? 1 : -1;
      let a = R() * TAU;
      for (let st = 0; st < 48; st++) {
        a += Math.sin(st * 0.55 + turn) * 0.5 * dir;
        x += Math.cos(a) * 0.022; y += Math.sin(a) * 0.022;
        if (!inC(x, y)) break;
        line.push(x, y);
      }
      if (line.length > 10) folds.push(line);
    }
    const rings = RINGS.map(([r, speed, parts, alpha, width]) => {
      const seg = [];
      for (let i = 0; i < parts; i++) seg.push(i / parts * TAU + R() * 0.25, (TAU / parts) * (0.3 + R() * 0.45));
      return { r, speed, alpha, width, seg };
    });
    return { n, x: Float32Array.from(xs), y: Float32Array.from(ys), rg, adj, links, base, sp, ph, sz, core, folds, rings };
  }

  function sprite(size) {
    const c = document.createElement("canvas"); c.width = c.height = size;
    const g = c.getContext("2d"), h = size / 2, gr = g.createRadialGradient(h, h, 0, h, h, h);
    gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.18, "rgba(232,251,255,0.95)");
    gr.addColorStop(0.4, "rgba(111,227,255,0.55)"); gr.addColorStop(0.7, "rgba(0,168,255,0.16)"); gr.addColorStop(1, "rgba(0,168,255,0)");
    g.fillStyle = gr; g.fillRect(0, 0, size, size);
    return c;
  }

  function create(canvas, opts) {
    opts = opts || {};
    const ctx = canvas.getContext("2d");
    const phone = Math.min(window.innerWidth, window.innerHeight) < 600 ||
      (window.matchMedia && matchMedia("(pointer: coarse)").matches && Math.min(screen.width, screen.height) < 820);
    const low = !!opts.low, still = !!opts.still;
    const M = build(phone ? 240 : low ? 300 : 400, 20261108);
    const layer = document.createElement("canvas"), lx = layer.getContext("2d"), dot = sprite(32);
    const px = new Float32Array(M.n), py = new Float32Array(M.n), fire = new Float32Array(M.n).fill(-1e9);
    const maxPulses = phone || low ? 12 : 26, pulses = [], bolts = [];
    let w = 1, h = 1, dpr = 1, s = 1, ox = 0, oy = 0, coreG = null, hotG = null, dprCap = phone || low ? 1.5 : 2;
    let raf = 0, running = false, last = 0, dimmed = false, nextBolt = 1200, hiddenAt = 0, slow = 0, frames = 0;
    let t0 = performance.now();

    function resize() {
      w = Math.max(1, window.innerWidth); h = Math.max(1, window.innerHeight);
      dpr = Math.min(window.devicePixelRatio || 1, dprCap);
      canvas.width = layer.width = Math.round(w * dpr); canvas.height = layer.height = Math.round(h * dpr);
      s = Math.min(w * 0.84 / 1.92, h * 0.66 / 1.57);
      ox = w / 2; oy = h / 2 - 0.03 * s;
      for (let i = 0; i < M.n; i++) { px[i] = ox + M.x[i] * s; py[i] = oy + M.y[i] * s; }
      coreG = ctx.createRadialGradient(0, 0, 0, 0, 0, 0.62 * s);
      coreG.addColorStop(0, "rgba(232,251,255,0.95)"); coreG.addColorStop(0.12, "rgba(111,227,255,0.72)");
      coreG.addColorStop(0.36, "rgba(0,168,255,0.34)"); coreG.addColorStop(0.66, "rgba(0,71,179,0.14)"); coreG.addColorStop(1, "rgba(0,71,179,0)");
      hotG = ctx.createRadialGradient(0, 0, 0, 0, 0, 0.17 * s);
      hotG.addColorStop(0, "rgba(255,255,255,0.95)"); hotG.addColorStop(0.45, "rgba(232,251,255,0.45)"); hotG.addColorStop(1, "rgba(111,227,255,0)");
      drawLayer();
      frame(still ? t0 + 2000 : performance.now());
    }

    function polyline(g, pts) {
      g.moveTo(ox + pts[0] * s, oy + pts[1] * s);
      for (let i = 2; i < pts.length; i += 2) g.lineTo(ox + pts[i] * s, oy + pts[i + 1] * s);
    }

    function drawLayer() {
      const g = lx;
      g.setTransform(dpr, 0, 0, dpr, 0, 0);
      g.clearRect(0, 0, w, h);
      const sh = shapes(s, ox, oy), parts = [sh.cere, sh.cb, sh.stem];
      const hz = g.createRadialGradient(ox, oy, 0, ox, oy, 1.6 * s);
      hz.addColorStop(0, "rgba(0,71,179,0.24)"); hz.addColorStop(0.45, "rgba(0,45,120,0.11)"); hz.addColorStop(1, "rgba(0,20,60,0)");
      g.fillStyle = hz; g.fillRect(0, 0, w, h);
      g.fillStyle = "rgba(0,110,220,0.08)";
      parts.forEach(p => g.fill(p));
      g.save();                                               // outline glow
      g.shadowColor = EDGE; g.shadowBlur = 24; g.strokeStyle = "rgba(60,200,255,0.5)"; g.lineWidth = 2.4;
      parts.forEach(p => g.stroke(p));
      g.restore();
      g.strokeStyle = "rgba(170,236,255,0.7)"; g.lineWidth = 1;
      parts.forEach(p => g.stroke(p));
      g.lineCap = g.lineJoin = "round";
      g.save(); g.clip(sh.cere);                              // folds
      g.strokeStyle = "rgba(111,227,255,0.12)"; g.lineWidth = 1.1;
      g.beginPath(); M.folds.forEach(f => polyline(g, f)); g.stroke();
      g.strokeStyle = "rgba(111,227,255,0.28)"; g.lineWidth = 1.7;
      g.beginPath(); FISSURES.forEach(f => smooth(g, f, s, ox, oy, false)); g.stroke();
      g.restore();
      g.save(); g.clip(sh.cb);                                // cerebellum striations
      g.strokeStyle = "rgba(111,227,255,0.26)"; g.lineWidth = 1;
      const fx = ox + (CB.x - 0.04) * s, fy = oy + (CB.y - 0.27) * s;
      for (let i = 0; i < 14; i++) { g.beginPath(); g.arc(fx, fy, (0.13 + i * 0.022) * s, 0.06 * Math.PI, 0.94 * Math.PI); g.stroke(); }
      g.restore();
      g.save(); g.clip(sh.stem);                              // brain stem fibres
      g.strokeStyle = "rgba(111,227,255,0.16)"; g.lineWidth = 1;
      g.beginPath();
      for (let i = 0; i < 5; i++) { const x = 0.31 + i * 0.033; g.moveTo(ox + (x - 0.01) * s, oy + 0.26 * s); g.lineTo(ox + (x + 0.01) * s, oy + 0.82 * s); }
      g.stroke(); g.restore();
      const buckets = [new Path2D(), new Path2D(), new Path2D()];  // links in 3 brightness steps
      for (let k = 0; k < M.links.length; k += 2) {
        const a = M.links[k], b = M.links[k + 1], c = (M.core[a] + M.core[b]) / 2;
        const p = buckets[c > 0.45 ? 2 : c > 0.15 ? 1 : 0];
        p.moveTo(px[a], py[a]); p.lineTo(px[b], py[b]);
      }
      g.lineWidth = 0.7;
      ["rgba(111,227,255,0.13)", "rgba(111,227,255,0.22)", "rgba(170,240,255,0.32)"].forEach((c, i) => { g.strokeStyle = c; g.stroke(buckets[i]); });
    }

    // ---------- moving parts
    function newPulse(t, from, prev) {
      let a, b;
      if (from >= 0 && M.adj[from].length) {
        const opts2 = M.adj[from].filter(j => j !== prev), list = opts2.length ? opts2 : M.adj[from];
        a = from; b = list[Math.floor(Math.random() * list.length)];
      } else {
        const k = Math.floor(Math.random() * (M.links.length / 2)) * 2;
        a = M.links[k]; b = M.links[k + 1];
        if (Math.random() < 0.5) { const x = a; a = b; b = x; }
      }
      const dx = M.x[b] - M.x[a], dy = M.y[b] - M.y[a];
      const dur = Math.max(220, Math.min(1300, Math.sqrt(dx * dx + dy * dy) / 0.32 * 1000));
      return { a, b, t0: from >= 0 ? t : t + Math.random() * 1800, dur, hops: from >= 0 ? 0 : 6 + Math.floor(Math.random() * 8) };
    }

    function jag(x1, y1, x2, y2, amp, depth, out) {
      if (depth === 0) { out.push(x2, y2); return; }
      const off = (Math.random() - 0.5) * amp, mx = (x1 + x2) / 2 - (y2 - y1) * off, my = (y1 + y2) / 2 + (x2 - x1) * off;
      jag(x1, y1, mx, my, amp, depth - 1, out); jag(mx, my, x2, y2, amp, depth - 1, out);
    }
    function makeBolt(t) {
      const a = Math.floor(Math.random() * M.n);
      let b = -1;
      for (let k = 0; k < 40 && b < 0; k++) {
        const j = Math.floor(Math.random() * M.n), dx = M.x[j] - M.x[a], dy = M.y[j] - M.y[a], d = Math.sqrt(dx * dx + dy * dy);
        if (d > 0.5 && d < 1.15) b = j;
      }
      if (b < 0) return null;
      const main = [M.x[a], M.y[a]];
      jag(M.x[a], M.y[a], M.x[b], M.y[b], 0.42, 4, main);
      const forks = [];
      for (let f = 0; f < 2; f++) {
        const at = 2 * (3 + Math.floor(Math.random() * 10)), fx = main[at], fy = main[at + 1], ang = Math.random() * TAU, len = 0.08 + Math.random() * 0.1;
        const fork = [fx, fy];
        jag(fx, fy, fx + Math.cos(ang) * len, fy + Math.sin(ang) * len, 0.5, 2, fork);
        forks.push(fork);
      }
      fire[a] = fire[b] = t;
      return { main, forks, t0: t, life: 380 + Math.random() * 260 };
    }

    function stroke(pts) { ctx.beginPath(); polyline(ctx, pts); ctx.stroke(); }

    function frame(now) {
      const started = performance.now(), t = now - t0, tt = t / 1000;
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.globalCompositeOperation = "source-over"; ctx.globalAlpha = 1;
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.drawImage(layer, 0, 0);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.globalCompositeOperation = "lighter";
      const breath = 0.5 - 0.5 * Math.cos(TAU * t / 4000);     // one slow breath every 4 s

      ctx.save();                                              // glowing core
      ctx.translate(ox + CORE_AT[0] * s, oy + CORE_AT[1] * s);
      const k = 0.9 + 0.14 * breath;
      ctx.scale(k * 1.25, k);
      ctx.globalAlpha = 0.5 + 0.45 * breath; ctx.fillStyle = coreG;
      ctx.beginPath(); ctx.arc(0, 0, 0.62 * s, 0, TAU); ctx.fill();
      ctx.globalAlpha = 0.65 + 0.35 * breath; ctx.fillStyle = hotG;
      ctx.beginPath(); ctx.arc(0, 0, 0.17 * s, 0, TAU); ctx.fill();
      ctx.restore();

      const rx = ox + RING_AT[0] * s, ry = oy + RING_AT[1] * s;  // broken arcs, turning both ways
      M.rings.forEach((r, i) => {
        const rot = r.speed * tt, R = r.r * s;
        ctx.globalAlpha = r.alpha; ctx.strokeStyle = EDGE; ctx.lineWidth = r.width;
        ctx.setLineDash(i === 1 ? [2, 7] : []);
        ctx.beginPath();
        for (let q = 0; q < r.seg.length; q += 2) {
          const a0 = r.seg[q] + rot;
          ctx.moveTo(rx + Math.cos(a0) * R, ry + Math.sin(a0) * R); ctx.arc(rx, ry, R, a0, a0 + r.seg[q + 1]);
        }
        ctx.stroke();
      });
      ctx.setLineDash([]);

      if (!still) {                                            // pulses travelling along links
        while (pulses.length < maxPulses) pulses.push(newPulse(t, -1, -1));
        ctx.lineCap = "round"; ctx.strokeStyle = "rgba(111,227,255,0.9)"; ctx.lineWidth = 1.3;
        for (let i = 0; i < pulses.length; i++) {
          const p = pulses[i], q = (t - p.t0) / p.dur;
          if (q < 0) continue;
          if (q >= 1) {
            fire[p.b] = t;
            let next;
            if (p.hops > 0) { next = newPulse(t, p.b, p.a); next.hops = p.hops - 1; }   // the thought runs on to a neighbour
            else next = newPulse(t, -1, -1);
            pulses[i] = next;
            continue;
          }
          const q0 = Math.max(0, q - 0.4), ax = px[p.a], ay = py[p.a], dx = px[p.b] - ax, dy = py[p.b] - ay;
          ctx.globalAlpha = 0.55;
          ctx.beginPath(); ctx.moveTo(ax + dx * q0, ay + dy * q0); ctx.lineTo(ax + dx * q, ay + dy * q); ctx.stroke();
          ctx.globalAlpha = 0.95;
          ctx.drawImage(dot, ax + dx * q - 5, ay + dy * q - 5, 10, 10);
        }
      }

      for (let i = 0; i < M.n; i++) {                          // neurons flicker softly
        const f = Math.sin(tt * M.sp[i] + M.ph[i]);
        let a = M.base[i] * (0.2 + 0.8 * f * f) * (0.85 + 0.35 * breath * M.core[i]), r = M.sz[i];
        const age = t - fire[i];
        if (age >= 0 && age < 650) { const e = 1 - age / 650; a += e; r += 2.4 * e; }
        if (a < 0.03) continue;
        const d = r * 3.2;
        ctx.globalAlpha = a > 1 ? 1 : a;
        ctx.drawImage(dot, px[i] - d, py[i] - d, d * 2, d * 2);
      }

      if (!still) {                                            // lightning between distant neurons every 1-3 s
        if (t >= nextBolt) { const b = makeBolt(t); if (b) bolts.push(b); nextBolt = t + 1000 + Math.random() * 2000; }
        ctx.lineCap = ctx.lineJoin = "round";
        for (let i = bolts.length - 1; i >= 0; i--) {
          const b = bolts[i], age = t - b.t0;
          if (age > b.life || age < 0) { bolts.splice(i, 1); continue; }
          const a = age < 50 ? age / 50 : Math.pow(1 - (age - 50) / (b.life - 50), 1.6);
          const flick = 0.75 + 0.25 * Math.sin(age * 0.09);
          ctx.globalAlpha = a * 0.5 * flick; ctx.strokeStyle = "rgb(0,168,255)"; ctx.lineWidth = 5;
          stroke(b.main);
          ctx.globalAlpha = a * flick; ctx.strokeStyle = "rgb(232,251,255)"; ctx.lineWidth = 1.4;
          stroke(b.main);
          ctx.globalAlpha = a * 0.7; ctx.strokeStyle = "rgb(111,227,255)"; ctx.lineWidth = 0.9;
          b.forks.forEach(stroke);
        }
      }
      ctx.globalAlpha = 1; ctx.globalCompositeOperation = "source-over";

      if (!still && dpr > 1 && ++frames > 30) {                // a slow device draws at a lower resolution, once
        slow = slow * 0.95 + (performance.now() - started) * 0.05;
        if (frames > 120 && slow > 14) { dprCap = 1; frames = -1e9; resize(); }
      }
    }

    function loop(now) {
      raf = requestAnimationFrame(loop);
      const gap = dimmed ? 1000 / 30 : 1000 / 60;              // cap 60 fps (30 behind the sign-in panel)
      if (now - last < gap - 2) return;
      last = now;
      frame(now);
    }
    function start() {
      if (still) { frame(t0 + 2000); return; }                 // one still glowing frame
      if (running) return;
      running = true;
      if (!document.hidden && !raf) raf = requestAnimationFrame(loop);
    }
    function stop() { running = false; if (raf) cancelAnimationFrame(raf); raf = 0; }
    document.addEventListener("visibilitychange", () => {
      if (document.hidden) { if (raf) cancelAnimationFrame(raf); raf = 0; hiddenAt = performance.now(); }
      else {
        if (hiddenAt) { t0 += performance.now() - hiddenAt; hiddenAt = 0; }
        if (running && !raf) raf = requestAnimationFrame(loop);
      }
    });
    let pending = 0;
    window.addEventListener("resize", () => { if (!pending) pending = requestAnimationFrame(() => { pending = 0; resize(); }); });
    resize();
    return { start, stop, dim(on) { dimmed = !!on; }, redraw: resize, nodes: M.n };
  }

  window.SXBrain = { create };
})();
