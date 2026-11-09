/* Live chart (master plan V4 U6). BTC only. Candles + live price come from the exchange's PUBLIC feed straight into the browser
   (Binance public REST/WebSocket, OKX as fallback), so the SINDHU server is not loaded. The server only sends small events
   (/api/v4/chart/btc): scan decisions as markers, the latest result per strategy, and entry/stop/target of open paper trades.
   Indicator lines are DISPLAY ONLY: the same formulas as backtest_engine/concepts.py (sma, rolling_high/low, ichimoku_cloud),
   computed here on the exchange candles; the engine's own numbers can differ slightly (different candle source).
   Chart library: TradingView Lightweight Charts 4.2.3 (Apache-2.0), vendored, loaded only on this page. Paper trading only. */
(function () {
  "use strict";

  // ---------------------------------------------------------------- indicator maths (pure; also loaded by tests under node)
  // Each takes plain arrays and returns an array of the same length with null where the window is not full yet.
  function sma(values, n) {                       // concepts.sma: rolling(n).mean() (includes the current bar)
    const out = new Array(values.length).fill(null);
    let sum = 0;
    for (let i = 0; i < values.length; i++) {
      sum += values[i];
      if (i >= n) sum -= values[i - n];
      if (i >= n - 1) out[i] = sum / n;
    }
    return out;
  }
  function rollExt(values, n, fn) {               // rolling(n).max()/min() over the bars up to and including i
    const out = new Array(values.length).fill(null);
    for (let i = n - 1; i < values.length; i++) {
      let v = values[i - n + 1];
      for (let j = i - n + 2; j <= i; j++) v = fn(v, values[j]);
      out[i] = v;
    }
    return out;
  }
  const shift = (a, k) => a.map((_, i) => (i - k >= 0 ? a[i - k] : null));    // pandas .shift(k), k > 0
  const rollingHigh = (v, n) => shift(rollExt(v, n, Math.max), 1);             // concepts.rolling_high (previous n bars)
  const rollingLow = (v, n) => shift(rollExt(v, n, Math.min), 1);              // concepts.rolling_low
  function donchian(high, low, n) {
    const up = rollingHigh(high, n), lo = rollingLow(low, n);
    return { upper: up, lower: lo, mid: up.map((u, i) => (u === null || lo[i] === null ? null : (u + lo[i]) / 2)) };
  }
  function ichimoku(high, low, conv, base, spanB, disp) {    // concepts.ichimoku_cloud (spans shifted +disp, no look-ahead)
    conv = conv || 9; base = base || 26; spanB = spanB || 52; disp = disp || 26;
    const mid = n => { const h = rollExt(high, n, Math.max), l = rollExt(low, n, Math.min); return h.map((x, i) => (x === null || l[i] === null ? null : (x + l[i]) / 2)); };
    const c = mid(conv), b = mid(base), sb = mid(spanB);
    const a = c.map((x, i) => (x === null || b[i] === null ? null : (x + b[i]) / 2));
    return { conversion: c, base: b, spanA: shift(a, disp), spanB: shift(sb, disp) };
  }
  const IND = { sma, rollingHigh, rollingLow, donchian, ichimoku };
  if (typeof module !== "undefined" && module.exports) { module.exports = IND; }
  if (typeof window === "undefined" || !window.S2) return;

  // ---------------------------------------------------------------- page
  const S2 = window.S2, esc = S2.esc, icon = S2.icon;
  const NV = "NOT VERIFIED";
  const LIB = "vendor/lightweight-charts-4.2.3.standalone.production.js";
  const TFS = [["1m", "1m"], ["15m", "15m"], ["1h", "1h"], ["4h", "4h"], ["1d", "1d"]];
  const SEC = { "1m": 60, "15m": 900, "1h": 3600, "4h": 14400, "1d": 86400 };
  const OKX_BAR = { "1m": "1m", "15m": "15m", "1h": "1H", "4h": "4H", "1d": "1Dutc" };
  const REST = ["https://data-api.binance.vision", "https://api.binance.com"];
  const KIND = {
    setup: { label: "Setup mila", color: "#e6b800", shape: "circle", position: "aboveBar", dot: "🟡" },
    buy: { label: "BUY (vote + risk pass)", color: "#16a34a", shape: "arrowUp", position: "belowBar", dot: "🟢" },
    blocked: { label: "Risk ne roka", color: "#dc2626", shape: "square", position: "aboveBar", dot: "🔴" },
  };
  const STATE = { opened: ["✅", "khula (opened)"], match: ["✅", "match"], wait: ["⏳", "wait"], blocked: ["⛔", "risk ne roka"], no_data: ["⚠", "data nahi"] };
  const PREF = "sindhu_chart_v4";
  let lib = null;

  const time = v => (S2.tz ? S2.tz.time(v) : S2.fmt.time(v));
  const price = v => (v === null || v === undefined || isNaN(v) ? "--" : Number(v).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 }));
  const nvBadge = () => `<span class="badge nv" title="Not measured yet">${NV}</span>`;
  function prefs() { try { return Object.assign({ tf: "15m", ma200: true, don: false, ichi: false, marks: true }, JSON.parse(localStorage.getItem(PREF) || "{}")); } catch (e) { return { tf: "15m", ma200: true, don: false, ichi: false, marks: true }; } }
  function savePrefs(p) { try { localStorage.setItem(PREF, JSON.stringify(p)); } catch (e) { /* private mode */ } }
  function css(name, fallback) { const v = getComputedStyle(document.documentElement).getPropertyValue(name).trim(); return v || fallback; }

  async function fetchT(url, ms) {
    const ac = new AbortController(), t = setTimeout(() => ac.abort(), ms || 8000);
    try { return await fetch(url, { signal: ac.signal, cache: "no-store", credentials: "omit", referrerPolicy: "no-referrer" }); }
    finally { clearTimeout(t); }
  }
  async function klines(tf, limit) {               // -> { src, rows: [{time, open, high, low, close}] }, oldest first
    const one = async base => {                    // both Binance hosts race; the first good answer wins (one can be slow)
      const r = await fetchT(`${base}/api/v3/klines?symbol=BTCUSDT&interval=${tf}&limit=${limit}`, 15000);
      const a = r.ok ? await r.json() : null;
      if (!Array.isArray(a) || !a.length) throw new Error("empty");
      return { src: "Binance", rows: a.map(k => ({ time: k[0] / 1000, open: +k[1], high: +k[2], low: +k[3], close: +k[4] })) };
    };
    try { return await Promise.any(REST.map(one)); } catch (e) { /* both failed: OKX */ }
    const r = await fetchT(`https://www.okx.com/api/v5/market/candles?instId=BTC-USDT&bar=${OKX_BAR[tf]}&limit=${Math.min(limit, 300)}`, 15000);
    const d = r.ok ? await r.json() : null;
    if (!d || !Array.isArray(d.data) || !d.data.length) throw new Error("No public candle feed answered (Binance, OKX)");
    return { src: "OKX", rows: d.data.map(k => ({ time: +k[0] / 1000, open: +k[1], high: +k[2], low: +k[3], close: +k[4] })).reverse() };
  }

  // ---------------------------------------------------------------- live feed: Binance WS, then the other Binance host, then OKX
  function liveFeed(tf, onBar, onStatus) {
    const sources = [
      { name: "Binance", url: `wss://data-stream.binance.vision/ws/btcusdt@kline_${tf}` },
      { name: "Binance", url: `wss://stream.binance.com:443/ws/btcusdt@kline_${tf}` },
      { name: "OKX", url: "wss://ws.okx.com:8443/ws/v5/business", sub: { op: "subscribe", args: [{ channel: "candle" + OKX_BAR[tf], instId: "BTC-USDT" }] } },
    ];
    let ws = null, idx = 0, closed = false, tries = 0, lastMsg = 0, ping = 0, watch = 0, retry = 0, everOpen = false;
    function parse(src, data) {
      if (src.name === "OKX") {
        if (data === "pong") return null;
        const m = JSON.parse(data), k = m && m.data && m.data[0];
        return k ? { time: +k[0] / 1000, open: +k[1], high: +k[2], low: +k[3], close: +k[4] } : null;
      }
      const k = JSON.parse(data).k;
      return k ? { time: k.t / 1000, open: +k.o, high: +k.h, low: +k.l, close: +k.c } : null;
    }
    function next(failedBeforeOpen) {
      clearInterval(ping); clearInterval(watch);
      if (closed) return;
      if (failedBeforeOpen) idx = (idx + 1) % sources.length;
      const wait = [500, 1000, 2000, 5000, 10000, 30000][Math.min(tries++, 5)];
      onStatus("wait", sources[idx].name);
      retry = setTimeout(open, wait);
    }
    function open() {
      if (closed) return;
      const src = sources[idx];
      let opened = false;
      try { ws = new WebSocket(src.url); } catch (e) { next(true); return; }
      ws.onopen = () => {
        opened = everOpen = true; tries = 0; lastMsg = Date.now();
        if (src.sub) ws.send(JSON.stringify(src.sub));
        if (src.name === "OKX") ping = setInterval(() => { try { ws.send("ping"); } catch (e) { /* closing */ } }, 25000);
        watch = setInterval(() => { if (Date.now() - lastMsg > 25000) { try { ws.close(); } catch (e) { /* gone */ } } }, 5000);
        onStatus("live", src.name);
      };
      ws.onmessage = ev => {
        lastMsg = Date.now();
        try { const b = parse(src, ev.data); if (b && isFinite(b.close)) onBar(b, src.name); } catch (e) { /* ignore one bad frame */ }
      };
      ws.onerror = () => { /* onclose follows */ };
      ws.onclose = () => { ws = null; next(!opened); };
    }
    open();
    return {
      close() { closed = true; clearTimeout(retry); clearInterval(ping); clearInterval(watch); if (ws) { try { ws.close(); } catch (e) { /* gone */ } } },
      everOpen: () => everOpen,
    };
  }

  // ---------------------------------------------------------------- Ichimoku cloud fill (series primitive: area between span A and B)
  class Cloud {
    constructor() { this._a = []; this._b = []; this._pts = []; const self = this;
      this._view = { zOrder: () => "bottom", renderer: () => ({ draw(target) { self._draw(target); } }) }; }
    attached(p) { this._chart = p.chart; this._series = p.series; this._req = p.requestUpdate; }
    detached() { this._chart = null; }
    setData(a, b) { this._a = a; this._b = b; if (this._req) this._req(); }
    updateAllViews() {
      if (!this._chart) return;
      const ts = this._chart.timeScale(), s = this._series;
      this._pts = this._a.map((p, i) => ({ x: ts.timeToCoordinate(p.time), ya: s.priceToCoordinate(p.value), yb: s.priceToCoordinate(this._b[i].value), up: p.value >= this._b[i].value }));
    }
    paneViews() { return [this._view]; }
    _draw(target) {
      const pts = this._pts;
      target.useMediaCoordinateSpace(({ context: c }) => {
        for (let i = 1; i < pts.length; i++) {
          const p = pts[i - 1], q = pts[i];
          if (p.x === null || q.x === null || p.ya === null || p.yb === null || q.ya === null || q.yb === null) continue;
          c.fillStyle = p.up ? "rgba(22,163,74,0.16)" : "rgba(220,38,38,0.14)";
          c.beginPath(); c.moveTo(p.x, p.ya); c.lineTo(q.x, q.ya); c.lineTo(q.x, q.yb); c.lineTo(p.x, p.yb); c.closePath(); c.fill();
        }
      });
    }
  }

  function style() {
    if (document.getElementById("lcStyle")) return;
    const s = document.createElement("style");
    s.id = "lcStyle";
    s.textContent = `
.lc-wrap{display:grid;grid-template-columns:minmax(0,1fr) 320px;gap:var(--space-4,16px);align-items:start}
.lc-top{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 14px;margin-bottom:10px}
.lc-px{font:600 26px/1.1 var(--font-mono,monospace);font-variant-numeric:tabular-nums}
.lc-feed{display:inline-flex;align-items:center;gap:6px;font-size:var(--fs-12,12px);color:var(--text-2)}
.lc-feed i{width:8px;height:8px;border-radius:50%;background:var(--text-3);display:inline-block}
.lc-feed[data-s=live] i{background:#16a34a;box-shadow:0 0 6px #16a34a}.lc-feed[data-s=wait] i{background:#e6b800}.lc-feed[data-s=down] i{background:#dc2626}
.lc-bar{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;margin:8px 0}
.lc-bar .tabs{margin:0}
.lc-tog{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:var(--fs-13,13px)}
.lc-tog label{display:inline-flex;align-items:center;gap:6px;min-height:32px;cursor:pointer}
.lc-chart{position:relative;height:min(62vh,560px);min-height:300px;border-radius:var(--radius-md,8px);overflow:hidden}
.lc-legend{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:var(--fs-12,12px);color:var(--text-2);margin-top:8px}
.lc-detail{margin-top:8px;font-size:var(--fs-13,13px)}
.lc-ev{list-style:none;margin:0;padding:0;font-size:var(--fs-13,13px)}
.lc-ev li{padding:6px 0;border-top:1px solid var(--line-soft,rgba(128,128,128,.2))}
.lc-ev li:first-child{border-top:0}
.lc-ev .why{color:var(--text-2);font-size:var(--fs-12,12px);overflow-wrap:anywhere}
.lc-scan{font:400 13px/1.7 var(--font-mono,monospace);margin:0}
.lc-scan .row2{display:flex;justify-content:space-between;gap:8px}
.lc-scan .row2 span:first-child{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.lc-side .card-b+.card-b{border-top:1px solid var(--line-soft,rgba(128,128,128,.2))}
@media (max-width:900px){.lc-wrap{grid-template-columns:minmax(0,1fr)}.lc-chart{height:58vh;min-height:280px}.lc-px{font-size:22px}}`;
    document.head.appendChild(s);
  }

  async function render(el, o) {
    style();
    const P = prefs();
    el.innerHTML = `<div class="lc-wrap">
      <section class="card"><div class="card-b">
        <div class="lc-top"><h3 style="margin:0">BTC/USDT</h3><span class="lc-px" id="lcPx">--</span><span class="t-hint" id="lcChg"></span>
          <span class="lc-feed" id="lcFeed" data-s="wait" role="status"><i aria-hidden="true"></i><span>Connecting...</span></span></div>
        <div class="lc-bar"><div id="lcTabs"></div>
          <div class="lc-tog" role="group" aria-label="Lines on the chart">
            <label><input type="checkbox" id="lcMa" ${P.ma200 ? "checked" : ""}>200-day average</label>
            <label><input type="checkbox" id="lcDon" ${P.don ? "checked" : ""}>Donchian (20)</label>
            <label><input type="checkbox" id="lcIchi" ${P.ichi ? "checked" : ""}>Ichimoku cloud</label>
            <label><input type="checkbox" id="lcMarks" ${P.marks ? "checked" : ""}>Markers</label>
            <label title="Chart-concept detections (M2) run in shadow mode and no detections file exists yet, so there is nothing to draw. This switch stays off until there is real data." style="opacity:.6;cursor:not-allowed"><input type="checkbox" id="lcConcepts" disabled aria-describedby="lcConceptsHint">Concept marks (shadow, soon)</label><span class="sr-only" id="lcConceptsHint">Not available yet: no concept detections exist.</span></div></div>
        <div class="lc-chart" id="lcChart" role="img" aria-label="BTC/USDT candle chart"></div>
        <div class="lc-legend"><span>🟡 setup mila</span><span>🟢 BUY (vote + risk pass)</span><span>🔴 risk ne roka (tap = reason)</span>
          <span>--- entry / stop / target (open paper trades)</span></div>
        <div class="lc-detail" id="lcDetail" aria-live="polite"></div>
        <p class="t-hint" style="margin:10px 0 0">Lines are <b>display only</b>: same formulas as the engine's concepts code (SMA, previous-20 high/low,
          Ichimoku 9/26/52), computed in your browser on the exchange's public candles. Live price comes straight from the exchange, not from SINDHU.
          Times UTC + PKT. Chart: <a href="https://www.tradingview.com/" target="_blank" rel="noopener noreferrer">TradingView Lightweight Charts&trade;</a> (Apache-2.0).</p>
      </div></section>
      <aside class="card lc-side" aria-label="Scan and open trades">
        <div class="card-b"><h3 style="margin:0 0 6px" id="lcScanH">BTC scan</h3><div id="lcScan">${S2.skeleton(4, "h-12")}</div></div>
        <div class="card-b"><h3 style="margin:0 0 6px">Open paper trades (BTC)</h3><div id="lcTrades">${S2.skeleton(2, "h-12")}</div></div>
        <div class="card-b"><h3 style="margin:0 0 6px">Recent events</h3><div id="lcEvents">${S2.skeleton(3, "h-12")}</div></div>
      </aside></div>`;
    const $ = id => document.getElementById(id);
    const st = { tf: SEC[P.tf] ? P.tf : "15m", rows: [], daily: [], events: null, feed: null, chart: null, gen: 0, priceLines: [], timers: [] };

    try {
      if (!lib) lib = S2.loadScript(S2.asset(LIB)).then(() => window.LightweightCharts);
      await lib;
    } catch (e) { lib = null; }
    if (o.stale()) return;
    const LC = window.LightweightCharts;
    if (!LC) { $("lcChart").innerHTML = `<div class="chart-empty">Chart library load nahi hui. Page dobara kholo.</div>`; return; }

    const dark = (document.documentElement.getAttribute("data-theme") || "dark") === "dark";
    const txt = css("--text-2", dark ? "#a9b4c0" : "#4b5563"), grid = dark ? "rgba(148,163,184,0.10)" : "rgba(100,116,139,0.14)";
    const chart = LC.createChart($("lcChart"), {
      autoSize: true,
      layout: { background: { type: "solid", color: "transparent" }, textColor: txt, fontFamily: css("--font", "Inter, system-ui, sans-serif"), attributionLogo: true },
      grid: { vertLines: { color: grid }, horzLines: { color: grid } },
      rightPriceScale: { borderVisible: false }, timeScale: { borderVisible: false, timeVisible: true, secondsVisible: false },
      crosshair: { mode: LC.CrosshairMode.Normal },
      localization: { timeFormatter: t => time(t) },
    });
    st.chart = chart;
    const candles = chart.addCandlestickSeries({ upColor: "#16a34a", downColor: "#dc2626", wickUpColor: "#16a34a", wickDownColor: "#dc2626", borderVisible: false });
    const line = (color, width, dashed) => chart.addLineSeries({ color, lineWidth: width || 1, lineStyle: dashed ? LC.LineStyle.Dashed : LC.LineStyle.Solid,
      priceLineVisible: false, lastValueVisible: false, crosshairMarkerVisible: false });
    const L = { ma: line("#f59e0b", 2), donU: line("#38bdf8", 1), donL: line("#38bdf8", 1), donM: line("#38bdf8", 1, true),
      conv: line("#60a5fa", 1), base: line("#f472b6", 1), spA: line("rgba(22,163,74,0.8)", 1), spB: line("rgba(220,38,38,0.8)", 1) };
    const cloud = new Cloud();
    L.spA.attachPrimitive(cloud);

    function feedStatus(s, name) {
      const f = $("lcFeed"); if (!f) return;
      f.dataset.s = s;
      f.lastElementChild.textContent = s === "live" ? `Live: ${name} public feed` : s === "down" ? "Feed down" : `Reconnecting (${name})...`;
    }
    const series = (rows, vals) => rows.map((r, i) => (vals[i] === null ? null : { time: r.time, value: vals[i] })).filter(Boolean);

    function ma200Points() {                    // 200-day average of CLOSED daily candles, drawn on any timeframe
      const d = st.daily; if (d.length < 201 || !st.rows.length) return [];
      const closed = d.slice(0, -1), m = sma(closed.map(x => x.close), 200);
      const byDay = new Map(); closed.forEach((x, i) => { if (m[i] !== null) byDay.set(x.time + 86400, m[i]); });  // value known from the next day on
      const dayOf = t => Math.floor(t / 86400) * 86400;
      const val = t => { let k = dayOf(t); for (let g = 0; g < 3 && !byDay.has(k); g++) k -= 86400; return byDay.get(k); };
      const first = st.rows[0].time, last = st.rows[st.rows.length - 1].time, pts = [];
      if (st.tf === "1d") st.rows.forEach(r => { const v = val(r.time); if (v !== undefined) pts.push({ time: r.time, value: v }); });
      else {
        const add = t => { const v = val(t); if (v !== undefined) pts.push({ time: t, value: v }); };
        add(first);
        for (let t = dayOf(first) + 86400; t < last; t += 86400) add(t);
        if (last > first) add(last);
      }
      return pts;
    }

    function drawLines() {
      const rows = st.rows, Pn = prefs();
      const hi = rows.map(r => r.high), lo = rows.map(r => r.low);
      const mp = Pn.ma200 ? ma200Points() : [];
      L.ma.setData(mp);
      const dn = Pn.don ? donchian(hi, lo, 20) : null;
      L.donU.setData(dn ? series(rows, dn.upper) : []); L.donL.setData(dn ? series(rows, dn.lower) : []); L.donM.setData(dn ? series(rows, dn.mid) : []);
      const ic = Pn.ichi ? ichimoku(hi, lo) : null;
      L.conv.setData(ic ? series(rows, ic.conversion) : []); L.base.setData(ic ? series(rows, ic.base) : []);
      const a = ic ? series(rows, ic.spanA) : [], bMap = new Map(ic ? series(rows, ic.spanB).map(p => [p.time, p.value]) : []);
      const aa = a.filter(p => bMap.has(p.time));
      L.spA.setData(a); L.spB.setData(ic ? series(rows, ic.spanB) : []);
      cloud.setData(aa, aa.map(p => ({ time: p.time, value: bMap.get(p.time) })));
      filterRow();
    }

    function filterRow() {                      // the 200d filter line of the scan panel (display only)
      const n = $("lcMaRow"); if (!n) return;
      const d = st.daily, last = st.rows.length ? st.rows[st.rows.length - 1].close : null;
      if (d.length < 201 || last === null) { n.innerHTML = `<span>BTC 200d filter</span><span>${nvBadge()}</span>`; return; }
      const m = sma(d.slice(0, -1).map(x => x.close), 200), v = m[m.length - 1];
      n.innerHTML = `<span>BTC 200d filter</span><span title="Display only: price ${price(last)} vs 200-day average ${price(v)}">${last > v ? "✅ upar" : "❌ neeche"}</span>`;
    }

    function drawMarkers() {
      const ev = st.events, step = SEC[st.tf];
      if (!ev || !prefs().marks || !st.rows.length) { candles.setMarkers([]); return; }
      const first = st.rows[0].time, last = st.rows[st.rows.length - 1].time;
      const ms = [];
      (ev.markers || []).forEach(m => {
        const d = S2.tz ? S2.tz.toDate(m.ts) : new Date(m.ts); if (!d || isNaN(d)) return;
        const t = Math.floor(d.getTime() / 1000 / step) * step;
        if (t < first || t > last || !KIND[m.kind]) return;
        const k = KIND[m.kind];
        ms.push({ time: t, position: k.position, color: k.color, shape: k.shape, text: m.kind === "buy" ? "BUY" : "", id: String(ms.length) });
      });
      ms.sort((a, b) => a.time - b.time);
      candles.setMarkers(ms);
    }

    function drawTrades() {
      st.priceLines.forEach(pl => candles.removePriceLine(pl)); st.priceLines = [];
      const tr = (st.events && st.events.open_trades) || [];
      tr.forEach(t => {
        [["entry", "Entry", "#94a3b8", LC.LineStyle.Solid], ["stop", "Stop", "#dc2626", LC.LineStyle.Dashed], ["target", "Target", "#16a34a", LC.LineStyle.Dashed]]
          .forEach(([k, title, color, ls]) => { if (t[k] > 0) st.priceLines.push(candles.createPriceLine({ price: t[k], color, lineWidth: 1, lineStyle: ls, axisLabelVisible: true, title })); });
      });
    }

    function sidePanels() {
      const ev = st.events;
      if (!ev) { $("lcScan").innerHTML = nvBadge() + `<p class="t-hint">Server events load nahi hue.</p>`; $("lcTrades").innerHTML = nvBadge(); $("lcEvents").innerHTML = nvBadge(); return; }
      const sc = ev.scan || {};
      $("lcScanH").textContent = "BTC scan " + (sc.ts ? time(sc.ts) : "");
      const rows = (sc.rows || []).map(r => { const s = STATE[r.state] || ["?", r.state]; return `<div class="row2" title="${esc(r.reason || "")}"><span>${esc(r.strategy)}${r.timeframe ? "_" + esc(r.timeframe) : ""}</span><span>${s[0]} ${esc(s[1])}</span></div>`; }).join("");
      $("lcScan").innerHTML = `<div class="lc-scan"><div class="row2" id="lcMaRow"></div>${rows || `<div class="row2"><span>Strategies</span><span>${nvBadge()}</span></div>`}
        <div class="row2"><span>Vote</span><span>${sc.vote && sc.vote !== NV ? esc(sc.vote) : nvBadge()}</span></div></div>
        <p class="t-hint" style="margin:6px 0 0">${sc.status === NV ? esc(ev.note || "No BTC scan recorded yet.") : "Latest result per strategy from the engine's decision trace (last " + esc(ev.hours) + " h). Hover a row for the reason."}</p>`;
      filterRow();
      const tr = ev.open_trades || [];
      $("lcTrades").innerHTML = tr.length ? `<dl class="kv">${tr.map(t => `<dt>${esc(t.strategy || "?")}</dt><dd>entry ${price(t.entry)}<br>stop ${t.stop ? price(t.stop) : "--"} / target ${t.target ? price(t.target) : "--"}<br><span class="t-hint">${esc(time(t.opened_at))}</span></dd>`).join("")}</dl>`
        : `<p class="t-hint" style="margin:0">Abhi BTC par koi open paper trade nahi.</p>`;
      const mk = (ev.markers || []).slice(0, 10);
      $("lcEvents").innerHTML = mk.length ? `<ul class="lc-ev">${mk.map(m => `<li>${KIND[m.kind].dot} <b>${esc(KIND[m.kind].label)}</b> - ${esc(m.strategy || "?")} ${esc(m.timeframe || "")}<br>
        <span class="t-hint">${esc(time(m.ts))}</span>${m.reason ? `<div class="why">${esc(m.reason)}</div>` : ""}</li>`).join("")}</ul>`
        : `<p class="t-hint" style="margin:0">Pichle ${esc(ev.hours)} ghante mein BTC par koi setup / BUY / risk-block nahi.</p>`;
    }

    chart.subscribeClick(p => {                // tap a bar with a marker -> show the reason(s)
      const ev = st.events, box = $("lcDetail"); if (!ev || !p || p.time === undefined || !box) return;
      const step = SEC[st.tf];
      const hit = (ev.markers || []).filter(m => { const d = S2.tz ? S2.tz.toDate(m.ts) : new Date(m.ts); return d && Math.floor(d.getTime() / 1000 / step) * step === p.time; });
      box.innerHTML = hit.length ? hit.map(m => `<div>${KIND[m.kind].dot} <b>${esc(KIND[m.kind].label)}</b> ${esc(m.strategy || "")} ${esc(time(m.ts))}: <span class="t-hint">${esc(m.reason || "no reason recorded")}</span></div>`).join("") : "";
    });

    let lastPx = null, drawT = 0;
    function onBar(b) {
      const rows = st.rows; if (!rows.length) return;
      const lastRow = rows[rows.length - 1];
      if (b.time < lastRow.time) return;
      if (b.time === lastRow.time) rows[rows.length - 1] = b; else { rows.push(b); if (rows.length > 1000) rows.shift(); }
      candles.update(b);
      const px = $("lcPx"); if (px) { px.textContent = "$" + price(b.close); px.style.color = lastPx === null ? "" : b.close >= lastPx ? "#16a34a" : "#dc2626"; }
      lastPx = b.close;
      if (Date.now() - drawT > 2000) { drawT = Date.now(); drawLines(); }
      if (b.time !== lastRow.time) drawMarkers();
    }

    async function loadTf(tf) {
      const gen = ++st.gen;
      st.tf = tf; const Pn = prefs(); Pn.tf = tf; savePrefs(Pn);
      if (st.feed) { st.feed.close(); st.feed = null; }
      feedStatus("wait", "Binance");
      try {
        const k = await klines(tf, tf === "1d" ? 400 : 500);
        if (gen !== st.gen || o.stale()) return;
        st.rows = k.rows;
        candles.setData(st.rows);
        const lr = st.rows[st.rows.length - 1], d0 = st.rows[Math.max(0, st.rows.length - Math.round(86400 / SEC[tf]) - 1)];
        $("lcPx").textContent = "$" + price(lr.close);
        if (tf !== "1d" && d0) { const ch = (lr.close / d0.close - 1) * 100; $("lcChg").textContent = (ch >= 0 ? "+" : "") + ch.toFixed(2) + "% 24h"; }
        chart.timeScale().fitContent();
        drawLines(); drawMarkers(); drawTrades();
        st.feed = liveFeed(tf, onBar, feedStatus);
      } catch (e) {
        if (gen !== st.gen) return;
        feedStatus("down", "");
        $("lcDetail").innerHTML = `<span class="badge nv">${NV}</span> Exchange ka public feed jawab nahi de raha (${esc(e.message || "network")}). Internet check karo.`;
      }
    }

    async function loadDaily() {
      try { st.daily = (await klines("1d", 400)).rows; } catch (e) { st.daily = st.daily.length ? st.daily : []; }
      if (o.stale() || st.gen < 0) return;
      drawLines();
      if (st.daily.length < 201) st.timers.push(setTimeout(loadDaily, 30000));    // retry soon; the filter row stays NOT VERIFIED meanwhile
    }
    async function loadEvents() {
      try { st.events = await S2.api("/api/v4/chart/btc?hours=48"); } catch (e) { st.events = null; }
      if (o.stale()) return;
      sidePanels(); drawMarkers(); drawTrades();
    }

    const tog = (id, key) => $(id).addEventListener("change", e => { const Pn = prefs(); Pn[key] = e.target.checked; savePrefs(Pn); drawLines(); drawMarkers(); });
    tog("lcMa", "ma200"); tog("lcDon", "don"); tog("lcIchi", "ichi"); tog("lcMarks", "marks");
    S2.tabs($("lcTabs"), TFS.map(([id, label]) => ({ id, label })), tf => { if (tf !== st.tf || !st.rows.length) loadTf(tf); }, st.tf);
    loadDaily(); loadEvents();
    st.timers.push(setInterval(loadEvents, 60000), setInterval(loadDaily, 3600000));
    S2._cleanup = () => { st.gen++; if (st.feed) st.feed.close(); st.timers.forEach(clearInterval); try { chart.remove(); } catch (e) { /* gone */ } };
  }

  S2.pages.chart = { title: "Chart", crumb: "BTC live - paper trading only", render };
  S2.chartInd = IND;
})();
