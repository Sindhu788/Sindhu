/* What-If (Grand Phase 2): owner-only research page. Pick exit rules, a scope (strategy / coins / period), run, compare before and after.
   Replays recorded trades only: it never touches a wallet, a position or a setting. Paper trading only. Old UI style. */
(function () {
  "use strict";
  const S2 = window.S2, esc = S2.esc, icon = S2.icon;
  const num = (v, d) => (v === null || v === undefined ? "--" : Number(v).toFixed(d === undefined ? 2 : d));
  let OPT = null;

  const tip = key => (OPT && OPT.explain[key] ? ` <span class="tip" tabindex="0" data-tip="${esc(OPT.explain[key])}">?</span>` : "");

  function formHtml() {
    const rd = k => OPT.rules.find(r => r.key === k);
    const row = (key, inner) => `<label class="wi-rule"><input type="checkbox" data-rule="${key}"> <span class="wi-name">${esc(rd(key).label)}</span>${inner || ""}<span class="t-hint">${esc(rd(key).help)}</span></label>`;
    const n = (id, v, mn, mx, st) => `<input class="inp wi-n" type="number" data-f="${id}" value="${v}" min="${mn}" max="${mx}" step="${st}">`;
    return `<div class="card"><div class="card-h"><h3>1. Exit rules chuno</h3></div><div class="card-b wi-rules">
      ${row("min_rr", " min RR " + n("min_rr", 2.0, 1, 5, 0.1))}
      ${row("min_target")}
      ${row("partial_tp", " at R " + n("p_at", 1.0, 0.5, 3, 0.1) + " fraction " + n("p_fr", 0.5, 0.1, 0.9, 0.1))}
      ${row("breakeven", " at R " + n("be_at", 1.0, 0.5, 3, 0.1))}
      ${row("trail_atr", " after R " + n("t_after", 1.0, 0.5, 3, 0.1) + " x ATR " + n("t_mult", 2.0, 0.5, 5, 0.1))}
      ${row("time_stop", " bars " + n("ts_bars", 6, 1, 29, 1) + " min R " + n("ts_min", 0.5, 0, 3, 0.1))}
      ${row("cooldown", " bars " + n("cd_bars", 6, 1, 30, 1))}
      ${row("strict_ordering")}
    </div></div>
    <div class="card"><div class="card-h"><h3>2. Scope</h3></div><div class="card-b wi-scope">
      <label>Strategy <select class="inp" id="wiStrat">${OPT.strategies.map(s => `<option value="${esc(s)}">${esc(({ "ST-PB4H": "ST1 · ST-PB4H", "ST-BR4H": "ST2 · ST-BR4H" })[s] || s)}</option>`).join("")}</select></label>
      <label>Period <select class="inp" id="wiPeriod"><option value="design">design (2025-11 .. 2026-07)</option><option value="lockbox">lockbox (2026-08 .. 2026-11), sirf dekhne ke liye</option><option value="all">all</option></select></label>
      <label>Coins (khali = sab) <select class="inp" id="wiCoins" multiple size="5">${OPT.coins.map(c => `<option>${esc(c)}</option>`).join("")}</select></label>
      <label>Naam <input class="inp" id="wiName" maxlength="60" placeholder="what-if"></label>
      <p class="t-hint" id="wiWarn">Design = 9 mahine, ${OPT.trades.design} trades. Lockbox ${OPT.trades.lockbox} trades: yahan dekhna exploratory hai, koi verdict nahi badalta.</p>
      <button class="btn pri" id="wiRun" type="button">${icon("play")}Run what-if</button>
    </div></div>`;
  }

  function collect() {
    const on = k => document.querySelector(`[data-rule="${k}"]`).checked;
    const f = id => Number(document.querySelector(`[data-f="${id}"]`).value);
    const rules = {};
    if (on("min_rr")) rules.min_rr = f("min_rr");
    if (on("min_target")) rules.min_target = true;
    if (on("partial_tp")) rules.partial_tp = { at_r: f("p_at"), fraction: f("p_fr") };
    if (on("breakeven")) rules.breakeven = { at_r: f("be_at") };
    if (on("trail_atr")) rules.trail_atr = { after_r: f("t_after"), mult: f("t_mult") };
    if (on("time_stop")) rules.time_stop = { bars: f("ts_bars"), min_progress_r: f("ts_min") };
    if (on("cooldown")) rules.cooldown = { bars: f("cd_bars") };
    if (on("strict_ordering")) rules.strict_ordering = true;
    const coins = Array.from(document.getElementById("wiCoins").selectedOptions).map(o => o.value);
    return { rules, scope: { strategy: document.getElementById("wiStrat").value, period: document.getElementById("wiPeriod").value, coins }, name: document.getElementById("wiName").value };
  }

  function chart(before, after) {
    const W = 640, H = 220, P = 30;
    const all = before.concat(after);
    if (!all.length) return `<p class="t-hint">Chart ke liye trades nahi.</p>`;
    const xs = all.map(p => p[0]), ys = all.map(p => p[1]);
    const x0 = Math.min.apply(null, xs), x1 = Math.max.apply(null, xs) || x0 + 1, y0 = Math.min(0, Math.min.apply(null, ys)), y1 = Math.max(0, Math.max.apply(null, ys)) || 1;
    const X = v => P + (W - 2 * P) * (v - x0) / ((x1 - x0) || 1), Y = v => H - P - (H - 2 * P) * (v - y0) / ((y1 - y0) || 1);
    const path = a => a.map((p, i) => (i ? "L" : "M") + X(p[0]).toFixed(1) + " " + Y(p[1]).toFixed(1)).join(" ");
    return `<svg viewBox="0 0 ${W} ${H}" class="wi-chart" role="img" aria-label="Equity comparison in R">
      <line x1="${P}" x2="${W - P}" y1="${Y(0)}" y2="${Y(0)}" class="zero"/>
      <path d="${path(before)}" class="before"/><path d="${path(after)}" class="after"/>
      <text x="${P}" y="14" class="lbl">R (kul)</text><text x="${W - P}" y="${H - 6}" text-anchor="end" class="lbl">${new Date(x0).toISOString().slice(0, 10)} .. ${new Date(x1).toISOString().slice(0, 10)}</text>
      <text x="${W - P}" y="${Y(y1)}" text-anchor="end" class="lbl">${num(y1, 1)}</text><text x="${W - P}" y="${Y(y0) - 3}" text-anchor="end" class="lbl">${num(y0, 1)}</text></svg>
      <p class="t-hint"><span class="wi-key before"></span>Pehle (original exits) <span class="wi-key after"></span>Baad (aapke rules)</p>`;
  }

  function resultHtml(r) {
    const b = r.compare.before, a = r.compare.after;
    const keys = [["trades", "Trades", 0], ["win_pct", "Win %", 1], ["profit_factor", "Profit factor", 3], ["expectancy_r", "Expectancy (R)", 3], ["max_drawdown_r", "Max drawdown (R)", 1],
                  ["avg_win_r", "Avg win (R)", 2], ["avg_loss_r", "Avg loss (R)", 2], ["stopped", "Stop-loss trades", 0], ["net_r", "Net (R)", 1]];
    const better = (k, x, y) => (x === null || y === null || x === undefined ? "" : (k === "max_drawdown_r" || k === "stopped" ? (y < x ? "good" : y > x ? "bad" : "") : (y > x ? "good" : y < x ? "bad" : "")));
    const rows = keys.map(([k, l, d]) => `<tr><td>${l}${tip(k)}</td><td class="mono">${num(b[k], d)}</td><td class="mono ${better(k, b[k], a[k])}">${num(a[k], d)}</td></tr>`).join("");
    return `<div class="card"><div class="card-h"><h3>Nateeja: ${esc(r.name)}</h3>${r.exploratory ? `<span class="chip chip-warn">exploratory</span>` : ""}</div><div class="card-b">
      <table class="tbl"><thead><tr><th>Number</th><th>Pehle</th><th>Baad</th></tr></thead><tbody>${rows}</tbody></table>
      <p>Bache (stop se behtar): <strong>${r.compare.stopped_trades_saved}</strong> / ${r.compare.original_stopped}${tip("saved")} &middot; Kate (jeet ya time-exit kharab): <strong>${r.compare.winners_or_timeouts_cut}</strong>${tip("cut")} &middot; Filter se hate: <strong>${r.compare.dropped_by_filters}</strong>${tip("dropped")}</p>
      ${chart(r.equity_before, r.equity_after)}<p class="t-hint">${esc(r.note)} ${r.scope_trades} trades scope mein. Sab numbers fees + slippage ke baad.</p></div></div>`;
  }

  async function render(el, o) {
    o.actions.innerHTML = "";
    OPT = await S2.api("/api/v5/whatif/options", { timeout: 30000 });
    if (o.stale()) return;
    el.innerHTML = `<div class="notice" style="margin-bottom:12px">${icon("info")}<div><strong>Research only, paisa safe.</strong> Yahan purane trades par alag exit rules lagakar dekhte hain ki nateeja kya hota. Koi wallet, position ya setting nahi badalti. MAIN_WALLET ke exits wahi rehte hain jo hain.</div></div>
      <div class="ds-grid"><div class="span-6">${formHtml()}</div><div class="span-6" id="wiOut"><p class="t-hint">Rules chun kar Run dabayein.</p></div></div>
      <h2 class="rs-h">Saved runs</h2><div class="card"><div class="card-b" id="wiRuns"></div></div>`;
    const loadRuns = async () => {
      const d = await S2.api("/api/v5/whatif/runs", { timeout: 20000 }).catch(() => ({ runs: [] }));
      document.getElementById("wiRuns").innerHTML = d.runs.length ? `<table class="tbl"><thead><tr><th>Kab (UTC)</th><th>Naam</th><th>Scope</th><th>PF pehle</th><th>PF baad</th><th>E(R) baad</th><th></th></tr></thead><tbody>${d.runs.map(x =>
        `<tr><td class="mono">${esc(x.created_at)}</td><td>${esc(x.name)}</td><td>${esc(({ "ST-PB4H": "ST1", "ST-BR4H": "ST2" })[x.scope.strategy] || x.scope.strategy)} / ${esc(x.scope.period)}</td><td class="mono">${num(x.before.profit_factor, 3)}</td><td class="mono">${num(x.after.profit_factor, 3)}</td><td class="mono">${num(x.after.expectancy_r, 3)}</td><td><button class="btn sm" data-open="${esc(x.id)}" type="button">Kholein</button></td></tr>`).join("")}</tbody></table>`
        : `<p class="t-hint">Abhi koi saved run nahi.</p>`;
    };
    await loadRuns();
    document.getElementById("wiRuns").addEventListener("click", async e => {
      const b = e.target.closest("[data-open]"); if (!b) return;
      try { document.getElementById("wiOut").innerHTML = resultHtml(await S2.api("/api/v5/whatif/runs/" + encodeURIComponent(b.dataset.open), { timeout: 20000 })); } catch (err) { S2.toast("Run nahi khula: " + err.message, "err"); }
    });
    document.getElementById("wiRun").addEventListener("click", async () => {
      const btn = document.getElementById("wiRun"); btn.disabled = true;
      try {
        const r = await S2.api("/api/v5/whatif/run", { method: "POST", body: collect(), timeout: 60000 });
        document.getElementById("wiOut").innerHTML = resultHtml(r);
        S2.toast("Run ho gaya aur save ho gaya."); loadRuns();
      } catch (err) { S2.toast("Run fail: " + err.message, "err"); }
      btn.disabled = false;
    });
  }

  S2.pages.whatif = { title: "What-If", crumb: "Exit rules: pehle vs baad", render };
})();
