/* Edge (master plan V3 UI1): the honest edge report (/api/edge-report), backtest-vs-live drift (/api/drift-report) and the
   champion/challenger comparison (/api/champion). Read-only. Anything not measured says NOT VERIFIED; nothing is rounded up. */
(function () {
  "use strict";
  const S2 = window.S2, esc = S2.esc, icon = S2.icon, f = S2.fmt;
  const NV = "NOT VERIFIED";
  const STATUS = { "TOO EARLY": "edge-early", "NO EDGE DEMONSTRATED": "edge-none", "PROMISING BUT FRAGILE": "edge-maybe" };
  const STATUS_HELP = { "TOO EARLY": "Fewer than 30 closed trades. Too few to say anything.",
    "NO EDGE DEMONSTRATED": "Enough trades, but the profit factor range still reaches 1 or below.",
    "PROMISING BUT FRAGILE": "Profit factor looks above 1, but the forward test is not met, so it is not proven." };

  const isNum = v => typeof v === "number" && isFinite(v);
  const nvBadge = () => `<span class="badge nv" title="Not measured yet">${NV}</span>`;
  const num = (v, dp) => (isNum(v) ? v.toFixed(dp === undefined ? 2 : dp) : nvBadge());
  const pct = (v, dp) => (isNum(v) ? (v * 100).toFixed(dp === undefined ? 1 : dp) + "%" : nvBadge());
  const range = (a, fm) => (Array.isArray(a) && a.length === 2 && isNum(a[0]) && isNum(a[1]) ? `${fm(a[0])} to ${fm(a[1])}` : "");
  // an extra measurement: a number, a short string, or NOT VERIFIED
  const extra = v => (v === undefined || v === null || v === NV ? nvBadge() : isNum(v) ? esc(String(Math.round(v * 1000) / 1000))
    : typeof v === "object" ? esc(JSON.stringify(v).slice(0, 120)) : esc(String(v).slice(0, 120)));
  const statusBadge = s => `<span class="badge ${STATUS[s] || "edge-early"}" title="${esc(STATUS_HELP[s] || "")}">${esc(s || NV)}</span>`;
  const label = id => (id === "__SYSTEM__" ? "All strategies together" : String(id));

  function edgeCard(id, e) {
    const wr = range(e.win_rate_ci, v => (v * 100).toFixed(0) + "%");
    const pf = range(e.profit_factor_ci, v => v.toFixed(2));
    const small = e.status === "TOO EARLY";
    return `<div class="card span-6"><div class="card-b edge-row">
      <div class="edge-head"><h4 class="${id === "__SYSTEM__" ? "" : "mono"}">${esc(label(id))}</h4>${statusBadge(e.status)}</div>
      <p class="t-hint">${esc(STATUS_HELP[e.status] || "")}</p>
      <dl class="kv edge-kv">
        <dt>Closed trades</dt><dd>${esc(e.n ?? 0)}${small ? ` <span class="t-3">of 30 needed</span>` : ""}</dd>
        <dt>Win rate</dt><dd>${pct(e.win_rate)}${wr ? ` <span class="t-3">(95%: ${esc(wr)})</span>` : ""}</dd>
        <dt>Profit factor</dt><dd>${num(e.profit_factor)}${pf ? ` <span class="t-3">(95%: ${esc(pf)})</span>` : ""}</dd>
        <dt>Worst drawdown</dt><dd>${isNum(e.max_drawdown_pct) ? e.max_drawdown_pct.toFixed(2) + "%" : nvBadge()}</dd>
        <dt>Worst single loss</dt><dd>${isNum(e.worst_loss) ? f.signedMoney(e.worst_loss) : nvBadge()}</dd>
        <dt>Validator class</dt><dd>${e.validation_class && e.validation_class !== NV ? S2.badge(e.validation_class) : nvBadge()}</dd>
        <dt>Walk-forward</dt><dd>${extra(e.walk_forward)}</dd>
        <dt>Untouched lockbox</dt><dd>${extra(e.lockbox)}</dd>
        <dt>Versus buy and hold</dt><dd>${extra(e.buy_hold)}</dd>
        <dt>Cost sensitivity</dt><dd>${extra(e.cost_sensitivity)}</dd>
        <dt>Capacity</dt><dd>${extra(e.capacity)}</dd>
        <dt>Number of tests tried</dt><dd>${extra(e.n_tests_register)}</dd>
        <dt>Rank among random runs</dt><dd>${extra(e.v1_percentile)}</dd>
      </dl></div></div>`;
  }

  function edgeSection(r) {
    if (!r || r.ok === false) return `<div class="notice warn">${icon("triangle-alert")}<div>The edge report could not be built right now${r && r.error ? ` (${esc(r.error)})` : ""}.
      Nothing is shown rather than a guess.</div></div>`;
    const all = r.strategies || {};
    const ids = Object.keys(all).filter(k => k !== "__SYSTEM__").sort((a, b) => (all[b].n || 0) - (all[a].n || 0));
    if (!all.__SYSTEM__ && !ids.length) return S2.empty("No closed paper trades yet", "The report appears once strategies have closed trades. Until then there is nothing to measure.", "file-text");
    const order = (all.__SYSTEM__ ? ["__SYSTEM__"] : []).concat(ids);
    return `<div class="ds-grid">${order.map(id => edgeCard(id, all[id])).join("")}</div>`;
  }

  function driftSection(r) {
    if (!r || r.ok === false) return `<p class="t-hint">The drift report could not be built right now${r && r.error ? ` (${esc(r.error)})` : ""}.</p>`;
    const ids = Object.keys(r.strategies || {});
    if (!ids.length) return S2.empty("Nothing to compare yet", "Drift needs a strategy that has both a backtest result and closed paper trades. " + (r.summary || ""), "activity");
    const rows = ids.map(id => {
      const d = r.strategies[id], flags = d.flags || [];
      return `<li style="padding:10px 0;border-top:1px solid var(--line-soft)"><div class="edge-head"><span class="mono">${esc(id)}</span>
        ${!d.enough_data ? `<span class="badge edge-early">TOO EARLY</span>` : flags.length ? `<span class="badge chip chip-warn">${icon("triangle-alert")}Drifting</span>` : `<span class="badge chip chip-ok">${icon("circle-check")}Within range</span>`}</div>
        <div class="t-hint">${esc((d.live || {}).n ?? 0)} live trades${d.enough_data ? "" : " (fewer than 30, flags are not reliable)"}</div>
        ${flags.map(x => `<div class="t-2" style="font-size:13px">${esc(x)}</div>`).join("")}
        ${(d.causes || []).map(x => `<div class="t-3" style="font-size:12px">${esc(x)}</div>`).join("")}</li>`;
    }).join("");
    return `<p class="t-2" style="margin-bottom:6px">${esc(r.summary || "")} <span class="t-3">Last ${esc(r.period_days)} days.</span></p><ul style="list-style:none;margin:0;padding:0">${rows}</ul>`;
  }

  const VERDICT = { INSUFFICIENT_DATA: "Not enough trades yet", NO_CLEAR_DIFFERENCE: "No clear difference", CHAMPION_AHEAD: "Champion is ahead",
    CHALLENGER_AHEAD_AWAITING_OWNER: "Challenger ahead, waiting for the owner" };

  function championSection(r) {
    if (!r || r.ok === false) return `<p class="t-hint">The champion check could not be read right now.</p>`;
    const pairs = r.pairs || [];
    const note = `<p class="t-hint" style="margin-top:10px">${esc(r.note || "Nothing is promoted automatically; only the owner can approve a change.")}</p>`;
    if (!pairs.length) return S2.empty("No champion and challenger set up", r.message || "No champion/challenger pair is set up yet.", "layers") + note;
    return pairs.map(p => {
      const c = p.result, pr = p.pair || {};
      const ci = c && range(c.diff_ci95, v => v.toFixed(3));
      return `<div style="padding:10px 0;border-top:1px solid var(--line-soft)"><div class="edge-head"><span class="mono">${esc(String(pr.champion_id || "?").slice(0, 12))} vs ${esc(String(pr.challenger_id || "?").slice(0, 12))}</span>
        <span class="badge ${c && c.verdict === "CHALLENGER_AHEAD_AWAITING_OWNER" ? "edge-maybe" : "edge-early"}">${esc(c ? (VERDICT[c.verdict] || c.verdict || NV) : NV)}</span></div>
        ${pr.change ? `<div class="t-2" style="font-size:13px">Change under test: ${esc(pr.change)}</div>` : ""}
        ${c ? `<dl class="kv edge-kv" style="margin-top:8px"><dt>Closed trades</dt><dd>champion ${esc(c.n_champion)}, challenger ${esc(c.n_challenger)} (${esc(c.min_trades)} each needed)</dd>
          <dt>Mean return per trade</dt><dd>${num(c.mean_champion, 3)} vs ${num(c.mean_challenger, 3)}</dd>
          <dt>Difference, 95% range</dt><dd>${isNum(c.diff) ? c.diff.toFixed(3) : nvBadge()}${ci ? ` <span class="t-3">(${esc(ci)})</span>` : ""}</dd></dl>
          ${(c.notes || []).map(n => `<div class="t-3" style="font-size:12px">${esc(n)}</div>`).join("")}` : `<div class="t-hint">${esc(p.error || "Could not be compared.")}</div>`}</div>`;
    }).join("") + note;
  }

  async function render(el, o) {
    o.actions.innerHTML = `<button class="btn sm" id="edRefresh" type="button">${icon("refresh-cw")}Refresh</button>`;
    el.innerHTML = `
      <div class="notice" id="edDisc">${icon("info")}<div><strong>Paper trading and backtests only.</strong> <span id="edDiscText">These numbers are from paper trading and backtests. They do not predict future results.</span>
        Each strategy is labelled TOO EARLY, NO EDGE DEMONSTRATED or PROMISING BUT FRAGILE. Nothing here is proof of an edge. Anything not measured says ${NV}.</div></div>
      <p class="t-hint" style="margin-top:8px">Loaded ${esc(f.time(new Date()))}.</p>
      <h3 style="margin:20px 0 10px">Edge report</h3><div id="edBody">${S2.skeleton(4)}</div>
      <div class="ds-grid" style="margin-top:20px">
        <div class="card span-6"><div class="card-h"><h3>Backtest vs live</h3><span class="t-hint">drift, 30 days</span></div><div class="card-b" id="edDrift">${S2.skeleton(3)}</div></div>
        <div class="card span-6"><div class="card-h"><h3>Champion and challenger</h3><span class="t-hint">research books</span></div><div class="card-b" id="edChamp">${S2.skeleton(3)}</div></div>
      </div>`;
    document.getElementById("edRefresh").onclick = () => S2.route();
    const put = (id, html) => { const n = document.getElementById(id); if (n && !o.stale()) n.innerHTML = html; };
    // V4 V3-UI (found with real data: 600 closed trades): the edge report alone takes ~17 s and the drift report also reads every closed
    // trade, so both at once ran past the old 30 s limit and showed "server slow". They now run one after the other with 90 s each,
    // a "taking time" note, and a retry button.
    put("edBody", `<p class="t-hint">Edge report ban raha hai: har band trade padha jaata hai, 15-60 sec lag sakte hain.</p>${S2.skeleton(4)}`);
    const fail = (id, e, again) => { put(id, S2.errorBlock(e, id + "Retry")); const b = document.getElementById(id + "Retry"); if (b) b.onclick = again; };
    const edge = () => S2.api("/api/edge-report", { timeout: 90000 }).then(r => {
      if (r && r.disclaimer) { const d = document.getElementById("edDiscText"); if (d) d.textContent = r.disclaimer; }
      put("edBody", edgeSection(r));
    }).catch(e => fail("edBody", e, edge));
    const drift = () => S2.api("/api/drift-report", { timeout: 90000 }).then(r => put("edDrift", driftSection(r))).catch(e => fail("edDrift", e, drift));
    S2.api("/api/champion", { timeout: 30000 }).then(r => put("edChamp", championSection(r))).catch(e => put("edChamp", S2.errorBlock(e)));
    edge().then(() => { if (!o.stale()) drift(); });
  }

  S2.pages.edge = { title: "Edge", crumb: "Honest numbers, paper trading only", render };
})();
