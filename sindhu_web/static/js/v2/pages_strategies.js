/* Strategies (master plan V2 PG4 / W6): validation badge, MAIN_WALLET status (eligible / paused + reason, manual un-pause with
   confirm), research-book numbers (clearly "Research - not the wallet"), timeframe; Part B daily strategies with FRAGILE and why. */
(function () {
  "use strict";
  const S2 = window.S2, esc = S2.esc, icon = S2.icon, f = S2.fmt;

  // Master plan V3 X08: plain correlation table of daily returns in the research books (30 / 90 days).
  async function renderCorr(box, o) {
    let rep;
    try { rep = await S2.api("/api/strategies/correlation", { timeout: 30000 }); } catch (e) { rep = null; }
    if (o.stale() || !box) return;
    const intro = `<p class="t-2">Shows how similarly two strategies' daily results move in the research books. Above ${rep && rep.threshold ? rep.threshold : 0.7}
      they count as <strong>the same bet</strong>: MAIN_WALLET then lets them share one 2 % open-risk limit. <strong>n/a</strong> means too few trades
      or too few shared days to say (fewer than ${rep && rep.min_trades ? rep.min_trades : 5} closed trades in the window). Extra caution only; it never makes a limit looser.</p>`;
    if (!rep || !rep.ok || !(rep.strategies || []).length) { box.innerHTML = intro + `<p class="t-hint">No closed research trades yet, so nothing to compare.</p>`; return; }
    const ids = rep.strategies.map(s => s.id);
    const name = {}; rep.strategies.forEach(s => { name[s.id] = s.name; });
    const table = w => {
      const m = ((rep.windows || {})[w] || {}).matrix || {};
      const cell = (a, b) => {
        const v = (m[a] || {})[b];
        if (typeof v !== "number") return `<td class="t-3">n/a</td>`;
        return `<td${a !== b && v > rep.threshold ? ' class="neg"' : ""}>${v.toFixed(2)}</td>`;
      };
      return `<h3 style="margin:12px 0 4px">Last ${w} days</h3><div style="overflow-x:auto"><table class="tbl"><thead><tr><th></th>${ids.map(i => `<th title="${esc(name[i])}">${esc(String(i).slice(0, 8))}</th>`).join("")}</tr></thead>
        <tbody>${ids.map(a => `<tr><th title="${esc(name[a])}">${esc(String(a).slice(0, 8))}</th>${ids.map(b => cell(a, b)).join("")}</tr>`).join("")}</tbody></table></div>`;
    };
    const pairs = Object.keys(rep.windows || {}).flatMap(w => rep.windows[w].same_bet.map(p => `${esc(String(p.a).slice(0, 8))} + ${esc(String(p.b).slice(0, 8))} (${w}d: ${p.corr})`));
    box.innerHTML = intro + table("30") + table("90") +
      `<p class="t-hint" style="margin-top:8px">Same-bet pairs: ${pairs.length ? pairs.join(", ") : "none found"}</p>`;
  }

  async function render(el, o) {
    o.actions.innerHTML = `<a class="btn sm" href="/legacy#strategies">${icon("external-link")}Strategy library (old page)</a>`;
    const [ov, val, sum] = await Promise.all([
      S2.api("/api/paper-trading/strategy-overview", { timeout: 30000 }),
      S2.api("/api/v2/validation").catch(() => ({ classes: {}, benchmark_v2: [] })),
      S2.api("/api/summary").catch(() => ({})),
    ]);
    if (o.stale()) return;
    const classes = val.classes || {};
    const paused = ((sum.wallet || {}).paused_strategies) || {};
    const rows = (ov.strategies || []).map(s => {
      const c = classes[s.strategy_id] || {};
      const p = paused[s.strategy_id];
      return Object.assign({}, s, { vclass: c.class || "NOT VALIDATED", tf: c.entry_tf || "--",
        wallet: p ? "paused" : s.in_paper_trading ? "eligible" : "not active", pause_reason: p ? (p.reason || JSON.stringify(p)) : "" });
    });
    const counts = rows.reduce((a, r) => { a[r.vclass] = (a[r.vclass] || 0) + 1; return a; }, {});
    const active = rows.filter(r => r.in_paper_trading).length;
    el.innerHTML = `
      <div class="ds-grid">
        <div class="card span-3"><div class="stat"><span class="k">Strategies in library</span><span class="v">${rows.length}</span><span class="d">${active} active in paper trading</span></div></div>
        <div class="card span-3"><div class="stat"><span class="k">${S2.badge("ROBUST")}</span><span class="v">${counts.ROBUST || 0}</span><span class="d">passed every backtest rule</span></div></div>
        <div class="card span-3"><div class="stat"><span class="k">${S2.badge("FRAGILE")}</span><span class="v">${counts.FRAGILE || 0}</span><span class="d">some rules passed, not all</span></div></div>
        <div class="card span-3"><div class="stat"><span class="k">${S2.badge("FAILED")}</span><span class="v">${counts.FAILED || 0}</span><span class="d">no edge found in backtests</span></div></div>
      </div>
      <div class="notice" style="margin:16px 0">${icon("info")}<div><strong>Research books are not the wallet.</strong> Every active strategy trades its own paper
        book. MAIN_WALLET ($100) takes a strategy's signal only when every wallet gate passes; a strategy can be paused for the wallet
        automatically (after 20 wallet trades with PF &lt; 0.9 or drawdown &gt; 3 %). Un-pause is manual.</div></div>
      <div id="stTable"></div>
      <h2 style="margin:24px 0 8px">Strategy correlation (same bet check)</h2>
      <div class="card"><div class="card-b" id="stCorr"><span class="t-hint">Loading...</span></div></div>
      <h2 style="margin:24px 0 8px">Daily portfolio strategies (Part B, pre-registered)</h2>
      <div class="ds-grid" id="stBench"></div>`;
    const cols = [
      { key: "name", label: "Strategy", render: (v, r) => `<span>${esc(String(v).slice(0, 56))}</span><div class="t-hint mono">${esc(r.strategy_id)}</div>`, cls: "wrap" },
      { key: "vclass", label: "Backtest", render: v => S2.badge(v) },
      { key: "tf", label: "TF" },
      { key: "wallet", label: "Wallet", render: (v, r) => v === "paused"
          ? `${S2.badge("PAUSED")} <button class="btn sm" type="button" data-unpause="${esc(r.strategy_id)}">Un-pause</button>`
          : v === "eligible" ? `<span class="badge live">eligible</span>` : `<span class="t-3">not active</span>` },
      { key: "closed_trades", label: "Research trades", num: true, fmt: v => f.num(v, 0) },
      { key: "win_rate", label: "Win rate", num: true, fmt: v => f.pct(v, 1) },
      { key: "total_pnl", label: "Research P&L", num: true, fmt: f.signedMoney, cls: v => S2.cls(v) },
      { key: "risk_reward", label: "R:R", num: true, fmt: v => (v ? "1:" + Number(v).toFixed(1) : "--") },
      { key: "bt_pf", label: "Backtest PF", num: true, get: r => (r.backtest || {}).profit_factor, fmt: v => (v === null || v === undefined ? "--" : Number(v).toFixed(2)) },
    ];
    S2.table(document.getElementById("stTable"), { columns: cols, rows, csv: "strategies", sortKey: "closed_trades",
      filters: [{ key: "vclass", label: "Backtest" }, { key: "wallet", label: "Wallet" }, { key: "tf", label: "TF" }],
      searchPlaceholder: "Strategy name or id", emptyTitle: "Library khali hai",
      expand: r => `<dl class="kv" style="max-width:640px"><dt>Pause reason</dt><dd>${esc(r.pause_reason || "--")}</dd>
        <dt>Can activate</dt><dd>${r.can_activate ? "yes" : esc(r.activation_blocked_reason || "no")}</dd>
        <dt>Backtest trades</dt><dd>${f.num((r.backtest || {}).total_trades, 0)}</dd><dt>Backtest net P&L</dt><dd>${f.signedMoney((r.backtest || {}).net_pnl)}</dd>
        <dt>Tags</dt><dd>${esc((r.tags || []).join(", ") || "--")}</dd></dl>` });
    document.getElementById("stTable").addEventListener("click", async e => {
      const b = e.target.closest("[data-unpause]"); if (!b) return;
      e.stopPropagation();
      const id = b.dataset.unpause;
      const ok = await S2.confirm("Un-pause for MAIN_WALLET?", "The wallet may take this strategy's signals again. Every wallet gate still applies.", "Un-pause", false);
      if (!ok) return;
      try { await S2.api("/api/wallet/unpause/" + encodeURIComponent(id), { method: "POST", body: {} }); S2.toast("Un-paused. Wallet gates still apply."); S2.route(); }
      catch (err) { S2.toast("Un-pause failed: " + err.message, "err"); }
    });
    renderCorr(document.getElementById("stCorr"), o);
    const bench = val.benchmark_v2 || [];
    document.getElementById("stBench").innerHTML = bench.length ? bench.map(b => `
      <div class="card span-6"><div class="card-h"><h3>${esc(b.name)}</h3>${S2.badge(b.class)}</div>
        <div class="card-b"><p class="t-2">${esc(b.why)}</p><p class="t-hint" style="margin-top:8px">Timeframe ${esc(b.timeframe)} &middot; local research only &middot;
        <a href="#/backtests?b=${esc(b.id)}">See the backtest</a></p></div></div>`).join("")
      : `<div class="card span-12">${S2.empty("Part B results nahi mile", "paper_trading/benchmark_v2_summary.json is missing.")}</div>`;
  }

  S2.pages.strategies = { title: "Strategies", crumb: "Library, validation, wallet status", render };
})();
