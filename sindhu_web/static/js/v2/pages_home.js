/* Home = "Aaj ka haal" (master plan V4 U1): one simple Hinglish screen from /api/v4/aaj (engine, today's scans/signals/trades, paper P&L,
   mission bar, red line only when the owner must act). The old detailed home (MAIN_WALLET, equity, events; V2 PG2) is now the Advanced
   page "wallet". Data there: cached /api/summary (30 s) + /api/wallet/equity; charts lazy-load. */
(function () {
  "use strict";
  const S2 = window.S2, esc = S2.esc, icon = S2.icon, f = S2.fmt;

  const EVENT_TEXT = { opened: "Opened", closed: "Closed", rejected: "Skipped", paused: "Paused", unpause: "Un-paused", daily_limit: "Daily limit",
    entry: "Opened", exit: "Closed", reject: "Skipped", pause: "Paused" };

  function eventRow(e) {
    const ev = String(e.event || "");
    const what = EVENT_TEXT[ev] || ev;
    const pnlMatch = ev === "closed" && e.notional !== null ? "" : "";
    const sym = e.symbol ? `<span class="mono">${esc(e.symbol)}</span> ` : "";
    const strat = e.strategy_name ? `<span class="t-3"> &middot; ${esc(String(e.strategy_name).slice(0, 48))}</span>` : "";
    const val = e.notional ? `<span class="mono t-2">${f.money(e.notional)}</span>` : "";
    return `<li><time datetime="${esc(e.created_at)}" title="${esc(f.utc(e.created_at))}">${esc(f.time(e.created_at))}</time>
      <div><strong>${esc(what)}</strong> ${sym}${strat}${e.reason && ev !== "opened" ? `<div class="t-3" style="font-size:12px">${esc(String(e.reason).slice(0, 140))}</div>` : ""}${pnlMatch}</div>${val}</li>`;
  }

  function healthText(sys, ks) {
    if (ks && ks.active) return { v: "Stopped", cls: "down", d: "Kill switch is on" };
    if (!sys) return { v: "Unknown", cls: "warnc", d: "Health not reachable" };
    if (sys.trading === "disabled_config_error") return { v: "Blocked", cls: "down", d: "Config error: see System" };
    if (sys.db_breaker && sys.db_breaker.open) return { v: "Degraded", cls: "warnc", d: "Database breaker open" };
    if (sys.self_check_ok === false) return { v: "Check", cls: "warnc", d: "Self-check found a problem" };
    return { v: "OK", cls: "up", d: "Trading enabled, self-check ok" };
  }

  async function render(el, o) {
    o.actions.innerHTML = `<button class="btn sm" id="homeRefresh" type="button">${icon("refresh-cw")}Refresh</button>`;
    el.innerHTML = `
      <div class="ds-grid" id="homeStats">${[1, 2, 3, 4].map(() => `<div class="card span-3"><div class="stat"><span class="sk w-40"></span><span class="sk h-32"></span><span class="sk w-60"></span></div></div>`).join("")}</div>
      <div id="homeWallets"></div>
      <div class="ds-grid" style="margin-top:16px">
        <div class="card span-8"><div class="card-h"><h3>Equity</h3><span class="t-hint" id="eqHint">MAIN_WALLET, $ after fees</span></div>
          <div class="card-b"><div class="chart" id="eqChart"></div></div>
          <div class="card-h" style="border-top:1px solid var(--line-soft)"><h3>Drawdown</h3><span class="t-hint">% below the highest equity so far</span></div>
          <div class="card-b"><div class="chart" id="ddChart" style="min-height:140px"></div></div></div>
        <div class="card span-4"><div class="card-h"><h3>Last 10 wallet events</h3><a class="t-hint" href="#/trades?tab=journal">Journal</a></div>
          <div class="card-b flush" id="homeEvents">${S2.skeleton(6)}</div></div>
      </div>
      <div class="ds-grid" style="margin-top:16px">
        <div class="card span-6"><div class="card-h"><h3>Scanner</h3><span class="t-hint" id="scanHint"></span></div><div class="card-b" id="homeScan">${S2.skeleton(3)}</div></div>
        <div class="card span-6"><div class="card-h"><h3>Data freshness</h3><a class="t-hint" href="#/system">System</a></div><div class="card-b" id="homeFresh">${S2.skeleton(3)}</div></div>
      </div>`;

    S2.api("/api/v5/wallets", { timeout: 20000 }).then(w => {           // Grand Phase 3: one summary card per wallet (owner only; a failure just hides the row)
      const host = document.getElementById("homeWallets");
      if (!host || o.stale() || !w || !w.count) return;
      const c = x => `<a class="card span-3" href="#/wallets" style="text-decoration:none;color:inherit"><div class="stat"><span class="k">${esc(x.name)} <span class="badge ${x.type === "LAB" ? "chip-warn" : "live"}">${esc(x.type)}</span></span>
        <span class="v">$${Number(x.equity).toFixed(2)}</span><span class="d">${esc(x.open_positions)} khule &middot; ${esc(x.closed_trades)} band &middot; <span class="${x.pnl >= 0 ? "good" : "bad"}">${x.pnl >= 0 ? "+" : ""}${Number(x.pnl).toFixed(2)}</span>${x.type === "LAB" ? " &middot; experiment, not trusted" : ""}</span></div></a>`;
      host.innerHTML = `<div class="ds-grid" style="margin-top:16px">${(w.main || []).concat(w.lab || []).map(c).join("")}</div>`;
    }).catch(() => {});

    async function load(force) {
      let s;
      try { s = await S2.api("/api/summary" + (force ? "?refresh=true" : ""), { timeout: 25000 }); }
      catch (e) { if (!o.stale()) { document.getElementById("homeStats").innerHTML = `<div class="card span-12">${S2.errorBlock(e, "homeRetry")}</div>`; const b = document.getElementById("homeRetry"); if (b) b.onclick = () => load(true); } return; }
      if (o.stale()) return;
      const w = s.wallet || {};
      const hl = healthText(s.system, s.kill_switch);
      const dayPct = w.day_start_equity ? (w.day_pnl / w.day_start_equity) * 100 : null;
      const totPct = w.start_balance ? ((w.equity - w.start_balance) / w.start_balance) * 100 : null;
      const maxOpen = (w.rules || {}).max_open_positions;
      document.getElementById("homeStats").innerHTML = `
        <div class="card span-3"><div class="stat"><span class="k">${icon("wallet")}Wallet equity</span><span class="v big">${f.money(w.equity)}</span>
          <span class="d"><span class="${S2.cls(totPct)}">${f.signedPct(totPct)}</span> since start (${f.money(w.start_balance)}) &middot; cash ${f.money(w.cash)}</span>
          <span class="d" title="${esc((w.idle || {}).reason || "")}">${w.wallet_paused ? '<span class="down">PAUSED: owner must acknowledge</span>' : (w.idle && w.idle.idle ? `<span class="warnc">Idle: ${esc(w.idle.state)}</span>` : (w.idle && w.idle.state === "ACTIVE" ? '<span class="up">Ready: waiting for a safe signal</span>' : ""))} &middot; epoch ${esc(w.epoch ?? "--")}</span></div></div>
        <div class="card span-3"><div class="stat"><span class="k">${icon("clock")}Today (UTC day)</span><span class="v ${S2.cls(w.day_pnl)}">${f.signedMoney(w.day_pnl)}</span>
          <span class="d">${f.signedPct(dayPct)} &middot; ${w.entries_blocked_today ? '<span class="down">daily limit hit: no new entries</span>' : `limit -${esc((w.rules || {}).daily_loss_limit_pct)}%`}</span></div></div>
        <div class="card span-3"><div class="stat"><span class="k">${icon("arrow-left-right")}Open positions</span><span class="v">${esc(w.open_positions ?? "--")}<span class="t-3" style="font-size:16px"> / ${esc(maxOpen ?? "--")}</span></span>
          <span class="d">${esc(w.closed_trades ?? 0)} closed &middot; realized <span class="${S2.cls(w.realized_pnl)}">${f.signedMoney(w.realized_pnl)}</span></span></div></div>
        <div class="card span-3"><div class="stat"><span class="k">${icon("activity")}System</span><span class="v ${hl.cls}">${esc(hl.v)}</span><span class="d">${esc(hl.d)}</span><span class="d" id="homeSafe"></span></div></div>`;
      S2.api("/api/safety-status").then(r => {            // UI1: one chip for the worst of the safety checks
        const n = document.getElementById("homeSafe"), lv = S2.worstLevel(r.tiles);
        if (n && !o.stale() && lv) n.innerHTML = `<a href="#/system" style="text-decoration:none">${S2.chip(lv, "Safety checks, worst of all. Open System for details.")}</a>`;
      }).catch(() => {});
      const ev = (w.last_events || []).slice(0, 10);
      const evAll = await S2.api("/api/wallet?journal_limit=10").then(x => x.journal || ev).catch(() => ev);
      if (o.stale()) return;
      document.getElementById("homeEvents").innerHTML = evAll.length ? `<ul class="events">${evAll.slice(0, 10).map(eventRow).join("")}</ul>`
        : S2.empty("Abhi koi wallet event nahi", "Jab koi strategy signal deti hai aur saare gates pass hote hain, wallet trade kholta hai. Har faisla yahan dikhega.", "wallet");
      const eg = s.engine || {};
      const nextAt = eg.next_tick_at ? Date.parse(eg.next_tick_at) : null;
      const progress = eg.scan_in_progress ? `Scanning coin ${esc(eg.scan_index ?? "?")} of ${esc(eg.scan_total ?? "?")}` : "Idle between scans";
      document.getElementById("homeScan").innerHTML = `<dl class="kv">
        <dt>Status</dt><dd>${eg.running ? esc(progress) : '<span class="warnc">engine not running</span>'}</dd>
        <dt>Last scan</dt><dd>${eg.last_tick_at ? esc(f.agoAt(eg.last_tick_at)) : "--"}</dd>
        <dt>Last scan took</dt><dd>${f.dur(eg.last_tick_seconds)}</dd>
        <dt>Next scan in</dt><dd id="nextScan">--</dd></dl>`;
      const tick = () => {
        const n = document.getElementById("nextScan"); if (!n) return false;
        if (eg.scan_in_progress) n.textContent = "running now"; else if (!nextAt) n.textContent = "--";
        else { const left = Math.round((nextAt - Date.now()) / 1000); n.textContent = left > 0 ? f.dur(left) : "any moment"; }
        return true;
      };
      tick();
      const iv = setInterval(() => { if (!tick()) clearInterval(iv); }, 1000);
      S2._cleanup = () => clearInterval(iv);
      const c = (s.system || {}).candles;
      document.getElementById("homeFresh").innerHTML = c && c.series ? `<dl class="kv">
        <dt>Series in memory</dt><dd>${f.num(c.series, 0)}</dd><dt>Fresh</dt><dd class="up">${f.num(c.fresh, 0)}</dd>
        <dt>Data purana (stale)</dt><dd class="${c.stale ? "warnc" : ""}">${f.num(c.stale, 0)}</dd>
        <dt>Oldest</dt><dd>${f.dur(c.oldest_age_s)}</dd></dl>
        ${c.stale ? `<p class="t-hint" style="margin-top:8px">Stale = not refreshed in this scan yet. A coin is checked again when the scanner reaches it.</p>` : ""}`
        : S2.empty("Local mode", "Is computer par candles database se aati hain; freshness Cloud par dikhti hai.", "database");
      document.getElementById("scanHint").textContent = "summary " + (s.cached ? `cached ${Math.round(s.age_s)} s` : "fresh");
    }

    async function charts() {
      let d;
      try { d = await S2.api("/api/wallet/equity"); } catch (e) { document.getElementById("eqChart").innerHTML = S2.errorBlock(e); return; }
      if (o.stale()) return;
      const pts = (d.points || []).filter(p => !isNaN(Date.parse(p.t)));
      const x = pts.map(p => Math.round(Date.parse(p.t) / 1000));
      const eq = pts.map(p => p.equity);
      let peak = -Infinity;
      const dd = eq.map(v => { peak = Math.max(peak, v); return peak > 0 ? -((peak - v) / peak) * 100 : 0; });
      document.getElementById("eqHint").textContent = `${pts.length - 2 > 0 ? pts.length - 2 : 0} closed trades, start ${f.money(d.start_balance)}`;
      const note = "Pehla trade band hone ke baad curve dikhega";
      if (pts.length <= 2) {             // only "start" and "now": nothing closed yet, a flat line would say nothing
        document.getElementById("eqChart").innerHTML = `<div class="chart-empty">${note}. Abhi equity ${f.money(eq[eq.length - 1])}.</div>`;
        document.getElementById("ddChart").innerHTML = `<div class="chart-empty" style="min-height:140px">${note}</div>`;
        return;
      }
      let marks = []; try { marks = ((await S2.api("/api/g2/marks")).marks || []).map(m => ({ t: Math.round(Date.parse(m.t) / 1000), kind: m.kind, text: m.text })).filter(m => !isNaN(m.t)); } catch (e) { /* marks are optional */ }
      await S2.chart(document.getElementById("eqChart"), { x, marks, series: [{ label: "Equity", values: eq, color: "accent", fill: true }], yFmt: v => "$" + Number(v).toFixed(2), emptyText: note });
      await S2.chart(document.getElementById("ddChart"), { x, height: 140, series: [{ label: "Drawdown", values: dd, color: "loss", fill: true }], yFmt: v => Number(v).toFixed(1) + "%", emptyText: note });
    }

    document.getElementById("homeRefresh").addEventListener("click", () => { load(true); charts(); });
    await load(false);
    const idle = window.requestIdleCallback || (fn => setTimeout(fn, 200));
    idle(() => { if (!o.stale()) charts(); });
  }

  S2.pages.wallet = { title: "Wallet (detail)", crumb: "Advanced · MAIN_WALLET · $100 paper", render };

  // ------------------------------------------------------------------ V4 U1: "Aaj ka haal"
  const NV = `<span class="badge nv" title="Naapa nahi gaya">NOT VERIFIED</span>`;
  const isNum = v => typeof v === "number" && isFinite(v);
  const n0 = v => (isNum(v) ? f.num(v, 0) : NV);

  // V4 M1: the bar uses the Mission page numbers (/api/v4/mission: wallet's UTC day, equity now minus equity at day start, open trades
  // marked), so home and Mission always agree. Missing -> NOT VERIFIED.
  function missionBar(m) {
    const t = (m && m.today) || {};
    const d = { pnl_usd: t.net_usd, mission_pct: t.progress_pct, mission_met: t.target_reached };
    const target = (m && m.target_usd) || 3;
    const head = `<strong><a href="#/mission">Mission: $${target.toFixed(2)} roz (paper)</a></strong>`;
    if (!isNum(d.pnl_usd) || !isNum(d.mission_pct)) return `<div class="mission"><div class="mission-h">${head}${NV}</div>
      <div class="mbar" role="img" aria-label="Mission progress not verified"><span style="width:0"></span></div></div>`;
    const pct = d.mission_pct, w = Math.max(0, Math.min(100, pct));
    return `<div class="mission"><div class="mission-h">${head}
        <span class="mono ${S2.cls(d.pnl_usd)}">${f.signedMoney(d.pnl_usd)} / $${target.toFixed(2)} &middot; ${esc(pct.toFixed(0))}% ${d.mission_met ? "&#9989;" : "&#10060;"}</span></div>
      <div class="mbar${pct < 0 ? " neg" : ""}" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${w.toFixed(0)}" aria-label="Mission progress"><span style="width:${w}%"></span></div>
      <div class="t-hint">${pct < 0 ? "Aaj nuksan hai, isliye bar khaali hai. " : ""}Wallet ka UTC din (${esc((m && m.day_utc) || "--")}), khule trades bhi shamil. Ek din ka nateeja kuch sabit nahi karta.</div></div>`;
  }

  // ------------------------------------------------------------------ P6: "Why does MAIN_WALLET have 0 trades?" (read-only, live from the wallet journal)
  S2.whyIdle = async function (host, o) {
    if (!host) return;
    host.innerHTML = `<div class="card" id="whyIdle" style="margin-top:12px">${S2.skeleton(3)}</div>`;
    const box = host.querySelector("#whyIdle");
    let d;
    try { d = await S2.api("/api/v6/ggm/why-idle?days=3", { timeout: 25000 }); }
    catch (e) { if (!(o && o.stale())) box.innerHTML = `<div class="card-b t-hint">Why-idle card: ${esc(e.message || "not reachable")}</div>`; return; }
    if (o && o.stale()) return;
    const zero = d.main_wallet_trades_total === 0;
    const title = d.main_wallet_trades_total === null ? "Why is MAIN_WALLET idle?" : zero ? "Why does MAIN_WALLET have 0 trades?" : "Why does MAIN_WALLET trade so rarely?";
    const idle = d.idle_now || {};
    const reasons = d.reasons || [];
    const rows = reasons.map(r => `<li class="why-row"><div class="why-top" style="display:flex;gap:10px;align-items:baseline"><strong class="mono" style="min-width:3ch">${esc(r.count)}</strong><span>${esc(r.hi)}</span><span class="t-3" style="margin-left:auto">${esc(r.pct)}%</span></div>
        <div class="mbar" role="img" aria-label="${esc(r.id)} ${esc(r.pct)}%"><span style="width:${Math.max(2, Math.min(100, Number(r.pct) || 0))}%"></span></div>
        <div class="t-hint" lang="en">${esc(r.en)}</div></li>`).join("");
    box.innerHTML = `<div class="card-h"><h3>${esc(title)}</h3><span class="t-hint">pichhle ${esc(d.days)} din &middot; read-only</span></div>
      <div class="card-b">
        <p class="why-claim"><strong>${esc(d.statement_hi)}</strong></p>
        <p class="t-hint" lang="en">${esc(d.statement_en)}</p>
        ${d.ok === false ? `<p class="t-hint">NOT VERIFIED: journal abhi padha nahi ja saka (${esc(d.error || "unknown")}). Koi number banaya nahi gaya.</p>` : `
        <p class="t-2">Is dauran <strong>${esc(d.signals_seen)}</strong> signal aaye jo trade nahi bane, <strong>${esc(d.entries)}</strong> trade khule${d.auto_paused_events ? `, ${esc(d.auto_paused_events)} strategy apne aap ruki` : ""}. MAIN_WALLET ke kul trades: <strong>${esc(d.main_wallet_trades_total ?? "--")}</strong>.</p>
        ${reasons.length ? `<ul class="why-list" style="list-style:none;padding:0;margin:12px 0 0;display:grid;gap:12px">${rows}</ul>` : `<p class="t-hint">Pichhle ${esc(d.days)} din mein koi rejected ya shadow signal journal mein nahi mila.</p>`}`}
        ${idle.state ? `<p class="t-hint" style="margin-top:12px">Abhi ki halat: <strong>${esc(idle.state)}</strong> &middot; ${esc(idle.reason || "")}</p>` : ""}
        <p class="t-hint">Paper trading, asli paisa nahi. Ye card sirf padhta hai, kuch badalta nahi.</p></div>`;
  };

  async function renderToday(el, o) {
    o.actions.innerHTML = `<button class="btn sm" id="ahRefresh" type="button">${icon("refresh-cw")}Refresh</button>`;
    const root = el;                                           // Prompt 3: the brain panel stays mounted; only #ahBody is re-rendered
    root.innerHTML = `<div id="sbHost"></div><div id="whyHost"></div><div id="ggmHost"></div><div id="ahBody"></div><div class="card" id="aiRepHost" style="margin-top:12px"></div>`;
    if (S2.homeAiReport) S2.homeAiReport(root.querySelector("#aiRepHost"));
    if (S2.whyIdle) S2.whyIdle(root.querySelector("#whyHost"), o);
    if (S2.ggmHome) S2.ggmHome(root.querySelector("#ggmHost"), o);          // GGM R6 edge card + P1 performance strip (pages_ggm.js)
    el = root.querySelector("#ahBody");
    const stopBrain = S2.brainPanel ? S2.brainPanel(root.querySelector("#sbHost"), o) : null;
    async function load(force) {
      let d, m = null;
      const mp = S2.api("/api/v4/mission", { timeout: 25000 }).catch(() => null);
      try { d = await S2.api("/api/v4/aaj" + (force ? "?refresh=true" : ""), { timeout: 25000 }); m = await mp; }
      catch (e) { if (!o.stale()) { el.innerHTML = S2.errorBlock(e, "ahRetry"); const b = document.getElementById("ahRetry"); if (b) b.onclick = () => load(true); } return; }
      if (o.stale()) return;
      const run = d.engine_running;
      const eng = run === true ? `<span class="up">${icon("circle-check")} Chal raha hai</span>` : run === false ? `<span class="down">${icon("circle-x")} Ruka hua hai</span>` : NV;
      const last = d.last_scan_at ? `${esc(f.time(d.last_scan_at))} <span class="t-3">&middot; ${esc(f.ago(d.last_scan_at))}</span>` : `<span class="t-3">abhi koi scan poora nahi hua</span>`;
      const issues = d.issues || [];
      const pnlCls = S2.cls(d.pnl_usd);
      el.innerHTML = `
        <h2 class="sb-h2">Aaj ke number</h2>
        <div class="paper-tag" role="note">${icon("info")}<strong>PAPER TRADING &mdash; asli paisa nahi</strong></div>
        ${issues.length ? `<div class="notice err" role="alert" style="margin-top:12px">${icon("triangle-alert")}<div><strong>Dhyan do:</strong> ${issues.map(esc).join("; ")}</div></div>` : ""}
        <div class="card" style="margin-top:12px"><div class="card-b">
          <div class="aaj-big">Engine: ${eng}</div>
          <div class="t-2" style="margin-top:4px">Aakhri scan: ${last}</div></div></div>
        <div class="ds-grid" style="margin-top:12px">
          <div class="card span-3"><div class="stat"><span class="k">${icon("refresh-cw")}Aaj ke scans</span><span class="v big">${n0(d.scans)}</span>
            <span class="d">errors: ${isNum(d.errors) ? `<span class="${d.errors ? "down" : ""}">${f.num(d.errors, 0)}</span>` : "NOT VERIFIED"}</span></div></div>
          <div class="card span-3"><div class="stat"><span class="k">${icon("bell")}Aaj ke signals</span><span class="v big">${n0(d.signals)}</span>
            <span class="d">wallet ko pesh hue (khule + ruke)</span></div></div>
          <div class="card span-3"><div class="stat"><span class="k">${icon("arrow-left-right")}Trades aaj</span><span class="v big">${n0(d.trades_opened)} <span class="t-3" style="font-size:16px">khule</span></span>
            <span class="d">${isNum(d.trades_closed) ? f.num(d.trades_closed, 0) : "NOT VERIFIED"} band hue</span></div></div>
          <div class="card span-3"><div class="stat"><span class="k">${icon("wallet")}Aaj ka paper P&amp;L</span><span class="v big ${pnlCls}">${isNum(d.pnl_usd) ? f.signedMoney(d.pnl_usd) : NV}</span>
            <span class="d ${pnlCls}">${isNum(d.pnl_pct) ? f.signedPct(d.pnl_pct) + " of $100" : "NOT VERIFIED"}</span></div></div>
        </div>
        <div class="card" style="margin-top:12px"><div class="card-b">${missionBar(m)}</div></div>
        <p class="t-hint" style="margin-top:12px">Aaj = Pakistan ka din, ${esc(f.time(d.window_start))} se ab tak. ${esc(d.pnl_note || "")}
          Updated ${esc(f.time(d.generated_at))}. Baaki detail: <a href="#/wallet">Wallet</a>, <a href="#/reports">Reports</a>, <a href="#/more">Advanced</a>.</p>`;
    }
    document.getElementById("ahRefresh").addEventListener("click", () => load(true));
    await load(false);
    const iv = setInterval(() => { if (o.stale()) clearInterval(iv); else if (!document.hidden) load(false); }, 60000);
    S2._cleanup = () => { clearInterval(iv); if (stopBrain) stopBrain(); };
  }

  S2.pages.home = { title: "Aaj ka haal", crumb: "Simple view · paper trading only", render: renderToday };
})();
