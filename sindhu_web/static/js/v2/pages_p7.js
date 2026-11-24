/* P7 (owner only, PAPER only): Research wallets overview (filter Sab/Profit/Loss, previous epochs) + Lab bina fee dashboard. Record only, no orders. */
(function () {
  "use strict";
  const S2 = window.S2, esc = S2.esc, icon = S2.icon;
  const num = (v, d) => (v === null || v === undefined || isNaN(v) ? "--" : Number(v).toFixed(d === undefined ? 2 : d));
  const usd = v => (v === null || v === undefined || isNaN(v) ? "--" : (v < 0 ? "-$" : "$") + Math.abs(Number(v)).toFixed(2));
  const pct = v => (v === null || v === undefined ? "--" : (v * 100).toFixed(0) + " %");
  const table = (head, rows, empty) => rows.length ? `<div class="tbl-wrap"><table class="tbl dense"><thead><tr>${head.map(h => `<th class="${h[1] || ""}">${esc(h[0])}</th>`).join("")}</tr></thead><tbody>${rows.join("")}</tbody></table></div>` : `<p class="t-hint">${esc(empty)}</p>`;

  // ------------------------------------------------------------------ Research wallets
  async function renderResearch(el, o) {
    o.actions.innerHTML = "";
    const d = await S2.api("/api/p7/research-wallets", { timeout: 30000 });
    if (o.stale()) return;
    let flt = "all";
    const draw = () => {
      const rows = d.wallets.filter(w => flt === "all" || w.tag === flt);
      const btn = (k, t) => `<button type="button" class="btn sm ${flt === k ? "pri" : ""}" data-f="${k}" aria-pressed="${flt === k}">${t}</button>`;
      el.innerHTML = `<div class="notice">${icon("flask-conical")}<div>${esc(d.label)}</div></div>
        <p style="margin:12px 0">${btn("all", "Sab")} ${btn("profit", "Profit")} ${btn("loss", "Loss")} <span class="t-hint">${rows.length} / ${d.count} wallets</span></p>
        <div class="card"><div class="card-b flush">${table([["Wallet"], ["Epoch", "num"], ["Equity", "num"], ["P&L", "num"], ["Khule", "num"], ["Band", "num"], ["Status"], [""]],
          rows.map(w => `<tr><td>${esc(w.name)}</td><td class="num">E${w.epoch}</td><td class="num">${usd(w.equity)}</td><td class="num ${w.pnl >= 0 ? "good" : "bad"}">${w.pnl >= 0 ? "+" : ""}${num(w.pnl)}</td>
            <td class="num">${w.open_positions}</td><td class="num">${w.closed_trades}</td><td>${esc(w.state || w.status || "")}</td>
            <td><a class="btn sm" href="#/labwallet?id=${encodeURIComponent(w.id)}">Kholo / edit</a></td></tr>`), "Is filter mein koi wallet nahi.")}</div></div>
        <div class="card"><div class="card-h"><h3>Purane epochs (sirf dekhne ke liye)</h3></div><div class="card-b flush">${table([["Wallet"], ["Epoch", "num"], ["Trades", "num"], ["Archive id"], ["Kab"]],
          d.wallets.flatMap(w => (w.previous_epochs || []).map(p => `<tr><td>${esc(w.name)}</td><td class="num">E${p.epoch}</td><td class="num">${p.positions}</td><td class="mono">${esc(p.archive_id)}</td><td class="mono">${esc(p.archived_at)}</td></tr>`)),
          "Abhi koi purana epoch nahi. Naya epoch tabhi banta hai jab owner migration chalata hai; purana data hamesha archive mein rehta hai, delete nahi hota.")}</div></div>`;
      el.querySelectorAll("[data-f]").forEach(b => b.addEventListener("click", () => { flt = b.dataset.f; draw(); }));
    };
    draw();
  }

  // ------------------------------------------------------------------ Lab bina fee
  async function renderLab(el, o) {
    o.actions.innerHTML = "";
    const d = await S2.api("/api/p7/lab-nofee", { timeout: 30000 });
    if (o.stale()) return;
    const c = d.combined, cfg = d.config;
    const card = (k, v, sub) => `<div class="card span-4"><div class="stat"><span class="k">${esc(k)}</span><span class="v">${v}</span><span class="d">${sub}</span></div></div>`;
    el.innerHTML = `<div class="notice warn">${icon("triangle-alert")}<div><strong>${esc(d.label)}</strong>. ${esc(d.footer)}.${d.scanner_hook_wired ? "" : " Scanner abhi is book se juda nahi hai, isliye trades tabhi aayenge jab hook jodha jaye."}</div></div>
      <div class="ds-grid" style="margin-top:12px">
        ${card("Combined book (bina fee)", usd(c.balance), `P&L ${usd(c.pnl)} &middot; ${c.trades} band &middot; ${c.open} khule`)}
        ${card("Fee ke saath (shadow 0.15% har taraf)", usd(c.balance_with_fee), `P&L ${usd(c.pnl_with_fee)}`)}
        ${card("Jeet %", c.win_rate === null ? "abhi kam data" : pct(c.win_rate), `exposure ${usd(c.open_notional)} / cap ${usd(cfg.combined_exposure_cap)}`)}
      </div>
      <div class="card"><div class="card-h"><h3>Strategies aur tiers</h3><span class="t-hint">${cfg.tier_min_trades} se kam trades = "abhi kam data", ranking nahi</span></div><div class="card-b flush">${table(
        [["Strategy"], ["Tier"], ["Win % (window)", "num"], ["Trades", "num"], ["Balance", "num"], ["Fee ke saath", "num"]],
        d.strategies.map(s => `<tr><td class="mono">${esc(s.strategy_id)}</td><td>${esc(s.tier)}</td><td class="num">${pct(s.tier_win_rate)}</td><td class="num">${s.trades}</td><td class="num">${usd(s.balance)}</td><td class="num">${usd(s.balance_with_fee)}</td></tr>`),
        "Abhi koi strategy trade nahi hui.")}
        <p class="t-hint" style="padding:8px 12px">${esc(d.tier_report.note)}</p></div></div>
      <div class="card"><div class="card-h"><h3>Journal (aakhri 30)</h3></div><div class="card-b flush">${table([["Kab"], ["Book"], ["Event"], ["Code"], ["Wajah"]],
        d.journal.map(j => `<tr><td class="mono">${esc(String(j.ts).slice(0, 16))}</td><td>${esc(j.book)}</td><td>${esc(j.event)}</td><td class="mono">${esc(j.code)}</td><td>${esc(j.reason)}</td></tr>`), "Abhi koi journal entry nahi.")}</div></div>
      <div class="card"><div class="card-h"><h3>Lab settings (sirf Lab, MAIN nahi)</h3></div><div class="card-b"><div id="p7cfg" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:8px">${
        Object.keys(cfg).map(k => `<label class="t-hint">${esc(k)}<input class="inp" data-k="${esc(k)}" type="number" step="any" value="${esc(cfg[k])}"></label>`).join("")}</div>
        <p><button class="btn pri" id="p7save" type="button">Badlav dekhein aur save karein</button></p></div></div>`;
    document.getElementById("p7save").addEventListener("click", async () => {
      const ch = {}, lines = [];
      el.querySelectorAll("#p7cfg [data-k]").forEach(i => { const k = i.dataset.k, nv = Number(i.value); if (nv !== cfg[k]) { ch[k] = nv; lines.push(`${k}: ${cfg[k]} -> ${nv}`); } });
      if (!lines.length) { S2.toast("Kuch badla nahi."); return; }
      if (!(await S2.confirm("Lab settings badlein?", lines.join(" | "), "Haan, save", true))) return;
      try { await S2.api("/api/p7/lab-nofee/config", { method: "POST", body: { changes: ch, confirm: true } }); S2.toast("Save ho gaya."); renderLab(el, o); }
      catch (e) { S2.toast("Fail: " + e.message, "err"); }
    });
  }

  S2.pages.rwallets = { title: "Research wallets", crumb: "Experiment wallets, epochs, profit/loss filter", render: renderResearch };
  S2.pages.labnofee = { title: "Lab bina fee", crumb: "Sirf dekhne ke liye, real paisa nahi", render: renderLab };
})();
