/* SINDHU brain (Prompt 3): a procedural 3D point-cloud brain in WebGL. No library, no network, no image files.
   Two hemispheres with folds (gyri bright, sulci dark), cerebellum, brain stem, a glowing core, an inner neuron web with travelling
   pulses, slow "thought waves", a few short electric arcs, slow rotation, depth-of-field by point size, pointer / tilt parallax.
   No WebGL -> one static 2D frame of the same geometry. prefers-reduced-motion -> one static frame. Pauses when the tab is hidden.
   API (same as the old core sphere): window.SXCore.create(canvas, {low, still, mood}) ->
     { start, pause, stop, layout(name, instant), renderOnce, flash(), pulse(), setMood("blue"|"amber"|"red"), running, quality } */
(function () {
  "use strict";
  var TAU = Math.PI * 2;
  var MOODS = { blue: [0.16, 0.56, 1.0], amber: [1.0, 0.62, 0.18], red: [0.62, 0.16, 0.14] };

  function rng(seed) { var s = seed >>> 0; return function () { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; }; }

  function fold(x, y, z) {                        // 0 in a sulcus (narrow dark line), 1 on a gyrus
    var k = 6.4, a = x * k, b = y * k, c = z * k;
    var f = (Math.sin(a * 1.3 + 1.7 * Math.sin(b * 1.1 + 0.9 * Math.sin(c * 1.2))) +
             Math.sin(b * 1.5 + 1.9 * Math.sin(c * 0.9 + 1.3 * Math.sin(a * 1.4))) +
             Math.sin(c * 1.2 + 1.6 * Math.sin(a * 1.0 + 1.1 * Math.sin(b * 1.6)))) / 3;
    var g = Math.abs(f) / 0.3;
    return g > 1 ? 1 : g * g * (3 - 2 * g);
  }

  function build(nSurf, nNeu, nPulse) {
    var R = rng(20261116), pos = [], dat = [], end = [], surf = [];
    function add(x, y, z, br, kind, size, ex, ey, ez) {
      pos.push(x, y, z); dat.push(br, R(), kind, size); end.push(ex || 0, ey || 0, ez || 0);
    }
    var nCer = Math.floor(nSurf * 0.13), nStem = Math.floor(nSurf * 0.03), nHem = nSurf - nCer - nStem, made = 0, guard = 0;
    while (made < nHem && guard++ < nHem * 12) {  // hemispheres
      var u = R() * 2 - 1, th = R() * TAU, rad = Math.sqrt(1 - u * u), ux = Math.cos(th) * rad, uy = u, uz = Math.sin(th) * rad;
      var px = 0.5 * ux, py = 0.6 * uy, pz = 0.86 * uz;
      if (ux < 0) px *= 0.34;                     // flat medial face -> the fissure between the hemispheres
      if (uy < 0) py *= 0.7;                      // flatter underside
      if (uz > 0) { px *= 1 - 0.2 * uz * uz; py *= 1 - 0.1 * uz; } else { py *= 1 + 0.06 * uz; }
      if (uy < -0.25 && ux > 0.2) py -= 0.1 * Math.exp(-((uz - 0.15) * (uz - 0.15)) / 0.12) * (ux - 0.2);   // temporal lobe
      px += 0.185;
      var g = fold(px, py, pz);
      if (R() > 0.03 + 0.97 * g * g) continue;
      var k = 1 + 0.05 * (g - 0.6), side = R() < 0.5 ? -1 : 1;
      add(px * k * side, py * k + 0.08, pz * k, 0.2 + 0.8 * g, 0, 1);
      surf.push(pos.length / 3 - 1); made++;
    }
    for (var i = 0; i < nCer; i++) {              // cerebellum: fine horizontal leaves
      var u2 = R() * 2 - 1, t2 = R() * TAU, r2 = Math.sqrt(1 - u2 * u2);
      var cx = 0.4 * Math.cos(t2) * r2, cy = 0.2 * u2, cz = 0.27 * Math.sin(t2) * r2;
      var st = 0.5 + 0.5 * Math.sin(cy * 95 + cx * 6);
      if (R() > 0.15 + 0.85 * st) { i--; continue; }
      add(cx, cy - 0.36, cz - 0.6, 0.3 + 0.5 * st, 0, 1);
    }
    for (i = 0; i < nStem; i++) {                 // brain stem
      var f2 = R(), a2 = R() * TAU, rr = 0.1 - 0.035 * f2;
      add(Math.cos(a2) * rr, -0.4 - 0.52 * f2, -0.34 + 0.12 * f2 + Math.sin(a2) * rr, 0.45, 0, 1);
    }
    var neu = [];
    for (i = 0; i < nNeu; i++) {                  // inner neurons
      var u3 = R() * 2 - 1, t3 = R() * TAU, r3 = Math.sqrt(1 - u3 * u3), q = Math.pow(R(), 0.45) * 0.86;
      var nx = (0.1 + 0.5 * Math.abs(Math.cos(t3) * r3) * q) * (R() < 0.5 ? -1 : 1), ny = 0.55 * u3 * q + 0.06, nz = 0.8 * Math.sin(t3) * r3 * q;
      neu.push([nx, ny, nz]); add(nx, ny, nz, 1, 1, 1);
    }
    var links = [], pairs = [];
    for (i = 0; i < nNeu; i++) {
      var best = [-1, -1], bd = [9, 9];
      for (var j = 0; j < nNeu; j++) {
        if (j === i) continue;
        var dx = neu[i][0] - neu[j][0], dy = neu[i][1] - neu[j][1], dz = neu[i][2] - neu[j][2], d = dx * dx + dy * dy + dz * dz;
        if (d < bd[0]) { bd[1] = bd[0]; best[1] = best[0]; bd[0] = d; best[0] = j; } else if (d < bd[1]) { bd[1] = d; best[1] = j; }
      }
      for (var b2 = 0; b2 < 2; b2++) if (best[b2] > i || (best[b2] >= 0 && R() < 0.25)) {
        pairs.push([i, best[b2]]);
        links.push(neu[i][0], neu[i][1], neu[i][2], 0.16, neu[best[b2]][0], neu[best[b2]][1], neu[best[b2]][2], 0.16);
      }
    }
    for (i = 0; i < nPulse && pairs.length; i++) { // synapse pulses travelling along links
      var p = pairs[Math.floor(R() * pairs.length)], A = neu[p[0]], B = neu[p[1]], rev = R() < 0.5;
      if (rev) { var T = A; A = B; B = T; }
      add(A[0], A[1], A[2], 1, 2, 0.5 + R(), B[0], B[1], B[2]);
    }
    add(0, 0.02, -0.05, 0.42, 3, 110); add(0, 0.02, -0.05, 0.10, 3, 420);      // glowing core + wide halo
    return { pos: new Float32Array(pos), dat: new Float32Array(dat), end: new Float32Array(end), n: pos.length / 3,
             links: new Float32Array(links), surf: surf };
  }

  var VS = "attribute vec3 aPos;attribute vec4 aDat;attribute vec3 aEnd;uniform mat3 uRot;uniform vec2 uView;uniform vec2 uOff;" +
    "uniform float uT;uniform float uScale;uniform float uPx;uniform float uFlash;uniform float uAct;varying float vA;varying float vK;" +
    "void main(){float kind=aDat.z;vec3 p=aPos;float f=0.0;" +
    "if(kind>1.5&&kind<2.5){f=fract(uT*0.22*aDat.w+aDat.y);p=mix(aPos,aEnd,f);}" +
    "float wave=smoothstep(0.90,1.0,sin(dot(aPos,vec3(0.6,1.1,2.4))*2.2-uT*0.55))+0.7*smoothstep(0.93,1.0,sin(dot(aPos,vec3(-1.7,0.4,1.3))*2.6-uT*0.36+1.3));" +
    "vec3 q=uRot*p;float z=q.z;float persp=2.7/(2.7-z);gl_Position=vec4(q.xy*persp*uScale*uView+uOff,0.0,1.0);" +
    "float dof=abs(z-0.3);float tw=0.88+0.12*sin(uT*1.3+aDat.y*6.2832);float size;float a;" +
    "if(kind<0.5){size=(2.3+dof*2.2)*persp;a=aDat.x*aDat.x*(0.95+1.3*wave*uAct)*tw/(1.0+dof*dof*2.6);a*=0.22+0.78*smoothstep(-0.7,0.6,z);}" +
    "else if(kind<1.5){size=(2.0+dof*1.6)*persp;a=0.42*tw*uAct;}" +
    "else if(kind<2.5){size=3.4*persp;a=0.95*sin(3.14159*f)*uAct;}" +
    "else{size=aDat.w*uScale*1.6;a=aDat.x*(0.93+0.07*sin(uT*0.4));}" +
    "gl_PointSize=size*uPx;vA=a*(1.0+uFlash*1.6);vK=kind;}";
  var FS = "precision mediump float;varying float vA;varying float vK;uniform vec3 uCol;uniform float uGain;" +
    "void main(){float r=length(gl_PointCoord-0.5)*2.0;float g=clamp(1.0-r,0.0,1.0);g=vK>2.5?g*g*g:(vK<0.5?g:g*g);" +
    "vec3 c=mix(uCol,mix(uCol,vec3(1.0),0.7),(vK>0.5&&vK<2.5)?0.55:clamp(vA*0.25,0.0,0.5));gl_FragColor=vec4(c*g*vA*uGain,1.0);}";
  var LVS = "attribute vec4 aL;uniform mat3 uRot;uniform vec2 uView;uniform vec2 uOff;uniform float uScale;uniform float uGain;varying float vA;" +
    "void main(){vec3 q=uRot*aL.xyz;float persp=2.7/(2.7-q.z);gl_Position=vec4(q.xy*persp*uScale*uView+uOff,0.0,1.0);vA=aL.w*uGain;}";
  var LFS = "precision mediump float;varying float vA;uniform vec3 uCol;void main(){gl_FragColor=vec4(mix(uCol,vec3(1.0),0.3)*vA,1.0);}";

  function prog(gl, vs, fs) {
    function sh(type, src) { var s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s) || "shader"); return s; }
    var p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs)); gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error("link"); return p;
  }

  function create(canvas, opt) {
    opt = opt || {};
    var low = !!opt.low, still = !!opt.still, compact = !!opt.compact;
    var G = build(compact ? 4200 : low ? 16000 : 38000, compact ? 160 : low ? 280 : 480, compact ? 50 : low ? 90 : 170);
    var gl = null;
    try { gl = canvas.getContext("webgl", { alpha: false, antialias: false, powerPreference: "low-power" }) || canvas.getContext("experimental-webgl"); } catch (e) { gl = null; }
    var W = 1, H = 1, dpr = 1, running = false, raf = 0, t0 = performance.now(), tHold = 0;
    var lay = { cx: 0, cy: 0, r: 0.5 }, cur = { cx: 0, cy: 0, r: 0.5 }, ptr = { x: 0, y: 0, tx: 0, ty: 0 };
    var col = (MOODS[opt.mood] || MOODS.blue).slice(), colT = col.slice(), flashV = 0, act = 1, actT = 1;
    var P, L, bufs = {}, arc = { data: new Float32Array(3 * 9 * 2 * 4), until: 0, next: 1.5 }, AR = rng(7);

    function size() {
      dpr = Math.min(window.devicePixelRatio || 1, low || compact ? 1 : 1.5);
      W = Math.max(1, Math.floor((canvas.clientWidth || window.innerWidth) * dpr)); H = Math.max(1, Math.floor((canvas.clientHeight || window.innerHeight) * dpr));
      if (canvas.width !== W || canvas.height !== H) { canvas.width = W; canvas.height = H; }
      if (gl) gl.viewport(0, 0, W, H);
    }
    function target(name) {
      var narrow = W / dpr < 760;
      if (compact) return { cx: 0, cy: 0, r: 0.8 };
      if (name === "side" && !narrow) return { cx: -0.36, cy: 0, r: 0.72 };
      if (name === "side" || name === "top") return { cx: 0, cy: 0.5, r: 0.36 };
      return { cx: 0, cy: narrow ? 0.06 : 0, r: narrow ? 0.86 : 0.9 };
    }
    function layout(name, instant) { lay = target(name); if (instant) cur = { cx: lay.cx, cy: lay.cy, r: lay.r }; if (!running) renderOnce(); }
    function rot(yaw, pitch) {
      var cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
      return [cy, sy * sp, -sy * cp, 0, cp, sp, sy, -cy * sp, cy * cp];          // column-major mat3 = Rx(pitch) * Ry(yaw)
    }
    function newArc(t) {
      var d = arc.data, k = 0, S = G.surf, P3 = G.pos;
      for (var a = 0; a < 3; a++) {
        var i = S[Math.floor(AR() * S.length)] * 3, j = i, tries = 0;
        do { j = S[Math.floor(AR() * S.length)] * 3; var dx = P3[i] - P3[j], dy = P3[i + 1] - P3[j + 1], dz = P3[i + 2] - P3[j + 2]; tries++; }
        while ((dx * dx + dy * dy + dz * dz > 0.12 || j === i) && tries < 60);
        var px = P3[i], py = P3[i + 1], pz = P3[i + 2];
        for (var s = 1; s <= 9; s++) {
          var f = s / 9, jx = (AR() - 0.5) * 0.05, jy = (AR() - 0.5) * 0.05, lift = 1 + 0.07 * Math.sin(Math.PI * f);
          var qx = (P3[i] + (P3[j] - P3[i]) * f) * lift + jx, qy = (P3[i + 1] + (P3[j + 1] - P3[i + 1]) * f) * lift + jy, qz = (P3[i + 2] + (P3[j + 2] - P3[i + 2]) * f) * lift;
          if (s === 9) { qx = P3[j]; qy = P3[j + 1]; qz = P3[j + 2]; }
          d[k++] = px; d[k++] = py; d[k++] = pz; d[k++] = 0.75; d[k++] = qx; d[k++] = qy; d[k++] = qz; d[k++] = 0.75;
          px = qx; py = qy; pz = qz;
        }
      }
      gl.bindBuffer(gl.ARRAY_BUFFER, bufs.arc); gl.bufferData(gl.ARRAY_BUFFER, d, gl.DYNAMIC_DRAW);
      arc.until = t + 0.22; arc.next = t + 1.1 + AR() * 2.2;
    }
    function initGL() {
      P = prog(gl, VS, FS); L = prog(gl, LVS, LFS);
      function buf(data) { var b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW); return b; }
      bufs.pos = buf(G.pos); bufs.dat = buf(G.dat); bufs.end = buf(G.end); bufs.links = buf(G.links); bufs.arc = gl.createBuffer();
      gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.clearColor(0.004, 0.012, 0.035, 1);
    }
    function uni(p, t, m, sc) {
      var mn = Math.min(W, H);
      gl.uniformMatrix3fv(gl.getUniformLocation(p, "uRot"), false, m);
      gl.uniform2f(gl.getUniformLocation(p, "uView"), mn / W, mn / H);
      gl.uniform2f(gl.getUniformLocation(p, "uOff"), cur.cx + ptr.x * 0.012, cur.cy - ptr.y * 0.012);
      gl.uniform1f(gl.getUniformLocation(p, "uScale"), sc);
      gl.uniform3f(gl.getUniformLocation(p, "uCol"), col[0], col[1], col[2]);
    }
    function att(p, name, b, n, stride, off) { var l = gl.getAttribLocation(p, name); if (l < 0) return; gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, n, gl.FLOAT, false, stride || 0, off || 0); }
    function frame(t) {
      for (var k in cur) cur[k] += (lay[k] - cur[k]) * 0.07;
      ptr.x += (ptr.tx - ptr.x) * 0.05; ptr.y += (ptr.ty - ptr.y) * 0.05;
      for (var c = 0; c < 3; c++) col[c] += (colT[c] - col[c]) * 0.05;
      act += (actT - act) * 0.05; flashV *= 0.93;
      var yaw = 0.55 + t * 0.11 + ptr.x * 0.22, pitch = 0.16 + 0.05 * Math.sin(t * 0.21) + ptr.y * 0.12, m = rot(yaw, pitch), sc = cur.r * 1.1;
      if (!gl) return draw2d(m, sc);
      gl.clear(gl.COLOR_BUFFER_BIT);
      gl.useProgram(L); uni(L, t, m, sc);
      gl.uniform1f(gl.getUniformLocation(L, "uGain"), (0.7 + flashV) * act);
      att(L, "aL", bufs.links, 4); gl.drawArrays(gl.LINES, 0, G.links.length / 4);
      if (!still && !compact && t > arc.next) newArc(t);
      if (t < arc.until) { gl.uniform1f(gl.getUniformLocation(L, "uGain"), AR() < 0.75 ? 1 : 0.2); att(L, "aL", bufs.arc, 4); gl.drawArrays(gl.LINES, 0, 54); }
      gl.useProgram(P); uni(P, t, m, sc);
      gl.uniform1f(gl.getUniformLocation(P, "uT"), t); gl.uniform1f(gl.getUniformLocation(P, "uPx"), dpr * Math.max(1.0, Math.min(W, H) / dpr / 760) * (compact ? 0.85 : 1));
      gl.uniform1f(gl.getUniformLocation(P, "uGain"), compact ? 0.5 : 1); gl.uniform1f(gl.getUniformLocation(P, "uFlash"), flashV); gl.uniform1f(gl.getUniformLocation(P, "uAct"), act);
      att(P, "aPos", bufs.pos, 3); att(P, "aDat", bufs.dat, 4); att(P, "aEnd", bufs.end, 3);
      gl.drawArrays(gl.POINTS, 0, G.n);
    }
    function draw2d(m, sc) {                        // no WebGL: one static frame of the same geometry
      var c = canvas.getContext("2d"); if (!c) return;
      var mn = Math.min(W, H) / 2;
      c.globalCompositeOperation = "source-over"; c.fillStyle = "#01030a"; c.fillRect(0, 0, W, H);
      c.globalCompositeOperation = "lighter";
      var rgb = Math.round(col[0] * 255) + "," + Math.round(col[1] * 255) + "," + Math.round(col[2] * 255);
      for (var i = 0; i < G.n; i += 2) {
        if (G.dat[i * 4 + 2] > 0.5) continue;
        var x = G.pos[i * 3], y = G.pos[i * 3 + 1], z = G.pos[i * 3 + 2];
        var qx = m[0] * x + m[3] * y + m[6] * z, qy = m[1] * x + m[4] * y + m[7] * z, qz = m[2] * x + m[5] * y + m[8] * z, p = 2.7 / (2.7 - qz);
        c.fillStyle = "rgba(" + rgb + "," + (0.5 * G.dat[i * 4] * (0.4 + 0.6 * Math.min(1, Math.max(0, (qz + 0.9) / 1.4)))).toFixed(3) + ")";
        c.fillRect(W / 2 + (cur.cx + qx * p * sc) * mn, H / 2 - (cur.cy + qy * p * sc) * mn, 1.6 * dpr, 1.6 * dpr);
      }
    }
    function now() { return (performance.now() - t0) / 1000 + 40; }
    function loop() { if (!running) return; frame(now()); raf = requestAnimationFrame(loop); }
    function renderOnce() { size(); cur = { cx: lay.cx, cy: lay.cy, r: lay.r }; frame(still ? 47.5 : now()); }
    function start() { size(); if (still || !gl) { renderOnce(); return; } if (running) return; running = true; t0 += performance.now() - (tHold || performance.now()); raf = requestAnimationFrame(loop); }
    function pause() { if (!running) return; running = false; tHold = performance.now(); cancelAnimationFrame(raf); }
    var onVis = function () { if (document.hidden) pause(); else if (!still && !stopped) start(); }, stopped = false;
    var onMove = function (e) { ptr.tx = (e.clientX / window.innerWidth - 0.5) * 2; ptr.ty = (e.clientY / window.innerHeight - 0.5) * 2; };
    var onTilt = function (e) { if (e.gamma == null) return; ptr.tx = Math.max(-1, Math.min(1, e.gamma / 30)); ptr.ty = Math.max(-1, Math.min(1, (e.beta - 45) / 30)); };
    var onResize = function () { size(); if (!running) renderOnce(); };
    function stop() { stopped = true; pause(); document.removeEventListener("visibilitychange", onVis); window.removeEventListener("pointermove", onMove);
      window.removeEventListener("deviceorientation", onTilt); window.removeEventListener("resize", onResize); }
    if (gl) { try { initGL(); } catch (e) { gl = null; } }
    size(); lay = target("center"); cur = { cx: lay.cx, cy: lay.cy, r: lay.r };
    document.addEventListener("visibilitychange", onVis); window.addEventListener("resize", onResize);
    if (!still && !compact) { window.addEventListener("pointermove", onMove, { passive: true }); window.addEventListener("deviceorientation", onTilt, { passive: true }); }
    return { start: start, pause: pause, stop: stop, layout: layout, renderOnce: renderOnce,
      flash: function () { flashV = 1; if (!running) renderOnce(); }, pulse: function () { flashV = Math.max(flashV, 0.45); if (!running) renderOnce(); },
      setMood: function (name) { colT = (MOODS[name] || MOODS.blue).slice(); actT = name === "red" ? 0.35 : name === "amber" ? 0.7 : 1; if (!running) { col = colT.slice(); act = actT; renderOnce(); } },
      get running() { return running; }, get quality() { return !gl ? "2d" : still ? "still" : low ? "low" : "full"; } };
  }
  window.SXCore = { create: create };
  window.SXBrain = { create: create };
})();
