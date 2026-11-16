/* SINDHU core sphere (Prompt 3 update, replaces the brain). WebGL, no library, no network, no image files.
   A slowly rotating wireframe globe (latitude / longitude lines every 15 degrees, front brighter than back), about 1,500 small light
   points on its surface, a small softly breathing white-blue core, one thin horizontal light streak through the core across the screen,
   two thin orbit rings each carrying one bright dot at its own speed, navy-to-black background, low glow, fine film grain and a faint
   floor reflection. Pauses when the tab is hidden. prefers-reduced-motion -> one static frame. No WebGL -> one static 2D frame.
   API: window.SXCore.create(canvas, {low, still, compact, mood}) ->
     { start, pause, stop, layout(name, instant), renderOnce, flash(), pulse(), setMood("blue"|"amber"|"red"), running, quality } */
(function () {
  "use strict";
  var TAU = Math.PI * 2, DEG = Math.PI / 180;
  var MOODS = { blue: [0.20, 0.62, 1.0], amber: [1.0, 0.62, 0.20], red: [0.70, 0.20, 0.17] };
  var RINGS = [{ r: 1.36, tx: 17 * DEG, tz: 14 * DEG, v: 0.46, ph: 0.6 }, { r: 1.62, tx: 27 * DEG, tz: -19 * DEG, v: -0.29, ph: 3.4 }];

  function rng(seed) { var s = seed >>> 0; return function () { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; }; }
  function ringPoint(k, a) {                       // a point on orbit ring k at angle a (ring lies in XZ, then tilted about X and Z)
    var g = RINGS[k], x = Math.cos(a) * g.r, y = 0, z = Math.sin(a) * g.r;
    var y1 = y * Math.cos(g.tx) - z * Math.sin(g.tx), z1 = y * Math.sin(g.tx) + z * Math.cos(g.tx);
    return [x * Math.cos(g.tz) - y1 * Math.sin(g.tz), x * Math.sin(g.tz) + y1 * Math.cos(g.tz), z1];
  }

  function build(nPts) {
    var v = [], R = rng(20261117), SEG = 72, i, j, a, b;
    function seg(p, q, kind) { v.push(p[0], p[1], p[2], kind, 0, q[0], q[1], q[2], kind, 0); }
    for (i = -75; i <= 75; i += 15) {              // latitude circles
      var y = Math.sin(i * DEG), rr = Math.cos(i * DEG);
      for (j = 0; j < SEG; j++) { a = j / SEG * TAU; b = (j + 1) / SEG * TAU; seg([Math.cos(a) * rr, y, Math.sin(a) * rr], [Math.cos(b) * rr, y, Math.sin(b) * rr], 0); }
    }
    for (i = 0; i < 180; i += 15) {                // longitude great circles
      var cl = Math.cos(i * DEG), sl = Math.sin(i * DEG);
      for (j = 0; j < SEG; j++) { a = j / SEG * TAU; b = (j + 1) / SEG * TAU; seg([Math.cos(a) * cl, Math.sin(a), Math.cos(a) * sl], [Math.cos(b) * cl, Math.sin(b), Math.cos(b) * sl], 0); }
    }
    for (var k = 0; k < 2; k++) for (j = 0; j < 120; j++) seg(ringPoint(k, j / 120 * TAU), ringPoint(k, (j + 1) / 120 * TAU), 2);
    var nLine = v.length / 5;
    for (i = 0; i < nPts; i++) {                   // surface light points (even spiral with a little jitter)
      var yy = 1 - 2 * (i + 0.5) / nPts, rad = Math.sqrt(1 - yy * yy), th = i * 2.399963 + (R() - 0.5) * 0.5;
      v.push(Math.cos(th) * rad, yy, Math.sin(th) * rad, 1, R());
    }
    return { data: new Float32Array(v), nLine: nLine, nPts: nPts };
  }

  var BVS = "attribute vec2 aP;void main(){gl_Position=vec4(aP,0.0,1.0);}";
  var BFS = "precision mediump float;uniform vec2 uC;uniform float uR;uniform vec3 uCol;uniform float uT;uniform float uFlash;uniform float uStreak;" +
    "float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+uT*3.0)*43758.5453);}" +
    "void main(){vec2 p=gl_FragCoord.xy;vec2 d=(p-uC)/uR;float r=length(d);" +
    "vec3 c=mix(vec3(0.006,0.016,0.045),vec3(0.0,0.0,0.004),smoothstep(0.0,2.8,r));" +
    "c+=uCol*0.045*exp(-r*r*0.8);" +
    "float w=0.010*(1.0+uFlash*5.0);float s=exp(-abs(d.y)/w)*(0.08+0.6/(1.0+d.x*d.x*(1.4-uFlash)))*uStreak;" +
    "c+=mix(uCol,vec3(0.86,0.95,1.0),0.6)*s*(0.6+uFlash);" +
    "vec2 f=vec2(d.x*0.9,(d.y+1.5)*6.0);c+=uCol*0.05*exp(-dot(f,f)*0.7);" +
    "c+=(h(p)-0.5)*0.02;gl_FragColor=vec4(max(c,0.0),1.0);}";
  var GVS = "attribute vec3 aPos;attribute vec2 aK;uniform mat3 uRot;uniform vec2 uView;uniform vec2 uOff;uniform float uScale;uniform float uPx;uniform float uT;uniform float uMirror;" +
    "varying float vA;varying float vP;void main(){vec3 q=aK.x<1.5?uRot*aPos:aPos;float z=q.z;if(uMirror>0.5){q.y=-q.y-2.36;}" +
    "float persp=3.4/(3.4-z);gl_Position=vec4(q.xy*persp*uScale*uView+uOff,0.0,1.0);float front=smoothstep(-1.0,1.0,z);float a;" +
    "if(aK.x<0.5){a=0.045+0.33*front*front;}else if(aK.x<1.5){a=(0.10+0.90*front)*(0.72+0.28*sin(uT*1.1+aK.y*6.2832));}else{a=0.07+0.17*smoothstep(-1.6,1.6,z);}" +
    "if(uMirror>0.5){a*=0.10*smoothstep(-3.3,-1.3,q.y);}gl_PointSize=(1.3+1.7*front)*persp*uPx;vA=a;vP=aK.x;}";
  var GFS = "precision mediump float;varying float vA;varying float vP;uniform vec3 uCol;" +
    "void main(){float g=1.0;vec3 c=uCol;if(vP>0.5&&vP<1.5){g=clamp(1.0-length(gl_PointCoord-0.5)*2.0,0.0,1.0);c=mix(uCol,vec3(0.80,0.96,1.0),0.55);}gl_FragColor=vec4(c*g*vA,1.0);}";
  var SVS = "attribute vec4 aS;attribute float aA;uniform vec2 uView;uniform vec2 uOff;uniform float uScale;varying float vA;" +
    "void main(){float persp=3.4/(3.4-aS.z);gl_Position=vec4(aS.xy*persp*uScale*uView+uOff,0.0,1.0);gl_PointSize=aS.w;vA=aA;}";
  var SFS = "precision mediump float;varying float vA;uniform vec3 uCol;" +
    "void main(){float g=clamp(1.0-length(gl_PointCoord-0.5)*2.0,0.0,1.0);g=g*g*g;gl_FragColor=vec4(mix(uCol,vec3(0.90,0.97,1.0),0.75)*g*vA,1.0);}";

  function prog(gl, vs, fs) {
    function sh(type, src) { var s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s) || "shader"); return s; }
    var p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs)); gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error("link"); return p;
  }

  function create(canvas, opt) {
    opt = opt || {};
    var low = !!opt.low, still = !!opt.still, compact = !!opt.compact;
    var G = build(compact ? 700 : 1500), gl = null;
    try { gl = canvas.getContext("webgl", { alpha: false, antialias: true, powerPreference: "low-power" }) || canvas.getContext("experimental-webgl"); } catch (e) { gl = null; }
    var W = 1, H = 1, dpr = 1, running = false, stopped = false, raf = 0, t0 = performance.now(), tHold = 0;
    var lay = { cx: 0, cy: 0, r: 0.5 }, cur = { cx: 0, cy: 0, r: 0.5 }, ptr = { x: 0, y: 0, tx: 0, ty: 0 };
    var col = (MOODS[opt.mood] || MOODS.blue).slice(), colT = col.slice(), flashV = 0, act = 1, actT = 1;
    var PB, PG, PS, bufs = {}, spr = new Float32Array(4 * 5), U = {};

    function size() {
      dpr = Math.min(window.devicePixelRatio || 1, low || compact ? 1.25 : 2);
      W = Math.max(1, Math.floor((canvas.clientWidth || window.innerWidth) * dpr)); H = Math.max(1, Math.floor((canvas.clientHeight || window.innerHeight) * dpr));
      if (canvas.width !== W || canvas.height !== H) { canvas.width = W; canvas.height = H; }
      if (gl) gl.viewport(0, 0, W, H);
    }
    function target(name) {
      var narrow = W / dpr < 760;
      if (compact) return { cx: 0, cy: 0.06, r: 0.5 };
      if (name === "side" && !narrow) return { cx: -0.34, cy: 0.04, r: 0.44 };
      if (name === "side" || name === "top") return { cx: 0, cy: 0.52, r: 0.3 };
      return { cx: 0, cy: 0.06, r: narrow ? 0.5 : 0.46 };
    }
    function layout(name, instant) { lay = target(name); if (instant) cur = { cx: lay.cx, cy: lay.cy, r: lay.r }; if (!running) renderOnce(); }
    function rot(yaw, pitch) {
      var cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
      return [cy, sy * sp, -sy * cp, 0, cp, sp, sy, -cy * sp, cy * cp];
    }
    function u(p, name) { var k = p === PB ? "b" : p === PG ? "g" : "s"; return U[k + name] || (U[k + name] = gl.getUniformLocation(p, name)); }
    function att(p, name, n, stride, off) { var l = gl.getAttribLocation(p, name); if (l < 0) return; gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, n, gl.FLOAT, false, stride, off); }
    function initGL() {
      PB = prog(gl, BVS, BFS); PG = prog(gl, GVS, GFS); PS = prog(gl, SVS, SFS);
      bufs.quad = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, bufs.quad); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
      bufs.geo = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, bufs.geo); gl.bufferData(gl.ARRAY_BUFFER, G.data, gl.STATIC_DRAW);
      bufs.spr = gl.createBuffer();
      gl.disable(gl.DEPTH_TEST); gl.clearColor(0, 0, 0, 1);
    }
    function common(p, sc) {
      var mn = Math.min(W, H);
      gl.uniform2f(u(p, "uView"), mn / W, mn / H); gl.uniform2f(u(p, "uOff"), cur.cx + ptr.x * 0.01, cur.cy - ptr.y * 0.01);
      gl.uniform1f(u(p, "uScale"), sc); gl.uniform3f(u(p, "uCol"), col[0], col[1], col[2]);
    }
    function frame(t) {
      for (var k in cur) cur[k] += (lay[k] - cur[k]) * 0.07;
      ptr.x += (ptr.tx - ptr.x) * 0.05; ptr.y += (ptr.ty - ptr.y) * 0.05;
      for (var c = 0; c < 3; c++) col[c] += (colT[c] - col[c]) * 0.05;
      act += (actT - act) * 0.05; flashV *= 0.94;
      var yaw = t * 0.085 + ptr.x * 0.16, pitch = 0.3 + ptr.y * 0.1, m = rot(yaw, pitch), sc = cur.r;
      if (!gl) return draw2d(m, sc);
      var mn = Math.min(W, H), Rpx = sc * mn / 2, cxp = W / 2 + (cur.cx + ptr.x * 0.01) * W / 2, cyp = H / 2 + (cur.cy - ptr.y * 0.01) * H / 2;
      gl.disable(gl.BLEND);                                  // background: gradient, glow, streak, floor glow, grain
      gl.useProgram(PB); gl.bindBuffer(gl.ARRAY_BUFFER, bufs.quad); att(PB, "aP", 2, 0, 0);
      gl.uniform2f(u(PB, "uC"), cxp, cyp); gl.uniform1f(u(PB, "uR"), Rpx); gl.uniform3f(u(PB, "uCol"), col[0], col[1], col[2]);
      gl.uniform1f(u(PB, "uT"), still ? 1 : t % 60); gl.uniform1f(u(PB, "uFlash"), flashV); gl.uniform1f(u(PB, "uStreak"), (compact ? 0.7 : 1) * (0.55 + 0.45 * act));
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
      gl.useProgram(PG); gl.bindBuffer(gl.ARRAY_BUFFER, bufs.geo); att(PG, "aPos", 3, 20, 0); att(PG, "aK", 2, 20, 12);
      common(PG, sc); gl.uniformMatrix3fv(u(PG, "uRot"), false, m); gl.uniform1f(u(PG, "uT"), t);
      gl.uniform1f(u(PG, "uPx"), dpr * Math.max(1, Rpx / dpr / 230));
      for (var pass = 1; pass >= 0; pass--) {                // 1 = faint floor reflection, 0 = the globe itself
        gl.uniform1f(u(PG, "uMirror"), pass);
        gl.drawArrays(gl.LINES, 0, G.nLine); gl.drawArrays(gl.POINTS, G.nLine, G.nPts);
      }
      var breath = 1 + 0.07 * Math.sin(t * 1.15), fl = 1 + flashV * 1.4, i = 0;
      function sprite(p, sizePx, a) { spr[i++] = p[0]; spr[i++] = p[1]; spr[i++] = p[2]; spr[i++] = sizePx; spr[i++] = a; }
      sprite([0, 0, 0], Rpx * 0.20 * breath * fl, 0.95 * (0.6 + 0.4 * act)); sprite([0, 0, 0], Rpx * 0.75 * breath * fl, 0.20 + 0.5 * flashV);
      sprite(ringPoint(0, RINGS[0].ph + t * RINGS[0].v), Rpx * 0.075, 1); sprite(ringPoint(1, RINGS[1].ph + t * RINGS[1].v), Rpx * 0.06, 0.9);
      gl.useProgram(PS); gl.bindBuffer(gl.ARRAY_BUFFER, bufs.spr); gl.bufferData(gl.ARRAY_BUFFER, spr, gl.DYNAMIC_DRAW);
      att(PS, "aS", 4, 20, 0); att(PS, "aA", 1, 20, 16); common(PS, sc); gl.drawArrays(gl.POINTS, 0, 4);
    }
    function draw2d(m, sc) {                                  // no WebGL: one static frame of the same globe
      var c = canvas.getContext("2d"); if (!c) return;
      var mn = Math.min(W, H) / 2, ox = W / 2 + cur.cx * W / 2, oy = H / 2 - cur.cy * H / 2, d = G.data, rgb = Math.round(col[0] * 255) + "," + Math.round(col[1] * 255) + "," + Math.round(col[2] * 255);
      function pr(i) { var x = d[i], y = d[i + 1], z = d[i + 2], rotd = d[i + 3] < 1.5;
        var qx = rotd ? m[0] * x + m[3] * y + m[6] * z : x, qy = rotd ? m[1] * x + m[4] * y + m[7] * z : y, qz = rotd ? m[2] * x + m[5] * y + m[8] * z : z, p = 3.4 / (3.4 - qz);
        return [ox + qx * p * sc * mn, oy - qy * p * sc * mn, qz]; }
      var bg = c.createRadialGradient(ox, oy, 0, ox, oy, Math.max(W, H) * 0.8); bg.addColorStop(0, "#04112b"); bg.addColorStop(1, "#000002");
      c.globalCompositeOperation = "source-over"; c.fillStyle = bg; c.fillRect(0, 0, W, H); c.globalCompositeOperation = "lighter"; c.lineWidth = dpr;
      for (var i = 0; i < G.nLine * 5; i += 10) { var a = pr(i), b = pr(i + 5), f = Math.max(0, Math.min(1, (a[2] + 1) / 2));
        c.strokeStyle = "rgba(" + rgb + "," + (0.05 + 0.32 * f * f).toFixed(3) + ")"; c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.stroke(); }
      for (i = G.nLine * 5; i < d.length; i += 5) { var q = pr(i), g = Math.max(0, Math.min(1, (q[2] + 1) / 2)); c.fillStyle = "rgba(190,235,255," + (0.1 + 0.8 * g).toFixed(3) + ")"; c.fillRect(q[0], q[1], 1.6 * dpr, 1.6 * dpr); }
      var core = c.createRadialGradient(ox, oy, 0, ox, oy, sc * mn * 0.3); core.addColorStop(0, "rgba(225,245,255,.95)"); core.addColorStop(1, "rgba(" + rgb + ",0)");
      c.fillStyle = core; c.fillRect(ox - sc * mn, oy - sc * mn, sc * mn * 2, sc * mn * 2);
      c.fillStyle = "rgba(190,235,255,.35)"; c.fillRect(0, oy - dpr * 0.5, W, dpr);
    }
    function now() { return (performance.now() - t0) / 1000 + 20; }
    function loop() { if (!running) return; frame(now()); raf = requestAnimationFrame(loop); }
    function renderOnce() { size(); cur = { cx: lay.cx, cy: lay.cy, r: lay.r }; frame(still ? 27.5 : now()); }
    function start() { size(); if (still || !gl) { renderOnce(); return; } if (running || stopped) return; running = true; if (tHold) t0 += performance.now() - tHold; tHold = 0; raf = requestAnimationFrame(loop); }
    function pause() { if (!running) return; running = false; tHold = performance.now(); cancelAnimationFrame(raf); }
    var onVis = function () { if (document.hidden) pause(); else if (!still && !stopped) start(); };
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
      flash: function () { flashV = 1; if (!running) renderOnce(); }, pulse: function () { flashV = Math.max(flashV, 0.5); if (!running) renderOnce(); },
      setMood: function (name) { colT = (MOODS[name] || MOODS.blue).slice(); actT = name === "red" ? 0.35 : name === "amber" ? 0.75 : 1; if (!running) { col = colT.slice(); act = actT; renderOnce(); } },
      get running() { return running; }, get quality() { return !gl ? "2d" : still ? "still" : low ? "low" : "full"; } };
  }
  window.SXCore = { create: create };
})();
