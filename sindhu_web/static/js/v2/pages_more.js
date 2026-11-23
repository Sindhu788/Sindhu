/* Advanced (master plan V4 U2; was More / Legacy, V2 PG8): Advanced pages, the main menu on phones, every old page (nothing removed)
   in a closed section, and the Reports view (V4 U3).
   The list mirrors sindhu_web/api/home.py NAV_PAGES (generated at PG8); pages rebuilt in v2 are marked. Old pages open at /legacy. */
(function () {
  "use strict";
  const S2 = window.S2, esc = S2.esc, icon = S2.icon;
  const LEGACY = [{"id":"ceo","label":"SINDHU CEO","group":"CEO / Orchestrator"},{"id":"home","label":"Dashboard","group":"CEO / Orchestrator"},{"id":"compare","label":"Compare","group":"Research"},{"id":"backtesting","label":"Backtesting","group":"Research"},{"id":"backtest_history","label":"Backtest History","group":"Research"},{"id":"pipeline_history","label":"Pipeline History","group":"Research"},{"id":"web_sourced_strategies","label":"Web-Sourced Strategies","group":"Research"},{"id":"knowledge","label":"Knowledge","group":"Research"},{"id":"concepts","label":"Concepts","group":"Research","url":"/static/concepts.html"},{"id":"market","label":"Market","group":"Data"},{"id":"data","label":"Data","group":"Data"},{"id":"strategies","label":"Strategies","group":"Strategy"},{"id":"sindhu_strategy","label":"SINDHU Strategy","group":"Strategy"},{"id":"knowledge_compiler","label":"Knowledge Compiler","group":"Strategy"},{"id":"ai_center","label":"AI Center","group":"Strategy"},{"id":"clarification_center","label":"Clarification","group":"Strategy"},{"id":"paper_trading","label":"Paper Trading","group":"Trading / Execution"},{"id":"telegram_dashboard","label":"Telegram Signals","group":"Trading / Execution"},{"id":"signal_tracker","label":"Signal Tracker","group":"Trading / Execution"},{"id":"challenge_mode","label":"Challenge Mode","group":"Trading / Execution"},{"id":"external_signals","label":"External Signal Tracker","group":"Trading / Execution"},{"id":"practice_mode","label":"Practice Mode","group":"Trading / Execution"},{"id":"risk_department","label":"Risk","group":"Risk"},{"id":"strategy_lifecycle","label":"Strategy Lifecycle","group":"Learning / Reflection"},{"id":"evolution","label":"Evolution","group":"Learning / Reflection"},{"id":"evolution_history","label":"Evolution History","group":"Learning / Reflection"},{"id":"self_learning","label":"Self-Learning Engine","group":"Learning / Reflection"},{"id":"strategy_lab","label":"Strategy Lab","group":"Learning / Reflection"},{"id":"reports","label":"Reports","group":"Reporting"},{"id":"memory_core","label":"Memory Core","group":"Memory Core"},{"id":"control_center","label":"Control Center","group":"Operations / System"},{"id":"live_logs","label":"Live Logs","group":"Operations / System"},{"id":"project_status","label":"Project Status","group":"Operations / System"},{"id":"incidents","label":"Incidents","group":"Operations / System"},{"id":"settings","label":"Settings","group":"Operations / System"},{"id":"configuration_panel","label":"Configuration Panel","group":"Operations / System"}];
  const REBUILT = { wallet: "wallet", paper_trading: "trades", strategies: "strategies", backtesting: "backtests", settings: "settings", configuration_panel: "settings", control_center: "system" };

  function render(el, o) {
    o.actions.innerHTML = "";
    const groups = {};
    LEGACY.forEach(p => { (groups[p.group] = groups[p.group] || []).push(p); });
    const tile = n => `<a class="btn span-3" href="#/${n.id}">${icon(n.icon)}${esc(n.label)}</a>`;
    // phone: the 6 main items too (the bottom bar has room for 4 of them)
    const main = `<div class="card adv-main" style="margin-bottom:16px"><div class="card-h"><h3>Main menu</h3></div><div class="card-b"><div class="ds-grid">
      ${S2.NAV.map(tile).join("")}</div></div></div>`;
    const groups2 = {};
    (S2.ADVANCED || []).forEach(a => { (groups2[a.group || "Other"] = groups2[a.group || "Other"] || []).push(a); });
    const adv = Object.entries(groups2).map(([g, items]) => `<div class="card" style="margin-bottom:16px"><div class="card-h"><h3>${esc(g)}</h3><span class="t-hint">${items.length} pages, paper trading only</span></div>
      <div class="card-b"><div class="ds-grid">${items.map(tile).join("")}${g === "System & learning" ? `<a class="btn span-3" href="#/ui-kit">${icon("layers")}UI kit</a>` : ""}</div></div></div>`).join("");
    el.innerHTML = main + adv + `<details class="card"><summary class="card-h" style="cursor:pointer"><h3>Purane pages (old dashboard)</h3><span class="t-hint">${LEGACY.length} pages, sab chalte hain</span></summary>
      <div class="card-b"><p class="t-2" style="margin-bottom:12px">Old dashboard ke saare pages yahan hain; kuch nahi hataya gaya. Naye bane pages par "new" likha hai.
      <a href="/legacy">Old dashboard kholo</a>.</p><div class="ds-grid">` +
      Object.entries(groups).map(([g, items]) => `<div class="card span-4"><div class="card-h"><h3>${esc(g)}</h3><span class="t-hint">${items.length}</span></div>
        <div class="card-b" style="padding:6px"><ul style="list-style:none;margin:0;padding:0">${items.map(p => `<li><a class="btn ghost set-nav" href="${esc(p.url || "/legacy#" + p.id)}">${esc(p.label)}
          ${REBUILT[p.id] ? `<span class="badge live" style="margin-left:auto">new: ${esc(REBUILT[p.id])}</span>` : ""}</a></li>`).join("")}</ul></div></div>`).join("") + `</div></div></details>`;
  }

  S2.pages.more = { title: "Advanced", crumb: "Baaki saare pages", render };

  // ---------- master plan V4 U3: Reports (saved daily Hinglish reports; read-only)
  async function renderReports(el, o) {
    o.actions.innerHTML = `<button class="btn sm" id="rpRefresh" type="button">${icon("refresh-cw")}Refresh</button>`;
    document.getElementById("rpRefresh").onclick = () => S2.route();
    const [list, pv] = await Promise.all([S2.api("/api/v4/daily-reports?limit=30", { timeout: 25000 }),
      S2.api("/api/v4/daily-reports/preview", { timeout: 25000 }).catch(e => ({ ok: false, error: e.message }))]);
    if (o.stale()) return;
    const rows = list.reports || [];
    const tg = list.owner_chat_set ? (list.send_allowed ? "Telegram: owner ki private chat par roz bhejti hai." : "Telegram: is laptop copy se nahi bhejti (Cloud bhejta hai).")
      : "Telegram: OWNER_CHAT_ID set nahi, isliye report sirf yahan save hoti hai (OWNER_TODO dekho).";
    const pre = t => `<pre class="mono report-text">${esc(t || "")}</pre>`;
    el.innerHTML = `<div class="notice">${icon("info")}<div><strong>PAPER TRADING — asli paisa nahi.</strong> Roz ki report ${esc(list.report_time || "18:30 UTC (23:30 PKT)")} par banti aur save hoti hai.
        ${esc(tg)} Jo number naapa nahi gaya woh NOT VERIFIED dikhata hai.</div></div>
      <div class="ds-grid" style="margin-top:16px">
        <div class="card span-6"><div class="card-h"><h3>Abhi tak (aaj)</h3><span class="t-hint">preview, save ya send nahi hui</span></div>
          <div class="card-b">${pv && pv.ok ? pre(pv.text) + `<p class="t-hint" style="margin-top:8px">${esc((pv.data || {}).pnl_note || "")}</p>` : S2.errorBlock({ message: (pv && pv.error) || "" })}</div></div>
        <div class="card span-6"><div class="card-h"><h3>Saved reports</h3><span class="t-hint">${rows.length} din</span></div>
          <div class="card-b">${rows.length ? rows.map(r => `<details style="border-top:1px solid var(--line-soft);padding:8px 0"${r === rows[0] ? " open" : ""}>
            <summary style="cursor:pointer"><strong>${esc(r.pkt_day)}</strong> <span class="t-3">bani ${esc(S2.fmt.time(r.created_at))} &middot; ${esc(r.telegram_status || "--")}${r.sent_at ? " " + esc(S2.fmt.time(r.sent_at)) : ""}</span></summary>
            ${pre(r.text)}</details>`).join("")
            : S2.empty("Abhi koi saved report nahi", "Pehli report aaj 23:30 PKT (18:30 UTC) par save hogi, agar server us waqt chal raha ho.", "file-text")}</div></div>
      </div>`;
  }
  S2.pages.reports = { title: "Reports", crumb: "Roz ki Hinglish report", render: renderReports };
})();
