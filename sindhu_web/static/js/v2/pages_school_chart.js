/* School > Chart workbench (owner only): candlesticks + volume, crosshair legend, layers (regime, support/resistance, sweeps, order blocks, FVG, candle patterns,
   swings, moving averages, simulated trades), replay mode (annotations appear only at their confirmed_at), lazy history, UTC/PKT toggle, log scale.
   Library: lightweight-charts 4.2.3 (vendored, Apache-2.0). Zones are drawn on a canvas overlay in sync with the chart. Paper trading only. */
(function () {
  "use strict";
  const S2 = window.S2, esc = S2.esc, icon = S2.icon;
  const LIB = "vendor/lightweight-charts-4.2.3.standalone.production.js";
  const PREF = "sindhu_school_chart_v1";
  const PKT = 5 * 3600;
  const LAYERS = [
    ["regime", "Trend / regime", "#64748b"], ["sr", "Support / Resistance", "#3b82f6"], ["sweep", "Liquidity sweep", "#f59e0b"], ["ob", "Order block", "#8b5cf6"],
    ["fvg", "Fair value gap", "#06b6d4"], ["candle", "Candle patterns", "#ec4899"], ["swing", "Swing points", "#94a3b8"], ["ma", "Moving avg 50 / 200", "#eab308"],
    ["trades", "Simulated trades", "#22c55e"],
  ];
  const TFS = ["15m", "1h", "4h", "1d"];
  const COUNTS = [300, 500, 1000, 1500, 2000, 3000];
  const TFMS = { "15m": 900000, "1h": 3600000, "4h": 14400000, "1d": 86400000 };
  let lib = null, META = null;

  function prefs() {
    const d = { coin: "BTCUSDT", tf: "1h", tz: "UTC", log: false, count: 1500, layers: { regime: true, sr: true, sweep: true, ob: true, fvg: true, candle: false, swing: false, ma: true, trades: false }, pat: "directional" };
    try { const p = JSON.parse(localStorage.getItem(PREF) || "{}"); return Object.assign(d, p, { layers: Object.assign(d.layers, p.layers || {}) }); } catch (e) { return d; }
  }
  function save(p) { try { localStorage.setItem(PREF, JSON.stringify(p)); } catch (e) { /* storage blocked */ } }
  const css = (n, f) => (getComputedStyle(document.documentElement).getPropertyValue(n).trim() || f);
  const prec = p => (p >= 100 ? 2 : p >= 1 ? 4 : p >= 0.01 ? 6 : 8);
  const tip = t => ` <button class="tip" type="button" data-tip="${esc(t)}" aria-label="Ye kya hai?">?</button>`;

  function render(el, o) {
    const P = prefs();
    const st = { cs: [], ann: {}, trades: [], swings: [], n: 0, replay: false, idx: 0, sel: null, loading: false, end: 0, busy: false, hits: [], perf: {} };
    el.innerHTML = `
      <div class="sc-tabs" id="scTabs"></div>
      <details class="sc-explain"><summary>Ye page kya hai?</summary><p class="t-2" id="scPageExplain"></p></details>
      <div class="card sc-bar"><div class="card-b">
        <div class="sc-row">
          <label>Coin <select class="inp" id="scCoin"></select></label>
          <div class="sc-tfs" id="scTf" role="group" aria-label="Timeframe"></div>
          <label>Candles <select class="inp" id="scCount">${COUNTS.map(n => `<option value="${n}">${n}</option>`).join("")}</select></label>
          <div class="sc-tfs" role="group" aria-label="Time zone"><button class="btn sm" type="button" data-tz="UTC">UTC</button><button class="btn sm" type="button" data-tz="PKT">PKT</button></div>
          <label class="sc-chk"><input type="checkbox" id="scLog"> Log scale</label>
          <button class="btn sm" type="button" id="scFit">Fit / reset</button>
          <button class="btn sm" type="button" id="scReplayBtn">Replay</button>
        </div>
        <div class="sc-row sc-replay" id="scReplay" hidden>
          <button class="btn sm" type="button" id="scBack">-1</button><button class="btn sm" type="button" id="scPlay">${icon("play")} Play</button><button class="btn sm" type="button" id="scStep">+1</button>
          <input type="range" id="scSlider" min="0" max="0" value="0" style="flex:1;min-width:140px"><span class="mono" id="scReplayT"></span>
          ${tip("Replay: chart candle ek ek karke chalta hai. Annotation sirf tab dikhta hai jab uska confirmed_at aa chuka ho: yahi 'no look-ahead' ka saboot hai.")}
        </div>
      </div></div>
      <div class="sc-main">
        <div class="card sc-chartcard"><div class="sc-legend mono" id="scLegend"></div>
          <div class="sc-wrap" id="scWrap"><div class="sc-chart" id="scChart"></div><canvas class="sc-ov" id="scOv"></canvas><div class="sc-state" id="scState">Chart load ho raha hai...</div></div>
          <div class="sc-foot t-hint" id="scFoot"></div></div>
        <div class="sc-side">
          <div class="card"><div class="card-h"><h3>Layers</h3><span class="t-hint"><button class="btn sm" type="button" id="scAll">Sab on</button> <button class="btn sm" type="button" id="scNone">Sab off</button></span></div>
            <div class="card-b" id="scLayers"></div></div>
          <div class="card"><div class="card-h"><h3>Selected</h3></div><div class="card-b" id="scInfo"><p class="t-hint">Chart par kisi box, line, marker ya trade par click/tap karo.</p></div></div>
        </div>
      </div>`;
    document.getElementById("scTabs").innerHTML = window.S2.schoolTabs ? window.S2.schoolTabs("school_chart") : "";
    const $ = id => document.getElementById(id);
    // GRAND2 M3: on a phone the Layers/Selected column is a bottom sheet (drawer) opened by a floating button; desktop is unchanged.
    (function sheet() {
      const side = el.querySelector(".sc-side"), main = el.querySelector(".sc-main");
      if (!side || !main) return;
      const fab = document.createElement("button");
      fab.type = "button"; fab.className = "btn primary sc-fab"; fab.textContent = "Layers / Details";
      fab.setAttribute("aria-expanded", "false");
      const close = document.createElement("button");
      close.type = "button"; close.className = "btn sc-sheet-close"; close.textContent = "Band karo";
      side.insertBefore(close, side.firstChild);
      const set = on => { side.classList.toggle("open", on); fab.setAttribute("aria-expanded", on ? "true" : "false"); fab.hidden = on; };
      fab.addEventListener("click", () => set(true)); close.addEventListener("click", () => set(false));
      main.appendChild(fab);
      const info = $("scInfo");
      if (info && window.MutationObserver) new MutationObserver(() => { if (window.matchMedia("(max-width: 900px)").matches && info.querySelector(":not(.t-hint)")) set(true); }).observe(info, { childList: true });
    })();
    let chart = null, series = null, vol = null, ma50 = null, ma200 = null, ro = null, raf = 0, playT = null;

    function tshift(ms) { return Math.floor(ms / 1000) + (P.tz === "PKT" ? PKT : 0); }
    function fmtT(ms) { const d = new Date(ms + (P.tz === "PKT" ? PKT * 1000 : 0)); return d.toISOString().slice(0, 16).replace("T", " ") + " " + P.tz; }

    function state(msg) { const s = $("scState"); s.textContent = msg || ""; s.hidden = !msg; }
    function cutoff() { return st.replay ? st.cs[st.idx][0] + TFMS[P.tf] : Infinity; }
    function shown() { return st.replay ? st.cs.slice(0, st.idx + 1) : st.cs; }

    function layout() {
      const bg = css("--surface-2", "#161b22"), fg = css("--text-2", "#9aa4b2"), gr = css("--line-soft", "rgba(120,130,150,.15)");
      return { layout: { background: { color: bg }, textColor: fg, fontSize: 12 }, grid: { vertLines: { color: gr }, horzLines: { color: gr } }, autoSize: true,
        rightPriceScale: { mode: P.log ? 1 : 0, scaleMargins: { top: 0.06, bottom: 0.24 }, borderColor: gr }, timeScale: { timeVisible: true, secondsVisible: false, rightOffset: 6, borderColor: gr },
        crosshair: { mode: 1 }, localization: { timeFormatter: t => new Date(t * 1000).toISOString().slice(0, 16).replace("T", " ") + " " + P.tz } };
    }

    function ensureChart() {
      if (chart) return;
      const LC = window.LightweightCharts;
      chart = LC.createChart($("scChart"), layout());
      series = chart.addCandlestickSeries({ upColor: "#16a34a", downColor: "#dc2626", borderVisible: false, wickUpColor: "#16a34a", wickDownColor: "#dc2626" });
      vol = chart.addHistogramSeries({ priceFormat: { type: "volume" }, priceScaleId: "vol", lastValueVisible: false, priceLineVisible: false });
      chart.priceScale("vol").applyOptions({ scaleMargins: { top: 0.8, bottom: 0 } });
      ma50 = chart.addLineSeries({ color: "#eab308", lineWidth: 1, priceLineVisible: false, lastValueVisible: false, crosshairMarkerVisible: false });
      ma200 = chart.addLineSeries({ color: "#38bdf8", lineWidth: 1, priceLineVisible: false, lastValueVisible: false, crosshairMarkerVisible: false });
      chart.timeScale().subscribeVisibleTimeRangeChange(schedule);
      chart.timeScale().subscribeVisibleLogicalRangeChange(r => { schedule(); if (r && r.from < 25 && !st.replay) more(); });
      chart.subscribeCrosshairMove(legend);
      chart.subscribeClick(click);
      ro = new ResizeObserver(() => { cancelAnimationFrame(raf); raf = requestAnimationFrame(() => { sizeOv(); draw(); }); });
      ro.observe($("scWrap"));
    }

    function sma(cs, n) {
      const out = []; let s = 0;
      for (let i = 0; i < cs.length; i++) { s += cs[i][4]; if (i >= n) s -= cs[i - n][4]; if (i >= n - 1) out.push({ time: tshift(cs[i][0]), value: s / n }); }
      return out;
    }

    function setData() {
      const cs = shown(), t0 = performance.now();
      series.applyOptions({ priceFormat: { type: "price", precision: prec(cs.length ? cs[cs.length - 1][4] : 1), minMove: Math.pow(10, -prec(cs.length ? cs[cs.length - 1][4] : 1)) } });
      series.setData(cs.map(r => ({ time: tshift(r[0]), open: r[1], high: r[2], low: r[3], close: r[4] })));
      vol.setData(cs.map(r => ({ time: tshift(r[0]), value: r[5], color: r[4] >= r[1] ? "rgba(22,163,74,.45)" : "rgba(220,38,38,.45)" })));
      const on = P.layers.ma;
      ma50.setData(on ? sma(cs, 50) : []); ma200.setData(on ? sma(cs, 200) : []);
      markers();
      st.perf.setData = Math.round(performance.now() - t0);
    }

    // ------------------------------------------------ annotation visibility (no look-ahead in replay)
    const known = a => a.confirmed_at <= cutoff();
    function endOf(a) { const e = a.meta && a.meta.ended_at; return e && e <= cutoff() ? e : null; }
    function srPrice(a) {
      if (!st.replay) return a.p0;
      const pv = (a.meta.pivots || []).filter(q => q[0] <= st.idx);
      return pv.length ? pv.reduce((s, q) => s + q[1], 0) / pv.length : a.p0;
    }
    function patOk(a) {
      if (P.pat === "all") return true;
      if (P.pat === "directional") return a.side !== "neutral";
      return a.meta.name === P.pat;
    }

    function markers() {
      const out = [], L = P.layers, cut = cutoff();
      if (L.sweep) for (const a of st.ann.sweep || []) if (known(a)) out.push({ time: tshift(a.meta.bar_t), position: a.side === "short" ? "aboveBar" : "belowBar", color: "#f59e0b", shape: a.side === "short" ? "arrowDown" : "arrowUp", text: "", _a: a });
      if (L.candle) for (const a of st.ann.candle || []) if (known(a) && patOk(a)) out.push({ time: tshift(a.t0), position: a.side === "short" ? "aboveBar" : "belowBar", color: a.side === "long" ? "#22c55e" : a.side === "short" ? "#ef4444" : "#94a3b8", shape: a.side === "neutral" ? "circle" : a.side === "short" ? "arrowDown" : "arrowUp", text: a.meta.label, _a: a });
      if (L.swing) for (const w of st.swings) if (w.confirmed_at <= cut) out.push({ time: tshift(w.t), position: w.kind === "high" ? "aboveBar" : "belowBar", color: "#94a3b8", shape: "circle", size: 0.4 });
      const first = st.cs.length ? tshift(st.cs[0][0]) : 0;
      const m = out.filter(x => x.time >= first).sort((a, b) => a.time - b.time);
      st.markerAnn = m;
      series.setMarkers(m.map(x => { const y = Object.assign({}, x); delete y._a; return y; }));
    }

    // ------------------------------------------------ overlay canvas
    function sizeOv() {
      const w = $("scWrap"), c = $("scOv"); if (!w || !c) return; const r = window.devicePixelRatio || 1, W = w.clientWidth, H = w.clientHeight;
      if (c.width !== Math.round(W * r) || c.height !== Math.round(H * r)) { c.width = Math.round(W * r); c.height = Math.round(H * r); c.style.width = W + "px"; c.style.height = H + "px"; }
    }
    function schedule() { if (!raf) raf = requestAnimationFrame(() => { raf = 0; draw(); }); }
    const X = ms => { const x = chart.timeScale().timeToCoordinate(tshift(ms)); return x; };
    const Y = p => series.priceToCoordinate(p);

    function draw() {
      if (!chart || !st.cs.length) return;
      const c = $("scOv"); if (!c) return; const ctx = c.getContext("2d"), r = window.devicePixelRatio || 1, W = c.width / r, H = c.height / r, t0 = performance.now();
      ctx.setTransform(r, 0, 0, r, 0, 0); ctx.clearRect(0, 0, W, H);
      st.hits = [];
      const vr = chart.timeScale().getVisibleRange();
      if (!vr) return;
      const vf = vr.from, L = P.layers, cut = cutoff(), sel = st.sel;
      const xs = (ms, edge) => { if (ms === null || ms === undefined) return edge; const x = X(ms); if (x === null || x === undefined) return tshift(ms) < vf ? 0 : null; return x; };
      const hit = (a, x0, y0, x1, y1) => st.hits.push({ a, x0: Math.min(x0, x1), x1: Math.max(x0, x1), y0: Math.min(y0, y1), y1: Math.max(y0, y1) });
      const border = a => (sel && sel.id === a.id ? 2.5 : 1);
      if (L.regime) for (const a of st.ann.regime || []) {
        if (!known(a)) continue;
        const e = a.t1 && a.t1 <= cut ? a.t1 : cut === Infinity ? a.t1 : cut;
        let x0 = xs(a.t0, 0), x1 = xs(e, W); if (x0 === null || x1 === null || x1 < 0 || x0 > W) continue;
        ctx.fillStyle = a.side === "up" ? "rgba(34,197,94,.07)" : a.side === "down" ? "rgba(239,68,68,.07)" : "rgba(148,163,184,.05)";
        ctx.fillRect(x0, 0, Math.max(1, x1 - x0), H * 0.78);
      }
      if (L.fvg) for (const a of st.ann.fvg || []) {
        if (!known(a)) continue;
        const end = endOf(a), x0 = xs(a.t0, 0), x1 = xs(end, W), y0 = Y(a.p0), y1 = Y(a.p1);
        if (x0 === null || x1 === null || y0 === null || y1 === null || x1 < 0 || x0 > W) continue;
        const col = a.side === "long" ? "34,197,94" : "239,68,68";
        ctx.fillStyle = `rgba(${col},${end ? 0.06 : 0.2})`; ctx.strokeStyle = `rgba(${col},${end ? 0.25 : 0.9})`; ctx.lineWidth = border(a);
        ctx.fillRect(x0, Math.min(y0, y1), x1 - x0, Math.abs(y1 - y0)); ctx.strokeRect(x0, Math.min(y0, y1), x1 - x0, Math.abs(y1 - y0)); hit(a, x0, y0, x1, y1);
      }
      if (L.ob) for (const a of st.ann.ob || []) {
        if (!known(a)) continue;
        const end = endOf(a), x0 = xs(a.t0, 0), x1 = xs(end, W), y0 = Y(a.p0), y1 = Y(a.p1);
        if (x0 === null || x1 === null || y0 === null || y1 === null || x1 < 0 || x0 > W) continue;
        ctx.fillStyle = `rgba(139,92,246,${end ? 0.07 : 0.22})`; ctx.strokeStyle = `rgba(139,92,246,${end ? 0.3 : 0.95})`; ctx.lineWidth = border(a);
        ctx.fillRect(x0, Math.min(y0, y1), x1 - x0, Math.abs(y1 - y0)); ctx.strokeRect(x0, Math.min(y0, y1), x1 - x0, Math.abs(y1 - y0));
        ctx.fillStyle = "rgba(139,92,246,.95)"; ctx.font = "11px sans-serif"; ctx.fillText(a.side === "long" ? "OB+" : "OB-", x0 + 3, Math.min(y0, y1) + 11); hit(a, x0, y0, x1, y1);
      }
      if (L.sr) for (const a of st.ann.sr || []) {
        if (!known(a)) continue;
        const y = Y(srPrice(a)), x0 = xs(a.t0, 0); if (y === null || x0 === null) continue;
        ctx.strokeStyle = "rgba(59,130,246," + Math.min(0.95, 0.35 + a.strength * 0.15) + ")"; ctx.lineWidth = Math.min(3, 0.8 + a.strength * 0.4) * (sel && sel.id === a.id ? 1.6 : 1);
        ctx.setLineDash([6, 4]); ctx.beginPath(); ctx.moveTo(Math.max(0, x0), y); ctx.lineTo(W, y); ctx.stroke(); ctx.setLineDash([]);
        ctx.fillStyle = "rgba(59,130,246,.95)"; ctx.font = "11px sans-serif"; ctx.fillText((a.meta.kind === "support" ? "S" : a.meta.kind === "resistance" ? "R" : "S/R") + " x" + a.strength, Math.max(4, W - 60), y - 3);
        hit(a, Math.max(0, x0), y - 4, W, y + 4);
      }
      if (L.sweep) for (const a of st.ann.sweep || []) {
        if (!known(a)) continue;
        const y = Y(a.meta.swept_level), x0 = xs(a.t0, 0), x1 = xs(a.meta.bar_t, W); if (y === null || x0 === null || x1 === null) continue;
        ctx.strokeStyle = "rgba(245,158,11,.8)"; ctx.lineWidth = sel && sel.id === a.id ? 2.5 : 1; ctx.setLineDash([2, 3]); ctx.beginPath(); ctx.moveTo(Math.max(0, x0), y); ctx.lineTo(x1, y); ctx.stroke(); ctx.setLineDash([]);
      }
      if (L.trades) for (const t of st.trades) {
        if (t.decided_at > cut || t.wait) continue;
        const done = t.exit_t && t.exit_t <= cut, x0 = xs(t.entry_t, 0), x1 = xs(done ? t.exit_t : null, W), ye = Y(t.entry), ys = Y(t.stop), yt = Y(t.target);
        if (x0 === null || x1 === null || ye === null || ys === null || yt === null || x1 < 0 || x0 > W) continue;
        const win = done && t.r > 0, lose = done && t.r <= 0;
        ctx.fillStyle = "rgba(34,197,94," + (lose ? 0.05 : 0.14) + ")"; ctx.fillRect(x0, Math.min(ye, yt), x1 - x0, Math.abs(yt - ye));
        ctx.fillStyle = "rgba(239,68,68," + (win ? 0.05 : 0.14) + ")"; ctx.fillRect(x0, Math.min(ye, ys), x1 - x0, Math.abs(ys - ye));
        ctx.strokeStyle = win ? "#22c55e" : lose ? "#ef4444" : "#94a3b8"; ctx.lineWidth = sel && sel.tid === t.entry_t + t.concept ? 2.5 : 1; ctx.strokeRect(x0, Math.min(ys, yt), x1 - x0, Math.abs(yt - ys));
        if (done) { ctx.fillStyle = ctx.strokeStyle; ctx.font = "11px sans-serif"; ctx.fillText((t.r > 0 ? "+" : "") + t.r.toFixed(2) + "R", x0 + 3, Math.min(ys, yt) + 11); }
        st.hits.push({ trade: t, x0, x1, y0: Math.min(ys, yt), y1: Math.max(ys, yt) });
      }
      st.perf.draw = Math.round(performance.now() - t0);
    }

    // ------------------------------------------------ legend + selection
    function legend(param) {
      const el = $("scLegend");
      if (!param || !param.time || !param.seriesData) { const l = st.cs[st.replay ? st.idx : st.cs.length - 1]; if (l) el.innerHTML = lg(l); return; }
      const bar = param.seriesData.get(series), v = param.seriesData.get(vol);
      if (!bar) return;
      el.innerHTML = lg([param.time * 1000 - (P.tz === "PKT" ? PKT * 1000 : 0), bar.open, bar.high, bar.low, bar.close, v ? v.value : 0]);
    }
    function lg(r) {
      const p = prec(r[4]), f = v => Number(v).toFixed(p), up = r[4] >= r[1];
      return `<span class="t-hint">${esc(fmtT(r[0]))}</span> O <b>${f(r[1])}</b> H <b>${f(r[2])}</b> L <b>${f(r[3])}</b> C <b class="${up ? "good" : "bad"}">${f(r[4])}</b> V <b>${Number(r[5]).toLocaleString("en-US", { maximumFractionDigits: 0 })}</b>`;
    }
    function lesson(key) { const l = (META.explain.lessons || {})[key]; return l ? `<p><b>Kya hai:</b> ${esc(l.what)}</p><p><b>SINDHU kaise dekhta hai:</b> ${esc(l.how)}</p><p><b>Aam galtiyan:</b> ${esc(l.mistakes)}</p><p><b>Kyun fail ho sakta hai:</b> ${esc(l.why_fail)}</p>` : ""; }
    function outcomeHtml(o) {
      if (!o) return `<p class="t-hint">Is signal par trade ka koi simulated result nahi (aage candles kam ya stop galat taraf).</p>`;
      const done = o.exit_t && o.exit_t <= cutoff();
      const head = `Entry ${Number(o.entry).toFixed(prec(o.entry))} &middot; stop ${Number(o.stop).toFixed(prec(o.stop))} &middot; target ${Number(o.target).toFixed(prec(o.target))} &middot; net RR ${o.net_rr}`;
      if (o.wait) return `<p><b>SINDHU ka jawab: WAIT.</b> ${head}. Fees ke baad RR 2.0 se kam. ${st.replay && !done ? "" : o.r === null ? "" : "Agar le leta to result " + o.r + " R hota (" + esc(o.reason) + ")."}</p>`;
      if (!done) return `<p><b>Trade lena theek hota.</b> ${head}. Result abhi replay mein chhupa hai.</p>`;
      return `<p><b>Uske baad kya hua:</b> ${head}. Result <b class="${o.r > 0 ? "good" : "bad"}">${o.r > 0 ? "+" : ""}${o.r} R</b> (${esc(o.reason)}), exit ${esc(fmtT(o.exit_t))}.</p>`;
    }
    function select(item) {
      st.sel = item.a ? { id: item.a.id } : item.trade ? { tid: item.trade.entry_t + item.trade.concept } : null;
      const box = $("scInfo");
      if (item.a) {
        const a = item.a, key = a.type === "pattern" ? "candle" : a.type, tm = META.explain.terms;
        box.innerHTML = `<h4>${esc(a.type === "pattern" ? (a.meta.label || "pattern") : a.type.toUpperCase())} <span class="badge">${esc(a.side)}</span></h4>
          <p class="t-hint">Confirmed: ${esc(fmtT(a.confirmed_at))}${tip(tm.confirmed_at)}<br>Strength ${a.strength}${a.meta.equal_level ? " &middot; equal highs/lows" : ""}${a.meta.mitigated ? " &middot; mitigated" : ""}${a.meta.filled ? " &middot; filled" : ""}</p>
          ${a.outcome ? outcomeHtml(a.outcome) : ""}<details><summary>A-to-Z lesson ${tip(tm[key] || "")}</summary>${lesson(key)}</details>`;
      } else if (item.trade) {
        const t = item.trade;
        box.innerHTML = `<h4>Simulated trade <span class="badge">${esc(t.side)}</span></h4><p class="t-hint">${esc(t.name)} &middot; decided ${esc(fmtT(t.decided_at))}</p>${outcomeHtml(t)}
          <p class="t-hint">Ye concept-rule ka simulated trade hai (paper), asli order nahi.</p>`;
      }
      schedule();
    }
    function click(param) {
      if (!param || !param.point) return;
      const x = param.point.x, y = param.point.y;
      if (param.time && st.markerAnn) {
        const m = st.markerAnn.find(q => q._a && q.time === param.time);
        if (m) return select({ a: m._a });
      }
      for (let i = st.hits.length - 1; i >= 0; i--) { const h = st.hits[i]; if (x >= h.x0 && x <= h.x1 && y >= h.y0 && y <= h.y1) return select(h.a ? { a: h.a } : { trade: h.trade }); }
      st.sel = null; $("scInfo").innerHTML = `<p class="t-hint">Chart par kisi box, line, marker ya trade par click/tap karo.</p>`; schedule();
    }

    // ------------------------------------------------ data loading
    async function load(keepView) {
      if (st.busy) return;
      st.busy = true; state("Chart load ho raha hai...");
      const t0 = performance.now(), classes = LAYERS.filter(l => P.layers[l[0]] && ["regime", "sr", "sweep", "ob", "fvg", "candle"].indexOf(l[0]) >= 0).map(l => l[0]);
      let d;
      try { d = await S2.api(`/api/school/chart?coin=${P.coin}&tf=${P.tf}&limit=${P.count}${st.end ? "&end=" + st.end : ""}`, { timeout: 60000 }); }
      catch (e) { st.busy = false; state("Chart load nahi hua: " + e.message); return; }
      st.busy = false;
      if (o.stale()) return;
      if (!d.ok || !d.candles || !d.candles.length) { state("Is range ke liye data nahi hai (" + (d.message || "no data") + "). Thodi der baad dobara try karo."); $("scFoot").textContent = d.detail || ""; return; }
      const prev = keepView && chart ? chart.timeScale().getVisibleRange() : null;
      st.cs = d.candles; st.ann = d.annotations; st.trades = d.trades || []; st.swings = d.swings || []; st.n = d.candles.length; st.cfg = d.config_hash; st.src = d.source;
      st.perf.api = Math.round(performance.now() - t0); st.perf.server = d.timing_ms;
      state("");
      ensureChart(); sizeOv();
      if (st.replay) st.idx = Math.min(st.idx, st.n - 1);
      const t1 = performance.now();
      setData();
      if (prev) { try { chart.timeScale().setVisibleRange(prev); } catch (e) { /* range gone */ } } else if (!st.replay) chart.timeScale().fitContent();
      draw();
      st.perf.render = Math.round(performance.now() - t1);
      window.__schoolPerf = st.perf;
      legend(null); counts(); foot();
      $("scSlider").max = st.n - 1; if (!st.replay) $("scSlider").value = st.n - 1;
    }
    function more() {
      if (st.loading || st.n >= META.max_candles || st.busy) return;
      st.loading = true; const old = P.count; P.count = Math.min(META.max_candles, st.n + 1000);
      load(true).then(() => { st.loading = false; }).catch(() => { st.loading = false; }); P.count = old;
    }
    function foot() {
      const f = st.cs[0][0], l = st.cs[st.cs.length - 1][0];
      $("scFoot").innerHTML = `${esc(P.coin)} ${esc(P.tf)} &middot; ${st.n} closed candles &middot; ${esc(fmtT(f))} to ${esc(fmtT(l))} &middot; source ${esc(st.src || "")} &middot; config ${esc(st.cfg)} &middot; api ${st.perf.api} ms (candles ${st.perf.server.candles}, annotations ${st.perf.server.annotations}), render ${st.perf.render} ms`;
    }
    function counts() {
      const total = k => (st.ann[k] || []).length, cnt = { regime: total("regime"), sr: total("sr"), sweep: total("sweep"), ob: total("ob"), fvg: total("fvg"), candle: total("candle"), swing: st.swings.length, ma: 2, trades: st.trades.filter(t => !t.wait).length };
      $("scLayers").innerHTML = LAYERS.map(l => `<label class="sc-layer"><input type="checkbox" data-l="${l[0]}" ${P.layers[l[0]] ? "checked" : ""}><span class="sc-sw" style="background:${l[2]}"></span><span>${esc(l[1])}</span>${tip(META.explain.terms[l[0] === "candle" ? "pattern" : l[0] === "swing" ? "swing" : l[0]] || "")}<span class="badge">${cnt[l[0]]}</span></label>`).join("") +
        `<label class="sc-layer">Pattern: <select class="inp" id="scPat"><option value="directional">directional</option><option value="all">all</option>${["hammer", "shooting_star", "pin_bar", "bullish_engulfing", "bearish_engulfing", "morning_star", "evening_star", "inside_bar", "doji"].map(n => `<option>${n}</option>`).join("")}</select></label>
         <div class="t-hint">Sirf ek concept: <span id="scOnly"></span></div>`;
      $("scPat").value = P.pat;
      $("scOnly").innerHTML = LAYERS.slice(0, 6).map(l => `<button class="btn sm" type="button" data-only="${l[0]}">${esc(l[1].split(" ")[0])}</button>`).join(" ");
    }

    // ------------------------------------------------ controls
    function relayer() { save(P); if (st.cs.length) { setData(); draw(); counts(); } }
    $("scCoin").innerHTML = META.coins.map(c => `<option>${esc(c)}</option>`).join(""); $("scCoin").value = P.coin; $("scCount").value = P.count; $("scLog").checked = P.log;
    $("scTf").innerHTML = TFS.map(t => `<button class="btn sm ${t === P.tf ? "on" : ""}" type="button" data-tf="${t}">${t}</button>`).join("");
    const tzb = () => document.querySelectorAll("[data-tz]").forEach(b => b.classList.toggle("on", b.dataset.tz === P.tz)); tzb();
    $("scPageExplain").textContent = META.explain.pages.chart;
    $("scCoin").addEventListener("change", e => { P.coin = e.target.value; st.end = 0; save(P); load(); });
    $("scCount").addEventListener("change", e => { P.count = +e.target.value; save(P); load(); });
    $("scTf").addEventListener("click", e => { const b = e.target.closest("[data-tf]"); if (!b) return; P.tf = b.dataset.tf; st.end = 0; save(P); $("scTf").querySelectorAll("button").forEach(x => x.classList.toggle("on", x === b)); load(); });
    document.querySelectorAll("[data-tz]").forEach(b => b.addEventListener("click", () => { P.tz = b.dataset.tz; tzb(); save(P); if (chart) { chart.applyOptions(layout()); setData(); draw(); legend(null); foot(); } }));
    $("scLog").addEventListener("change", e => { P.log = e.target.checked; save(P); if (chart) { chart.priceScale("right").applyOptions({ mode: P.log ? 1 : 0 }); draw(); } });
    $("scFit").addEventListener("click", () => { if (chart) { chart.timeScale().fitContent(); chart.priceScale("right").applyOptions({ autoScale: true }); schedule(); } });
    $("scLayers").addEventListener("change", e => { if (e.target.dataset.l) { P.layers[e.target.dataset.l] = e.target.checked; relayer(); } else if (e.target.id === "scPat") { P.pat = e.target.value; relayer(); } });
    $("scLayers").addEventListener("click", e => { const b = e.target.closest("[data-only]"); if (!b) return; LAYERS.forEach(l => { P.layers[l[0]] = l[0] === b.dataset.only; }); relayer(); });
    $("scAll").addEventListener("click", () => { LAYERS.forEach(l => { P.layers[l[0]] = true; }); relayer(); });
    $("scNone").addEventListener("click", () => { LAYERS.forEach(l => { P.layers[l[0]] = false; }); relayer(); });
    function replayAt(i) {
      st.idx = Math.max(30, Math.min(st.n - 1, i)); $("scSlider").value = st.idx; $("scReplayT").textContent = fmtT(st.cs[st.idx][0]);
      setData(); draw(); legend(null);
    }
    $("scReplayBtn").addEventListener("click", () => {
      st.replay = !st.replay; $("scReplay").hidden = !st.replay; $("scReplayBtn").classList.toggle("on", st.replay);
      if (st.replay) { replayAt(Math.max(60, st.n - 150)); chart.timeScale().scrollToRealTime(); } else { clearInterval(playT); playT = null; setData(); chart.timeScale().fitContent(); draw(); }
    });
    $("scSlider").addEventListener("input", e => replayAt(+e.target.value));
    $("scStep").addEventListener("click", () => replayAt(st.idx + 1)); $("scBack").addEventListener("click", () => replayAt(st.idx - 1));
    $("scPlay").addEventListener("click", () => {
      if (playT) { clearInterval(playT); playT = null; $("scPlay").innerHTML = icon("play") + " Play"; return; }
      $("scPlay").innerHTML = icon("pause") + " Pause"; playT = setInterval(() => { if (st.idx >= st.n - 1) { clearInterval(playT); playT = null; $("scPlay").innerHTML = icon("play") + " Play"; } else replayAt(st.idx + 1); }, 350);
    });
    o.onCleanup && o.onCleanup(() => { clearInterval(playT); if (ro) ro.disconnect(); if (chart) { chart.remove(); chart = null; } });

    (async function boot() {
      try { if (!lib) lib = S2.loadScript(S2.asset(LIB)).then(() => window.LightweightCharts); await lib; } catch (e) { state("Chart library load nahi hui."); return; }
      if (o.stale()) return;
      load();
    })();
  }

  async function page(el, o) {
    try { if (!META) META = await S2.api("/api/school/meta"); } catch (e) { el.innerHTML = S2.errorBlock ? S2.errorBlock(e) : `<p class="error">${esc(e.message)}</p>`; return; }
    if (o.stale()) return;
    render(el, o);
  }
  S2.pages.school_chart = { title: "School Chart", crumb: "Concepts chart par (paper only)", render: page };
})();
