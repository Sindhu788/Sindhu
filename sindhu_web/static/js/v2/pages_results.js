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

  function detail(r) {
    const b = r.backtest;
    if (!b) return `<p class="t-2">Is strategy ka fresh-data backtest nahi hua. Status wallet gates se aata hai.</p>${(r.reasons || []).length ? `<p>${r.reasons.map(esc).join("<br>")}</p>` : ""}`;
    const lk = b.lockbox, d = b.design.metrics, bm = lk ? lk.benchmarks : null, rg = lk ? lk.regime : null;
    const rnd = bm && bm.random_entry_same_stop_target, btc = bm && bm.btc_buy_and_hold, ew = bm && bm.equal_weight_buy_and_hold;
    return `<dl class="kv" style="max-width:760px">
      <dt>Verdict</dt><dd><strong>${esc(b.verdict)}</strong> &mdash; ${esc(b.why || "")}</dd>
      <dt>Design (9 months)</dt><dd>${d.trades} trades, PF ${num(d.profit_factor)}, win ${num(d.win_pct, 1)} %, expectancy ${num(d.expectancy_r, 3)} R, max DD ${num(d.max_drawdown_pct, 1)} %${d.trades === 0 ? " &mdash; no trades (regime filter closed all period)" : ""}</dd>
      ${lk ? `<dt>Lockbox ${esc(lk.period)}</dt><dd>${lk.metrics.trades} trades, PF ${num(lk.metrics.profit_factor)}, win ${num(lk.metrics.win_pct, 1)} %, expectancy ${num(lk.metrics.expectancy_r, 3)} R, avg RR ${num(lk.metrics.avg_rr_realised)}, max DD ${num(lk.metrics.max_drawdown_pct, 1)} %, net ${num(lk.metrics.net_return_pct, 1)} %</dd>
      <dt>Random entry (same stop/target)</dt><dd>${rnd ? `mean ${num(rnd.mean_expectancy_r, 3)} R; this strategy beats ${num(rnd.strategy_percentile_expectancy_r, 1)} % of random runs` : "--"}</dd>
      <dt>BTC buy and hold</dt><dd>${btc ? num(btc.return_pct, 1) + " % (max DD " + num(btc.max_drawdown_pct, 1) + " %)" : "--"}</dd>
      <dt>Equal-weight buy and hold</dt><dd>${ew ? num(ew.mean_return_pct, 1) + " % mean of " + ew.coins + " coins" : "--"}</dd>
      <dt>Market in lockbox</dt><dd>${rg ? `BTC ${esc(rg.label)} (${num(rg.btc_return_pct, 1)} %), ${num(rg.days_above_sma200_pct, 0)} % of days above 200d average` : "--"}</dd>` : ""}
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
      <div class="ds-grid">
        <div class="card span-3"><div class="stat"><span class="k">Active</span><span class="v">${cnt.active || 0}</span><span class="d">wallet-eligible</span></div></div>
        <div class="card span-3"><div class="stat"><span class="k">Shadow</span><span class="v">${cnt.shadow || 0}</span><span class="d">sirf journal</span></div></div>
        <div class="card span-3"><div class="stat"><span class="k">Inactive</span><span class="v">${cnt.inactive || 0}</span><span class="d">wajah neeche</span></div></div>
        <div class="card span-3"><div class="stat"><span class="k">Lockbox khule</span><span class="v">${(d.lockbox_register || []).length}</span><span class="d">har config ek baar</span></div></div>
      </div>
      <h2 class="rs-h">Nayi 4h strategies: fresh-data backtest</h2>
      <div class="ds-grid" id="rsBars">${bars(rows)}</div>
      <h2 class="rs-h">Saari strategies</h2>
      <div id="rsTable"></div>
      <h2 class="rs-h">Switch ka record</h2>
      <div class="card"><div class="card-b" id="rsLog"></div></div>`;
    document.getElementById("rsRefresh").addEventListener("click", () => S2.route());
    const cols = [
      { key: "short", label: "ST", render: v => `<strong>${esc(v)}</strong>`, get: r => Number(r.short.slice(2)) },
      { key: "name", label: "Strategy", cls: "wrap", render: (v, r) => `<span>${esc(String(v).slice(0, 56))}</span><div class="t-hint mono">${esc(r.id)}</div>` },
      { key: "status", label: "Status", render: (v, r) => `<span class="badge ${STATUS[v][0]}">${STATUS[v][1]}</span><div class="t-hint">${esc((r.reasons || []).slice(0, 2).join("; "))}</div>`, cls: "wrap" },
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
      filters: [{ key: "status", label: "Status" }, { key: "vclass", label: "Backtest class" }], searchPlaceholder: "ST naam, strategy ya id", emptyTitle: "Koi strategy nahi", expand: detail });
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
