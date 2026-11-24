/* Chart Lab (owner only, PAPER ONLY, SHADOW MODE): full-screen chart + Hinglish checklist + scanner + shadow log. Signals are recorded; no trade is ever opened.
   Closed candles only, overlays come from the frozen School detectors (confirmed_at, no repaint). Library: TradingView Lightweight Charts 4.2.3 (Apache-2.0,
   vendored; attribution link is shown on the chart). */
(function () {
  "use strict";
  const S2 = window.S2, esc = S2.esc, icon = S2.icon;
  const LIB = "vendor/lightweight-charts-4.2.3.standalone.production.js";
  const PREF = "sindhu_chartlab_v1";
  let lib = null;
  const prefs = () => { const d = { coin: "BTCUSDT", tf: "1h" }; try { return Object.assign(d, JSON.parse(localStorage.getItem(PREF) || "{}")); } catch (e) { return d; } };
  const save = p => { try { localStorage.setItem(PREF, JSON.stringify(p)); } catch (e) { /* storage blocked */ } };
  const css = (n, f) => (getComputedStyle(document.documentElement).getPropertyValue(n).trim() || f);
  const prec = p => (p >= 100 ? 2 : p >= 1 ? 4 : p >= 0.01 ? 6 : 8);
  const fmtT = ms => new Date(ms).toISOString().slice(0, 16).replace("T", " ") + " UTC";
  const ICON = { yes: "✅", no: "▫️", info: "ℹ️" };
  const VERD = { "SIGNAL": "good", "WAIT": "warn", "KOI SIGNAL NAHI": "t-hint" };

  async function render(el, o) {
    const P = prefs();
    let M;
    try { M = await S2.api("/api/chartlab/meta"); } catch (e) { el.innerHTML = S2.errorBlock ? S2.errorBlock(e) : `<p class="error">${esc(e.message)}</p>`; return; }
    if (o.stale()) return;
    if (!M.enabled) { el.innerHTML = `<div class="card"><div class="card-b"><p class="t-2">Chart Lab abhi band hai (flag <code>chartlab_shadow</code> OFF).</p></div></div>`; return; }
    el.innerHTML = `
      <div class="cl-root" id="clRoot">
        <div class="cl-banner" role="note"><strong>SHADOW</strong> &mdash; signals only, no trades <span class="t-hint">(sirf record; koi order nahi, MAIN / LAB wallet nahi chhoote)</span></div>
        <details class="sc-explain"><summary>Ye page kya hai?</summary><p class="t-2">Yahan School ke pakke concepts (trend, support/resistance, sweep, order block, FVG, candle pattern) <strong>sirf band (closed) candles</strong> par dikhte hain. Ek baar confirm hua annotation hilta nahi (repaint nahi). Checklist batati hai ki aakhri candle par kaun si cheez maujood hai. Scanner kai coins ek saath dekhta hai aur jo signal bane use "shadow log" mein likhta hai taaki baad mein dekha ja sake ki wo kitna chalta. <strong>Koi paise ya order nahi.</strong> 30 se kam band signals ka nateeja bharose layak nahi.</p></details>
        <div class="card"><div class="card-b"><div class="cl-bar">
          <div class="sc-tfs" id="clTf" role="group" aria-label="Timeframe">${M.tfs.map(t => `<button class="btn sm ${t === P.tf ? "on" : ""}" type="button" data-tf="${t}">${t}</button>`).join("")}</div>
          <label>Coin <select class="inp" id="clCoin">${M.coins.map(c => `<option>${esc(c)}</option>`).join("")}</select></label>
          <button class="btn sm" type="button" id="clFs">Full screen</button>
        </div></div></div>
        <div class="card"><div class="sc-legend mono" id="clLegend"></div>
          <div class="sc-wrap cl-wrap" id="clWrap"><div class="sc-chart" id="clChart"></div><canvas class="sc-ov" id="clOv"></canvas><div class="sc-state" id="clState">Chart load ho raha hai...</div></div>
          <div class="sc-foot t-hint" id="clFoot"></div></div>
        <div class="cl-grid">
          <div class="card"><div class="card-h"><h3>Checklist</h3><span class="badge" id="clVerdict"></span></div><div class="card-b" id="clCheck"><p class="t-hint">...</p></div></div>
          <div class="card"><div class="card-h"><h3>Scanner</h3><span class="t-hint"><button class="btn sm" type="button" id="clScanBtn">Abhi scan</button></span></div><div class="card-b" id="clScan"><p class="t-hint">...</p></div></div>
        </div>
        <div class="card"><div class="card-h"><h3>Shadow log</h3><span class="t-hint" id="clLogHint"></span></div><div class="card-b" id="clLog"><p class="t-hint">...</p></div></div>
      </div>`;
    const $ = id => document.getElementById(id);
    let chart = null, series = null, vol = null, ro = null, raf = 0, poll = null, data = null;
    const state = m => { const s = $("clState"); s.textContent = m || ""; s.hidden = !m; };
    const X = ms => chart.timeScale().timeToCoordinate(Math.floor(ms / 1000));
    const Y = p => series.priceToCoordinate(p);

    function ensureChart() {
      if (chart) return;
      const bg = css("--surface-2", "#161b22"), fg = css("--text-2", "#9aa4b2"), gr = css("--line-soft", "rgba(120,130,150,.15)");
      chart = window.LightweightCharts.createChart($("clChart"), { layout: { background: { color: bg }, textColor: fg, fontSize: 12, attributionLogo: true }, grid: { vertLines: { color: gr }, horzLines: { color: gr } }, autoSize: true,
        rightPriceScale: { scaleMargins: { top: 0.06, bottom: 0.22 }, borderColor: gr }, timeScale: { timeVisible: true, rightOffset: 6, borderColor: gr }, crosshair: { mode: 1 } });
      series = chart.addCandlestickSeries({ upColor: "#16a34a", downColor: "#dc2626", borderVisible: false, wickUpColor: "#16a34a", wickDownColor: "#dc2626" });
      vol = chart.addHistogramSeries({ priceFormat: { type: "volume" }, priceScaleId: "vol", lastValueVisible: false, priceLineVisible: false });
      chart.priceScale("vol").applyOptions({ scaleMargins: { top: 0.8, bottom: 0 } });
      chart.timeScale().subscribeVisibleTimeRangeChange(schedule);
      chart.subscribeCrosshairMove(p => { const b = p && p.seriesData && p.seriesData.get(series); if (b) legend([p.time * 1000, b.open, b.high, b.low, b.close]); });
      ro = new ResizeObserver(() => { cancelAnimationFrame(raf); raf = requestAnimationFrame(() => { sizeOv(); draw(); }); });
      ro.observe($("clWrap"));
      // TradingView Lightweight Charts attribution (Apache-2.0 NOTICE): visible link under the chart
    }
    function sizeOv() { const w = $("clWrap"), c = $("clOv"), r = window.devicePixelRatio || 1; if (!w || !c) return; const W = w.clientWidth, H = w.clientHeight; if (c.width !== Math.round(W * r)) { c.width = Math.round(W * r); c.height = Math.round(H * r); c.style.width = W + "px"; c.style.height = H + "px"; } }
    function schedule() { if (!raf) raf = requestAnimationFrame(() => { raf = 0; draw(); }); }
    function legend(r) { const p = prec(r[4]), f = v => Number(v).toFixed(p); $("clLegend").innerHTML = `<span class="t-hint">${esc(fmtT(r[0]))}</span> O <b>${f(r[1])}</b> H <b>${f(r[2])}</b> L <b>${f(r[3])}</b> C <b>${f(r[4])}</b>`; }

    function draw() {
      if (!chart || !data) return;
      const c = $("clOv"); if (!c) return;   // the page was replaced while a late chart callback was still running
      const ctx = c.getContext("2d"), r = window.devicePixelRatio || 1, W = c.width / r, H = c.height / r;
      ctx.setTransform(r, 0, 0, r, 0, 0); ctx.clearRect(0, 0, W, H);
      const xs = (ms, edge) => { const x = X(ms); return x === null || x === undefined ? edge : x; };
      for (const [k, col, lab] of [["fvg", "6,182,212", "FVG"], ["ob", "139,92,246", "OB"]]) {
        const px = data.candles[data.candles.length - 1][4];
        const open = (data.annotations[k] || []).filter(a => !(a.meta && a.meta.ended_at) && Math.abs((a.p0 + a.p1) / 2 - px) / px < 0.1)   // still-open zones within 10 % of price
          .sort((a, b) => Math.abs((a.p0 + a.p1) / 2 - px) - Math.abs((b.p0 + b.p1) / 2 - px)).slice(0, 5);                               // nearest 5 per type: readable
        for (const a of open) {
          const x0 = xs(a.t0, 0), y0 = Y(a.p0), y1 = Y(a.p1); if (y0 === null || y1 === null || x0 > W) continue;
          ctx.fillStyle = `rgba(${col},.18)`; ctx.strokeStyle = `rgba(${col},.9)`; ctx.lineWidth = 1;
          ctx.fillRect(Math.max(0, x0), Math.min(y0, y1), W - Math.max(0, x0), Math.abs(y1 - y0)); ctx.strokeRect(Math.max(0, x0), Math.min(y0, y1), W - Math.max(0, x0), Math.abs(y1 - y0));
          ctx.fillStyle = `rgba(${col},1)`; ctx.font = "11px sans-serif"; ctx.fillText(lab + (a.side === "long" ? "+" : "-"), Math.max(4, x0 + 3), Math.min(y0, y1) + 11);
        }
      }
      for (const a of data.annotations.sr || []) {                                   // current levels only (re-clustered as touches accumulate)
        const y = Y(a.p0); if (y === null) continue;
        ctx.strokeStyle = "rgba(59,130,246,.8)"; ctx.setLineDash([6, 4]); ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); ctx.setLineDash([]);
        ctx.fillStyle = "rgba(59,130,246,1)"; ctx.font = "11px sans-serif"; ctx.fillText("S/R", Math.max(4, W - 34), y - 3);
      }
    }

    function markers() {
      const first = data.candles[Math.max(0, data.candles.length - 150)][0], out = [];
      for (const a of data.annotations.sweep || []) if (a.meta.bar_t >= first) out.push({ time: Math.floor(a.meta.bar_t / 1000), position: a.side === "short" ? "aboveBar" : "belowBar", color: "#f59e0b", shape: a.side === "short" ? "arrowDown" : "arrowUp", text: "" });
      for (const a of data.annotations.candle || []) if (a.t0 >= first && a.side !== "neutral") out.push({ time: Math.floor(a.t0 / 1000), position: a.side === "short" ? "aboveBar" : "belowBar", color: a.side === "long" ? "#22c55e" : "#ef4444", shape: a.side === "short" ? "arrowDown" : "arrowUp", text: "" });
      out.sort((a, b) => a.time - b.time);
      series.setMarkers(out);
    }

    function checklist(ck) {
      $("clVerdict").textContent = ck.verdict; $("clVerdict").className = "badge " + (VERD[ck.verdict] || "");
      $("clCheck").innerHTML = `<ul class="cl-list">${ck.items.map(i => `<li><span aria-hidden="true">${ICON[i.status]}</span> <strong>${esc(i.label)}</strong><br><span class="t-2">${esc(i.text)}</span></li>`).join("")}</ul>
        <p class="t-hint">Candle band hui: ${esc(fmtT(ck.last_close))}. Ek candle ki deri se (entry candle bhi band honi chahiye).</p>`;
    }

    async function load() {
      state("Chart load ho raha hai...");
      let d;
      try { d = await S2.api(`/api/chartlab/view?coin=${P.coin}&tf=${P.tf}`, { timeout: 60000 }); } catch (e) { state("Chart load nahi hua: " + e.message); return; }
      if (o.stale()) return;
      if (!d.ok || !d.candles) { state(d.message || "Is coin ka data abhi nahi mila. Thodi der baad try karo."); return; }
      data = d; state("");
      ensureChart(); sizeOv();
      const p = prec(d.candles[d.candles.length - 1][4]);
      series.applyOptions({ priceFormat: { type: "price", precision: p, minMove: Math.pow(10, -p) } });
      series.setData(d.candles.map(r => ({ time: Math.floor(r[0] / 1000), open: r[1], high: r[2], low: r[3], close: r[4] })));
      vol.setData(d.candles.map(r => ({ time: Math.floor(r[0] / 1000), value: r[5], color: r[4] >= r[1] ? "rgba(22,163,74,.45)" : "rgba(220,38,38,.45)" })));
      markers(); chart.timeScale().fitContent(); draw(); legend(d.candles[d.candles.length - 1]);
      checklist(d.checklist);
      $("clFoot").innerHTML = `${esc(d.coin)} ${esc(d.tf)} &middot; ${d.candles.length} band candles &middot; source ${esc(d.source)} &middot; config ${esc(d.config_hash)} &middot; chart: <a href="https://www.tradingview.com/" target="_blank" rel="noopener">TradingView Lightweight Charts</a> (Apache-2.0)`;
    }

    async function scanLoad(force) {
      let d;
      try { d = await S2.api("/api/chartlab/scan" + (force ? "?refresh=1" : ""), { timeout: 30000 }); } catch (e) { $("clScan").innerHTML = `<p class="t-hint">Scanner nahi chala: ${esc(e.message)}</p>`; return; }
      if (o.stale()) return;
      const s = d.data;
      if (!s) { $("clScan").innerHTML = `<p class="t-hint">${d.running ? "Scan chal raha hai, 1-2 minute..." : "Abhi scan nahi hua."}</p>`; if (d.running) poll = setTimeout(() => scanLoad(false), 8000); return; }
      const rows = s.rows.filter(r => r.verdict !== "KOI SIGNAL NAHI");
      $("clScan").innerHTML = (rows.length ? `<div style="overflow-x:auto"><table class="tbl dense"><thead><tr><th>Coin</th><th>TF</th><th>Verdict</th><th>Kyun</th></tr></thead><tbody>${rows.map(r => `<tr><td>${esc(r.coin)}</td><td>${esc(r.tf)}</td><td><strong class="${VERD[r.verdict]}">${esc(r.verdict)}</strong></td><td class="t-2">${esc(r.why)}</td></tr>`).join("")}</tbody></table></div>` : `<p class="t-2">Abhi kisi coin par signal nahi (${s.rows.length} jodi dekhi).</p>`) +
        `<p class="t-hint">${esc(s.generated_utc.slice(0, 16).replace("T", " "))} UTC${s.errors.length ? " &middot; " + s.errors.length + " coin fail" : ""}${d.running ? " &middot; naya scan chal raha hai" : ""}</p>`;
      if (d.running) poll = setTimeout(() => scanLoad(false), 8000);
      logLoad();
    }

    async function logLoad() {
      let d;
      try { d = await S2.api("/api/chartlab/log?limit=100"); } catch (e) { return; }
      if (o.stale() || !d.ok) return;
      const s = d.summary;
      $("clLogHint").textContent = `${s.logged} logged, ${s.closed} band, ${s.open} khule, ${s.waits} WAIT`;
      $("clLog").innerHTML = `${s.warning ? `<p class="warn">${esc(s.warning)}</p>` : ""}<p class="t-2">Band signals: win ${s.win_pct === null ? "--" : s.win_pct + " %"}, ausat ${s.avg_r === null ? "--" : s.avg_r + " R"} (fees + slippage ke baad).</p>
        <div style="overflow-x:auto"><table class="tbl dense"><thead><tr><th>Samay (UTC)</th><th>Coin</th><th>TF</th><th>Rule</th><th>Side</th><th class="num">Entry</th><th class="num">RR</th><th>Haal</th><th class="num">R</th></tr></thead><tbody>${
          d.rows.map(r => `<tr><td>${esc(fmtT(r.decided_at))}</td><td>${esc(r.coin)}</td><td>${esc(r.tf)}</td><td>${esc(r.name)}</td><td>${esc(r.side)}</td><td class="num">${Number(r.entry).toPrecision(6)}</td><td class="num">${r.net_rr === null ? "--" : r.net_rr}</td><td>${esc(r.status)}</td><td class="num">${r.r === null ? "--" : r.r}</td></tr>`).join("") || `<tr><td colspan="9" class="t-hint">Abhi koi signal log nahi hua. "Abhi scan" dabao.</td></tr>`}</tbody></table></div>`;
    }

    $("clCoin").value = P.coin;
    $("clCoin").addEventListener("change", e => { P.coin = e.target.value; save(P); load(); });
    $("clTf").addEventListener("click", e => { const b = e.target.closest("[data-tf]"); if (!b) return; P.tf = b.dataset.tf; save(P); $("clTf").querySelectorAll("button").forEach(x => x.classList.toggle("on", x === b)); load(); });
    $("clScanBtn").addEventListener("click", () => scanLoad(true));
    $("clFs").addEventListener("click", () => { const r = $("clRoot"); if (document.fullscreenElement) document.exitFullscreen(); else if (r.requestFullscreen) r.requestFullscreen().catch(() => r.classList.toggle("cl-full")); else r.classList.toggle("cl-full"); });
    document.addEventListener("fullscreenchange", () => { sizeOv(); draw(); });
    o.onCleanup && o.onCleanup(() => { clearTimeout(poll); if (ro) ro.disconnect(); if (chart) { chart.remove(); chart = null; } });

    try { if (!lib) lib = S2.loadScript(S2.asset(LIB)).then(() => window.LightweightCharts); await lib; } catch (e) { state("Chart library load nahi hui."); return; }
    if (o.stale()) return;
    load(); scanLoad(false); logLoad();
  }

  S2.pages.chartlab = { title: "Chart Lab", crumb: "SHADOW: sirf signals, koi trade nahi", render };
})();
