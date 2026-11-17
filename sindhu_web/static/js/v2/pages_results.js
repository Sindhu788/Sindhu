/* Results (Prompt 4 Part E): every strategy under a short name (ST1, ST2, ...; S1 stays the tiered scan) with its real id, status
   (active / inactive / shadow + the reason), the fresh-data backtest result (design vs lockbox) and the owner's manual switch.
   The switch can never bypass a wallet gate: a FAILED strategy can only become "shadow". Paper trading only. */
(function () {
  "use strict";
  const S2 = window.S2, esc = S2.esc, icon = S2.icon, f = S2.fmt;
  const num = (v, d) => (v === null || v === undefined ? "--" : Number(v).toFixed(d === undefined ? 2 : d));
  const VCLS = { PASS: "ROBUST", FAIL: "FAILED", INCONCLUSIVE: "FRAGILE" };
  const STATUS = { active: ["live", "active"], shadow: ["chip-warn", "shadow"], inactive: ["chip-bad", "inactive"] };

  function bars(rows) {
    const withLock = rows.filter(r => r.backtest && r.backtest.lockbox);
    if (!withLock.length) return `<p class="t-hint">Abhi kisi strategy ka lockbox result nahi hai.</p>`;
    const max = { pf: Math.max(2, ...withLock.map(r => r.backtest.lockbox.metrics.profit_factor || 0)), win: 100, n: Math.max(50, ...withLock.map(r => r.backtest.lockbox.metrics.trades)) };
    const bar = (label, v, m, txt, cls) => `<div class="rs-bar"><span class="k">${label}</span><span class="track"><span class="fill ${cls || ""}" style="width:${Math.max(2, Math.min(100, 100 * (v || 0) / m))}%"></span></span><span class="mono">${txt}</span></div>`;
    return withLock.map(r => {
      const m = r.backtest.lockbox.metrics;
      return `<div class="card span-6 rs-chart"><div class="card-h"><h3>${esc(r.short)} <span class="t-3">${esc(r.id)}</span></h3>${S2.badge(VCLS[r.backtest.lockbox.verdict] || "FRAGILE")}</div><div class="card-b">
        ${bar("Profit factor", m.profit_factor, max.pf, num(m.profit_factor), (m.profit_factor || 0) >= 1 ? "good" : "bad")}
        ${bar("Win %", m.win_pct, max.win, num(m.win_pct, 1) + " %")}
        ${bar("Trades", m.trades, max.n, String(m.trades))}
        <p class="t-hint">Profit factor 1.0 = break-even after costs. Lockbox = last ~3 months, opened once.</p></div></div>`;
    }).join("");
  }

  function summaryBlock(sm) {
    if (!sm || !(sm.sized || Object.keys(sm.counts || {}).length)) return "";
    const li = a => a.map(x => `<tr><td><strong>${esc(x.short)}</strong></td><td>${esc(String(x.name).slice(0, 44))}</td><td class="mono">${num(x.pf)}</td><td class="mono">${x.trades}</td><td>${S2.badge(VCLS[x.verdict] || "FRAGILE")}</td></tr>`).join("");
    const tbl = (t, a) => `<div class="card span-6"><div class="card-h"><h3>${t}</h3></div><div class="card-b"><table class="tbl"><thead><tr><th>ST</th><th>Strategy</th><th>PF</th><th>Trades</th><th>Verdict</th></tr></thead><tbody>${li(a)}</tbody></table></div></div>`;
    const c = sm.counts || {};
    return `<h2 class="rs-h">Top / Bottom (lockbox profit factor, 50+ trades)</h2>
      <p class="t-hint">PASS ${c.PASS || 0} &middot; FAIL ${c.FAIL || 0} &middot; INCONCLUSIVE ${c.INCONCLUSIVE || 0} &middot; NOT RUN/NOT TESTABLE ${(c["NOT RUN"] || 0) + (c["NOT TESTABLE"] || 0)}. PASS = candidate only: MAIN_WALLET still needs validation + forward test.</p>
      <div class="ds-grid">${tbl("Best 5", sm.top || [])}${tbl("Worst 5", sm.bottom || [])}</div>
      ${(sm.learned || []).length ? `<div class="card"><div class="card-h"><h3>Humne kya seekha</h3></div><div class="card-b">${sm.learned.map(x => `<p>${esc(x)}</p>`).join("")}</div></div>` : ""}`;
  }

  function detail(r) {
    const b = r.backtest;
    if (!b) return `<p class="t-2">Is strategy ka fresh-data backtest nahi hua. Status wallet gates se aata hai.</p>${(r.reasons || []).length ? `<p>${r.reasons.map(esc).join("<br>")}</p>` : ""}`;
    const lk = b.lockbox, d = b.design.metrics, bm = lk ? lk.benchmarks : null, rg = lk ? lk.regime : null;
    const rnd = bm && bm.random_entry_same_stop_target, rnd2 = bm && bm.random_entry_same_side_hold, btc = bm && bm.btc_buy_and_hold, ew = bm && bm.equal_weight_buy_and_hold;
    return `<dl class="kv" style="max-width:760px">
      <dt>Verdict</dt><dd><strong>${esc(b.verdict)}</strong> &mdash; ${esc(b.why || "")}</dd>
      <dt>Design (9 months)</dt><dd>${d.trades} trades, PF ${num(d.profit_factor)}, win ${num(d.win_pct, 1)} %, expectancy ${num(d.expectancy_r, 3)} R, max DD ${d.max_drawdown_r !== undefined ? num(d.max_drawdown_r, 1) + " R" : num(d.max_drawdown_pct, 1) + " %"}${d.trades === 0 ? " &mdash; no trades (regime filter closed all period)" : ""}</dd>
      ${lk ? `<dt>Lockbox ${esc(lk.period)}</dt><dd>${lk.metrics.trades} trades, PF ${num(lk.metrics.profit_factor)}, win ${num(lk.metrics.win_pct, 1)} %, expectancy ${num(lk.metrics.expectancy_r, 3)} R, avg RR ${num(lk.metrics.avg_rr_realised)}, max DD ${lk.metrics.max_drawdown_r !== undefined ? num(lk.metrics.max_drawdown_r, 1) + " R" : num(lk.metrics.max_drawdown_pct, 1) + " %"}, net ${lk.metrics.net_r !== undefined ? num(lk.metrics.net_r, 1) + " R" : num(lk.metrics.net_return_pct, 1) + " %"}</dd>
      <dt>Random entry</dt><dd>${rnd ? `same stop/target: mean ${num(rnd.mean_expectancy_r, 3)} R; this strategy beats ${num(rnd.strategy_percentile_expectancy_r, 1)} % of random runs` : rnd2 ? `same coin, side and holding time: random mean ${num(rnd2.mean_net_return_pct_per_trade_random, 3)} % per trade vs strategy ${num(rnd2.strategy_mean_net_return_pct_per_trade, 3)} %; beats ${num(rnd2.strategy_percentile, 1)} % of ${rnd2.runs} random runs` : "--"}</dd>
      <dt>BTC buy and hold</dt><dd>${btc ? num(btc.return_pct, 1) + " % (max DD " + num(btc.max_drawdown_pct, 1) + " %)" : "--"}</dd>
      <dt>Equal-weight buy and hold</dt><dd>${ew ? num(ew.mean_return_pct, 1) + " % mean of " + ew.coins + " coins" : "--"}</dd>
      <dt>Market in lockbox</dt><dd>${rg ? `BTC ${esc(rg.label)} (${num(rg.btc_return_pct, 1)} %), ${num(rg.days_above_sma200_pct, 0)} % of days above 200d average` : "--"}</dd>` : ""}
      ${b.by_btc_regime ? `<dt>Whole year by BTC vs 200d</dt><dd>above: ${b.by_btc_regime.above_sma200.trades} trades, PF ${num(b.by_btc_regime.above_sma200.profit_factor)} &middot; below: ${b.by_btc_regime.below_sma200.trades} trades, PF ${num(b.by_btc_regime.below_sma200.profit_factor)}</dd>` : ""}
      ${b.partial ? `<dt>Coverage</dt><dd>PARTIAL: ${b.coins_finished} coins finished (time cap)</dd>` : ""}
      <dt>Frozen config</dt><dd class="mono">${esc(b.config_hash)} &middot; frozen ${esc(b.frozen_at_utc || "")} UTC</dd>
      <dt>Why this status</dt><dd>${(r.reasons || []).map(esc).join("<br>") || "--"}</dd></dl>`;
  }

  async function render(el, o) {
    o.actions.innerHTML = `<button class="btn sm" id="rsRefresh" type="button">${icon("refresh-cw")}Refresh</button>`;
    const [d, ov] = await Promise.all([S2.api("/api/v4/results", { timeout: 30000 }), S2.api("/api/paper-trading/strategy-overview", { timeout: 30000 }).catch(() => ({ strategies: [] }))]);
    if (o.stale()) return;
    const live = {}; (ov.strategies || []).forEach(s => { live[s.strategy_id] = s; });
    const rows = d.strategies.map(r => Object.assign({}, r, { live: live[r.id] || null }));
    const cnt = rows.reduce((a, r) => { a[r.status] = (a[r.status] || 0) + 1; return a; }, {});
    el.innerHTML = `
      <div class="notice" style="margin-bottom:12px">${icon("info")}<div><strong>Paper trading only.</strong> Naam ST1, ST2, ... har strategy ka chhota naam hai (S1 = tiered scan, usse alag). Switch sirf rukne ya shadow mein jaane ke liye hai: koi FAILED strategy
        wallet mein nahi ja sakti, kyunki wallet ke saare gates har signal par chalte hain.${d.market_gate && d.market_gate.state ? ` Abhi wallet ki halat: <strong>${esc(d.market_gate.state)}</strong>.` : ""}</div></div>
      ${d.main_cash ? `<div class="card" style="margin-bottom:12px"><div class="card-h"><h3>MAIN cash mein kyun hai?</h3></div><div class="card-b">
        <p><strong>MAIN ke liye eligible strategies: ${d.main_cash.eligible_strategies}</strong> &middot; PASS ${(d.main_cash.verdicts || {}).PASS || 0} &middot; FAIL ${(d.main_cash.verdicts || {}).FAIL || 0} &middot; INCONCLUSIVE ${(d.main_cash.verdicts || {}).INCONCLUSIVE || 0}</p>
        ${(d.main_cash.why || []).map(x => `<p class="t-2">${esc(x)}</p>`).join("")}
        ${(d.not_testable || []).map(x => `<p class="t-hint">NOT TESTABLE: ${esc(x.coin)} &mdash; ${esc(x.reason)}</p>`).join("")}</div></div>` : ""}
      ${d.edge && Object.keys(d.edge).length ? `<div class="card" style="margin-bottom:12px"><div class="card-h"><h3>Edge research (purana data, regime ke hisaab se)</h3></div><div class="card-b">
        <p class="t-2">Ye kya hai? 3 pehle se likhe idea (E1 4h downtrend short, E2 dono taraf regime-switch, E3 daily trend long) ko 2023-11 se 2025-10 ke purane data par ek baar chalaya. PASS sirf <strong>candidate</strong> hai LAB wallet forward test ke liye; MAIN ke liye forward proof chahiye. Bull/bear/sideways BTC ke hisaab se.</p>
        <table class="tbl"><thead><tr><th>Idea</th><th>Verdict</th><th>Trades</th><th>PF</th><th>Exp R</th><th>Random se behtar</th><th>Bull</th><th>Bear</th><th>Sideways</th><th>Design saal PF</th></tr></thead><tbody>${Object.entries(d.edge).map(([k, e]) => {
          const rg = n => { const m = (e.by_regime || {})[n] || {}; return `${m.trades || 0} tr, PF ${m.pf === null || m.pf === undefined ? "--" : m.pf} <span class="t-hint">${esc((e.regime_verdict || {})[n] || "")}</span>`; };
          return `<tr><td><strong>${esc(k)}</strong></td><td><span class="badge ${e.verdict === "PASS" ? "chip-warn" : "chip-bad"}">${esc(e.verdict)}${e.verdict === "PASS" ? " (candidate)" : ""}</span></td><td>${e.overall.trades}</td><td>${num(e.overall.pf)}</td><td>${num(e.overall.exp_r, 3)}</td><td>${e.beats_random_pct} %</td><td>${rg("bull")}</td><td>${rg("bear")}</td><td>${rg("sideways")}</td><td>${num(e.design.pf)}</td></tr>`; }).join("")}</tbody></table>
        <p class="t-hint">Dhyan: purana data bull market tha (equal-weight buy-and-hold ${num((d.edge.E3 || d.edge.E1 || {}).buy_and_hold_pct, 0)} %); coin list aaj ke top-50 se bani hai (survivorship). Fees 0.04/0.075/0.10 % par result lagbhag same (neeche detail docs/EDGE_RESEARCH_REPORT.md).</p></div></div>` : ""}
      <div class="ds-grid">
        <div class="card span-3"><div class="stat"><span class="k">Active</span><span class="v">${cnt.active || 0}</span><span class="d">wallet-eligible</span></div></div>
        <div class="card span-3"><div class="stat"><span class="k">Shadow</span><span class="v">${cnt.shadow || 0}</span><span class="d">sirf journal</span></div></div>
        <div class="card span-3"><div class="stat"><span class="k">Inactive</span><span class="v">${cnt.inactive || 0}</span><span class="d">wajah neeche</span></div></div>
        <div class="card span-3"><div class="stat"><span class="k">Lockbox khule</span><span class="v">${(d.lockbox_register || []).length}</span><span class="d">har config ek baar</span></div></div>
      </div>
      ${summaryBlock(d.summary)}
      <h2 class="rs-h">Fresh-data backtest: lockbox bars</h2>
      <div class="ds-grid" id="rsBars">${bars(rows)}</div>
      <h2 class="rs-h">Saari strategies</h2>
      <div id="rsTable"></div>
      <h2 class="rs-h">Switch ka record</h2>
      <div class="card"><div class="card-b" id="rsLog"></div></div>`;
    document.getElementById("rsRefresh").addEventListener("click", () => S2.route());
    const cols = [
      { key: "short", label: "ST", render: v => `<strong>${esc(v)}</strong>`, get: r => Number(r.short.slice(2)) },
      { key: "name", label: "Strategy", cls: "wrap", render: (v, r) => `<span>${esc(String(v).slice(0, 56))}</span><div class="t-hint mono">${esc(r.id)}</div>` },
      { key: "status", label: "Status", render: (v, r) => `<span class="badge ${STATUS[v][0]}">${STATUS[v][1]}</span>${r.candidate ? ` <span class="badge live">candidate</span>` : ""}<div class="t-hint">${esc((r.reasons || []).slice(0, 2).join("; "))}</div>`, cls: "wrap" },
      { key: "vclass", label: "Backtest class", render: v => S2.badge(v) },
      { key: "entry_tf", label: "TF" },
      { key: "bt", label: "Lockbox", get: r => (r.backtest && r.backtest.lockbox ? r.backtest.lockbox.verdict : "--"), render: v => (v === "--" ? `<span class="t-3">--</span>` : S2.badge(VCLS[v] || "FRAGILE")) },
      { key: "bt_n", label: "LB trades", num: true, get: r => (r.backtest && r.backtest.lockbox ? r.backtest.lockbox.metrics.trades : null), fmt: v => (v === null ? "--" : f.num(v, 0)) },
      { key: "bt_pf", label: "LB PF", num: true, get: r => (r.backtest && r.backtest.lockbox ? r.backtest.lockbox.metrics.profit_factor : null), fmt: v => num(v) },
      { key: "live_n", label: "Live trades", num: true, get: r => (r.live ? r.live.closed_trades : null), fmt: v => (v === null ? "--" : f.num(v, 0)) },
      { key: "live_w", label: "Live win %", num: true, get: r => (r.live ? r.live.win_rate : null), fmt: v => (v === null ? "--" : f.pct(v, 1)) },
      { key: "sw", label: "Switch", render: (v, r) => `<button class="btn sm" type="button" data-sw="${esc(r.id)}" data-to="${r.status === "inactive" ? "on" : "off"}">${r.status === "inactive" ? "Switch on" : "Switch off"}</button>` },
    ];
    S2.table(document.getElementById("rsTable"), { columns: cols, rows, csv: "results", sortKey: "short", sortDir: "asc",
      filters: [{ key: "status", label: "Status" }, { key: "vclass", label: "Backtest class" }, { key: "entry_tf", label: "Timeframe" }, { key: "bt", label: "Lockbox verdict" }], searchPlaceholder: "ST naam, strategy ya id", emptyTitle: "Koi strategy nahi", expand: detail });
    document.getElementById("rsTable").addEventListener("click", async e => {
      const b = e.target.closest("[data-sw]"); if (!b) return;
      e.stopPropagation();
      const id = b.dataset.sw, to = b.dataset.to, r = rows.find(x => x.id === id);
      const msg = to === "off" ? `${r.short} (${r.name}) ko band karein? Wallet ise signal ke liye use nahi karega.`
        : r.wallet_eligible || r.reasons.length === 0 ? `${r.short} ko dobara on karein? Wallet ke saare gates phir bhi lagenge.`
        : `${r.short} on hoga lekin sirf SHADOW mein: ${r.reasons[0]}. Wallet mein nahi jayega.`;
      if (!(await S2.confirm("Switch " + to + "?", msg, "Haan, " + to, to === "off"))) return;
      try { await S2.api("/api/v4/results/switch/" + encodeURIComponent(id), { method: "POST", body: { state: to, confirm: true } }); S2.toast("Ho gaya. Record mein likh diya."); S2.route(); }
      catch (err) { S2.toast("Switch fail: " + err.message, "err"); }
    });
    const log = d.change_log || [];
    document.getElementById("rsLog").innerHTML = log.length ? `<table class="tbl"><thead><tr><th>Kab (UTC)</th><th>Kisne</th><th>Strategy</th><th>Pehle</th><th>Ab</th></tr></thead><tbody>${log.map(x =>
      `<tr><td class="mono">${esc(x.created_at)}</td><td>${esc(x.actor)}</td><td class="mono">${esc(String(x.setting_key).replace("strategy_switch:", ""))}</td><td>${esc(x.old_value)}</td><td>${esc(x.new_value)}</td></tr>`).join("")}</tbody></table>`
      : `<p class="t-hint">Abhi koi switch change nahi hua.</p>`;
  }

  S2.pages.results = { title: "Results", crumb: "Strategies, backtests, status", render };
})();
