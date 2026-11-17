/* SINDHU sign-in: holographic core sphere, canvas 2D (no library, no network).
   ~800 shell points on a noisy breathing shell + ~260 inner points, 3 nearest-neighbour links each, a few long chords,
   short jagged arcs, ~70 inbound streams with trails, 2 dotted orbit rings, bloom (blurred copy added over the sharp copy).
   Quality drops by itself on slow devices. Exposes window.SXCore.create(canvas, {low, still}). */
(function () {
  "use strict";
  const TAU = Math.PI * 2;
  const CYAN = "95,227,255", WHITE = "214,248,255", AMBER = "255,180,90";

  function rng(seed) {
    let s = seed >>> 0;
    return () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; };
  }
  const ease = t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);

  function build(R) {
    const NS = 800, NC = 260, N = NS + NC;
    const dir = new Float32Array(N * 3), r0 = new Float32Array(N), ph = new Float32Array(N);
    for (let i = 0; i < NS; i++) {                       // even shell (golden-angle spiral) with a little jitter
      const y = 1 - 2 * (i + 0.5) / NS, rad = Math.sqrt(1 - y * y), th = i * 2.399963 + (R() - 0.5) * 0.2;
      dir[i * 3] = Math.cos(th) * rad; dir[i * 3 + 1] = y; dir[i * 3 + 2] = Math.sin(th) * rad;
      r0[i] = 1; ph[i] = R() * TAU;
    }
    for (let i = NS; i < N; i++) {                        // inner core, denser towards the centre
      const u = R() * 2 - 1, th = R() * TAU, rad = Math.sqrt(1 - u * u);
      dir[i * 3] = Math.cos(th) * rad; dir[i * 3 + 1] = u; dir[i * 3 + 2] = Math.sin(th) * rad;
      r0[i] = 0.1 + 0.42 * Math.pow(R(), 1.6); ph[i] = R() * TAU;
    }
    // 3 nearest neighbours per point, inside its own group (shell-shell, inner-inner); each pair once
    const seen = new Set(), links = [];
    const bx = i => dir[i * 3] * r0[i], by = i => dir[i * 3 + 1] * r0[i], bz = i => dir[i * 3 + 2] * r0[i];
    for (let i = 0; i < N; i++) {
      const lo = i < NS ? 0 : NS, hi = i < NS ? NS : N;
      const best = [[1e9, -1], [1e9, -1], [1e9, -1]];
      const x = bx(i), y = by(i), z = bz(i);
      for (let j = lo; j < hi; j++) {
        if (j === i) continue;
        const dx = bx(j) - x, dy = by(j) - y, dz = bz(j) - z, d = dx * dx + dy * dy + dz * dz;
        if (d < best[2][0]) { best[2] = [d, j]; best.sort((a, b) => a[0] - b[0]); }
      }
      for (const [, j] of best) {
        if (j < 0) continue;
        const key = i < j ? i * 4096 + j : j * 4096 + i;
        if (!seen.has(key)) { seen.add(key); links.push(i, j); }
      }
    }
    const chords = [];                                     // long faint chords through the inside
    while (chords.length < 36) {
      const a = Math.floor(R() * NS), b = Math.floor(R() * NS);
      const dot = dir[a * 3] * dir[b * 3] + dir[a * 3 + 1] * dir[b * 3 + 1] + dir[a * 3 + 2] * dir[b * 3 + 2];
      if (dot < -0.3) chords.push(a, b);
    }
    return { NS, NC, N, dir, r0, ph, links: new Uint16Array(links), chords: new Uint16Array(chords) };
  }

  function create(canvas, opts) {
    opts = opts || {};
    const ctx = canvas.getContext("2d");
    const glow = document.createElement("canvas"), gx = glow.getContext("2d");
    const glow2 = document.createElement("canvas"), g2 = glow2.getContext("2d");
    const R = rng(20261107);
    const G = build(R);
    const sx = new Float32Array(G.N), sy = new Float32Array(G.N), sd = new Float32Array(G.N);
    let low = !!opts.low, still = !!opts.still;
    let W = 0, H = 0, dpr = 1;
    let raf = 0, running = false, dead = false, last = 0, t = 0, frames = 0, prevNow = 0;
    const samples = [];
    const ptr = { x: 0, y: 0, tx: 0, ty: 0 };
    // layout: centre + radius, animated between named targets
    let lay = { cx: 0.5, cy: 0.47, r: 0.27 }, from = null, to = null, lt0 = 0, ldur = 1100, target = "center";

    const NSTREAM = 70, TRAIL = 7;
    const streams = [];
    for (let i = 0; i < NSTREAM; i++) streams.push(newStream(R(), true));
    function newStream(_, scatter) {
      return { a: R() * TAU, inc: (R() - 0.5) * 2.4, s: scatter ? R() : 0, v: 0.10 + R() * 0.12, spin: 3 + R() * 3,
        tx: new Float32Array(TRAIL), ty: new Float32Array(TRAIL), n: 0 };
    }
    const arcs = [];

    function targetFor(name) {
      const narrow = W / dpr < 820;
      if (name === "side" && !narrow) return { cx: 0.3, cy: 0.5, r: 0.3 };
      if (name === "side" || name === "top") return { cx: 0.5, cy: 0.2, r: 0.22 };
      return { cx: 0.5, cy: 0.46, r: 0.27 };
    }
    function layout(name, instant) {
      target = name;
      const goal = targetFor(name);
      if (instant || still) { lay = goal; from = to = null; if (still) renderOnce(); return; }
      from = { ...lay }; to = goal; lt0 = performance.now();
    }

    function resize() {
      dpr = Math.min(window.devicePixelRatio || 1, low ? 1 : 1.25);
      const w = canvas.clientWidth || window.innerWidth, h = canvas.clientHeight || window.innerHeight;
      W = Math.max(1, Math.round(w * dpr)); H = Math.max(1, Math.round(h * dpr));
      canvas.width = W; canvas.height = H;
      glow.width = Math.max(1, W >> 2); glow.height = Math.max(1, H >> 2);
      glow2.width = Math.max(1, W >> 3); glow2.height = Math.max(1, H >> 3);
      if (!from) lay = targetFor(target);
      if (still || !running) renderOnce();
    }

    function project(time) {
      const { dir, r0, ph, NS, N } = G;
      const yaw = time * 0.11 + ptr.x * 0.35, pitch = 0.32 + ptr.y * 0.22;
      const cyw = Math.cos(yaw), syw = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
      const S = Math.min(W, H) * lay.r, cx = W * lay.cx, cy = H * lay.cy, D = 3.4;
      const breathe = 1 + 0.03 * Math.sin(time * 0.9);
      for (let i = 0; i < N; i++) {
        const x0 = dir[i * 3], y0 = dir[i * 3 + 1], z0 = dir[i * 3 + 2];
        let r;
        if (i < NS) r = breathe * (1 + 0.055 * Math.sin(3.1 * x0 + time * 0.7) * Math.sin(2.7 * y0 - time * 0.5) * Math.sin(2.3 * z0 + time * 0.6)
                                     + 0.012 * Math.sin(time * 2.1 + ph[i]));
        else r = r0[i] * (1 + 0.09 * Math.sin(time * 1.6 + ph[i]));
        const x = x0 * r, y = y0 * r, z = z0 * r;
        const x1 = x * cyw + z * syw, z1 = -x * syw + z * cyw;           // yaw
        const y2 = y * cp - z1 * sp, z2 = y * sp + z1 * cp;               // pitch
        const f = D / (D - z2);
        sx[i] = cx + x1 * S * f; sy[i] = cy - y2 * S * f; sd[i] = (z2 + 1.2) / 2.4;
      }
      return { yaw, pitch, S, cx, cy, D, cyw, syw, cp, sp };
    }

    function toScreen(P, x, y, z) {
      const x1 = x * P.cyw + z * P.syw, z1 = -x * P.syw + z * P.cyw;
      const y2 = y * P.cp - z1 * P.sp, z2 = y * P.sp + z1 * P.cp;
      const f = P.D / (P.D - z2);
      return [P.cx + x1 * P.S * f, P.cy - y2 * P.S * f, (z2 + 1.2) / 2.4];
    }

    function draw(time, dt) {
      const P = project(time);
      const step = low ? 2 : 1;
      ctx.globalCompositeOperation = "source-over";
      ctx.clearRect(0, 0, W, H);
      // inner glow
      const cg = ctx.createRadialGradient(P.cx, P.cy, 0, P.cx, P.cy, P.S * 0.9);
      cg.addColorStop(0, "rgba(" + CYAN + ",0.16)"); cg.addColorStop(1, "rgba(" + CYAN + ",0)");
      ctx.fillStyle = cg; ctx.fillRect(P.cx - P.S, P.cy - P.S, P.S * 2, P.S * 2);
      // links in 3 depth buckets: one path each
      const L = G.links, bucket = [[], [], []];
      for (let k = 0; k < L.length; k += 2 * step) {
        const a = L[k], b = L[k + 1], d = (sd[a] + sd[b]) / 2;
        bucket[d < 0.38 ? 0 : d < 0.6 ? 1 : 2].push(a, b);
      }
      ctx.lineWidth = 0.7 * dpr;
      const la = [0.05, 0.11, 0.22];
      for (let q = 0; q < 3; q++) {
        const arr = bucket[q]; if (!arr.length) continue;
        ctx.strokeStyle = "rgba(" + CYAN + "," + la[q] + ")";
        ctx.beginPath();
        for (let k = 0; k < arr.length; k += 2) { ctx.moveTo(sx[arr[k]], sy[arr[k]]); ctx.lineTo(sx[arr[k + 1]], sy[arr[k + 1]]); }
        ctx.stroke();
      }
      ctx.strokeStyle = "rgba(" + CYAN + ",0.045)";
      ctx.beginPath();
      for (let k = 0; k < G.chords.length; k += 2) { ctx.moveTo(sx[G.chords[k]], sy[G.chords[k]]); ctx.lineTo(sx[G.chords[k + 1]], sy[G.chords[k + 1]]); }
      ctx.stroke();
      // points
      for (let q = 0; q < 3; q++) {
        ctx.fillStyle = q === 2 ? "rgba(" + WHITE + ",0.95)" : "rgba(" + CYAN + "," + (q ? 0.6 : 0.28) + ")";
        ctx.beginPath();                                   // one path per depth bucket: far fewer draw calls
        for (let i = 0; i < G.N; i += step) {
          const d = sd[i], b = d < 0.38 ? 0 : d < 0.6 ? 1 : 2;
          if (b !== q) continue;
          const s = (i < G.NS ? 0.7 + 1.5 * d : 0.9 + 1.2 * d) * dpr;
          ctx.rect(sx[i] - s / 2, sy[i] - s / 2, s, s);
        }
        ctx.fill();
      }
      // dotted orbit rings
      rings(P, time);
      // inbound streams with trails
      if (!still) streamsDraw(P, dt);
      // short jagged arcs between neighbours on the front
      if (!still) arcsDraw(dt);
      // bloom: the bright parts drawn again into a quarter-size canvas (cheap), softened once more at 1/8, added over the sharp copy
      if (!low && opts.bloom !== false) bloom(bucket[2]);
      ctx.globalCompositeOperation = "source-over";
    }

    function bloom(front) {
      const k = glow.width / W;
      gx.setTransform(1, 0, 0, 1, 0, 0);
      gx.globalCompositeOperation = "source-over";
      gx.clearRect(0, 0, glow.width, glow.height);
      gx.setTransform(k, 0, 0, k, 0, 0);
      gx.globalCompositeOperation = "lighter";
      gx.lineWidth = 3 * dpr;
      gx.strokeStyle = "rgba(" + CYAN + ",0.22)";
      gx.beginPath();
      for (let j = 0; j < front.length; j += 2) { gx.moveTo(sx[front[j]], sy[front[j]]); gx.lineTo(sx[front[j + 1]], sy[front[j + 1]]); }
      gx.stroke();
      gx.fillStyle = "rgba(" + CYAN + ",0.5)";
      gx.beginPath();
      for (let i = 0; i < G.N; i++) {
        if (sd[i] < 0.5) continue;
        const s = 6 * dpr;
        gx.rect(sx[i] - s / 2, sy[i] - s / 2, s, s);
      }
      gx.fill();
      g2.clearRect(0, 0, glow2.width, glow2.height);
      g2.drawImage(glow, 0, 0, glow2.width, glow2.height);
      ctx.globalCompositeOperation = "lighter";
      ctx.globalAlpha = 0.5; ctx.drawImage(glow, 0, 0, W, H);
      ctx.globalAlpha = 0.7; ctx.drawImage(glow2, 0, 0, W, H);
      ctx.globalAlpha = 1;
    }

    function rings(P, time) {
      const spec = [[1.34, 1.18, time * 0.05, 140], [1.62, 1.42, -time * 0.035, 180]];
      for (const [rad, tilt, rot, n] of spec) {
        const ct = Math.cos(tilt), st = Math.sin(tilt);
        ctx.fillStyle = "rgba(" + CYAN + ",0.42)";
        for (let k = 0; k < n; k++) {
          if (k % 4 === 3) continue;                       // dotted with gaps
          const a = k / n * TAU + rot, x = Math.cos(a) * rad, z0 = Math.sin(a) * rad;
          const [px, py, d] = toScreen(P, x, -z0 * st * 0.3, z0 * ct);
          const s = (0.6 + d) * dpr;
          ctx.fillRect(px - s / 2, py - s / 2, s, s);
        }
        const a = rot * 6, [hx, hy] = toScreen(P, Math.cos(a) * rad, -Math.sin(a) * rad * st * 0.3, Math.sin(a) * rad * ct);
        ctx.fillStyle = "rgba(" + WHITE + ",0.9)"; ctx.fillRect(hx - 1.5 * dpr, hy - 1.5 * dpr, 3 * dpr, 3 * dpr);
      }
    }

    function streamsDraw(P, dt) {
      const n = low ? NSTREAM >> 1 : NSTREAM;
      ctx.lineWidth = 1 * dpr;
      for (let i = 0; i < n; i++) {
        const p = streams[i];
        p.s += p.v * dt;
        if (p.s >= 1) { streams[i] = newStream(0, false); continue; }
        const r = 0.08 + 2.3 * Math.pow(1 - p.s, 1.35), th = p.a + p.s * p.spin, ph = p.inc * (1 - p.s * 0.6);
        const [x, y, d] = toScreen(P, Math.cos(th) * Math.cos(ph) * r, Math.sin(ph) * r, Math.sin(th) * Math.cos(ph) * r);
        for (let k = TRAIL - 1; k > 0; k--) { p.tx[k] = p.tx[k - 1]; p.ty[k] = p.ty[k - 1]; }
        p.tx[0] = (x - P.cx) / P.S; p.ty[0] = (y - P.cy) / P.S; p.n = Math.min(TRAIL, p.n + 1);   // relative to the core, so trails follow it when it moves
        const fade = Math.min(1, p.s * 6) * (0.4 + 0.6 * d);
        if (p.n > 1) {
          ctx.strokeStyle = "rgba(" + CYAN + "," + (0.35 * fade).toFixed(3) + ")";
          ctx.beginPath(); ctx.moveTo(P.cx + p.tx[0] * P.S, P.cy + p.ty[0] * P.S);
          for (let k = 1; k < p.n; k++) ctx.lineTo(P.cx + p.tx[k] * P.S, P.cy + p.ty[k] * P.S);
          ctx.stroke();
        }
        ctx.fillStyle = "rgba(" + WHITE + "," + (0.9 * fade).toFixed(3) + ")";
        ctx.fillRect(x - dpr, y - dpr, 2 * dpr, 2 * dpr);
      }
    }

    function arcsDraw(dt) {
      if (arcs.length < (low ? 3 : 7) && R() < (low ? 0.05 : 0.11)) {
        for (let tries = 0; tries < 6; tries++) {
          const k = Math.floor(R() * (G.links.length / 2)) * 2, a = G.links[k], b = G.links[k + 1];
          if (sd[a] > 0.5 && sd[b] > 0.5) { arcs.push({ a, b, life: 0.18 + R() * 0.22, age: 0, warm: R() < 1 / 14 }); break; }
        }
      }
      for (let i = arcs.length - 1; i >= 0; i--) {
        const s = arcs[i]; s.age += dt;
        if (s.age >= s.life) { arcs.splice(i, 1); continue; }
        const x0 = sx[s.a], y0 = sy[s.a], x1 = sx[s.b], y1 = sy[s.b];
        const nx = -(y1 - y0), ny = x1 - x0, len = Math.hypot(nx, ny) || 1, al = 1 - s.age / s.life;
        ctx.strokeStyle = "rgba(" + (s.warm ? AMBER : WHITE) + "," + (0.95 * al).toFixed(3) + ")";
        ctx.lineWidth = 1.2 * dpr;
        ctx.beginPath(); ctx.moveTo(x0, y0);
        for (let k = 1; k < 6; k++) {
          const u = k / 6, j = (R() - 0.5) * 9 * dpr;
          ctx.lineTo(x0 + (x1 - x0) * u + nx / len * j, y0 + (y1 - y0) * u + ny / len * j);
        }
        ctx.lineTo(x1, y1); ctx.stroke();
      }
    }

    function frame(now) {
      if (!running) return;
      raf = requestAnimationFrame(frame);
      const dt = Math.min(0.05, last ? (now - last) / 1000 : 0.016);
      last = now; t += dt;
      // weak device: after a warm-up (first frames include start-up stalls), the median of 60 frames decides; slow -> fewer points, no bloom
      frames++;
      if (!low && frames > 30 && samples.length < 60) {
        samples.push(now - prevNow);
        if (samples.length === 60) {
          const m = samples.slice().sort((x, y) => x - y)[30];
          if (m > 26) { low = true; resize(); }
        }
      }
      prevNow = now;
      canvas.dataset.quality = low ? "low" : "full";
      ptr.x += (ptr.tx - ptr.x) * 0.05; ptr.y += (ptr.ty - ptr.y) * 0.05;
      if (from && to) {
        const u = Math.min(1, (now - lt0) / ldur), e = ease(u);
        lay = { cx: from.cx + (to.cx - from.cx) * e, cy: from.cy + (to.cy - from.cy) * e, r: from.r + (to.r - from.r) * e };
        if (u >= 1) { from = to = null; }
      }
      draw(t, dt);
    }

    function renderOnce() { if (W) { draw(t || 2.5, 0); canvas.dataset.quality = still ? "still" : (low ? "low" : "full"); } }
    function start() {
      if (dead || still || running) { if (still) renderOnce(); return; }
      if (document.hidden) return;
      running = true; last = 0; raf = requestAnimationFrame(frame);
    }
    function pause() { running = false; cancelAnimationFrame(raf); }
    function stop() { pause(); dead = true; cleanup(); }
    const onVis = () => { if (document.hidden) { if (running) { pause(); wasRunning = true; } } else if (wasRunning) { wasRunning = false; start(); } };
    let wasRunning = false;
    const onMove = e => { ptr.tx = (e.clientX / window.innerWidth - 0.5) * 2; ptr.ty = (e.clientY / window.innerHeight - 0.5) * 2; };
    const onResize = () => { resize(); layout(target, true); };
    function cleanup() {
      document.removeEventListener("visibilitychange", onVis);
      window.removeEventListener("pointermove", onMove);
      window.removeEventListener("resize", onResize);
    }
    document.addEventListener("visibilitychange", onVis);
    if (!still) window.addEventListener("pointermove", onMove, { passive: true });
    window.addEventListener("resize", onResize);
    resize();
    return { start, pause, stop, layout, renderOnce, get running() { return running; }, get quality() { return still ? "still" : low ? "low" : "full"; } };
  }

  window.SXCore = { create };
})();
