/* Mission "$3 per day" (master plan V4 M1, plan section 6): read-only view of GET /api/v4/mission (paper MAIN_WALLET, wallet's UTC day,
   net = equity now minus equity at the start of the day, open positions marked). Never adds risk; anything not measured says NOT VERIFIED. */
(function () {
  "use strict";
  const S2 = window.S2, esc = S2.esc, icon = S2.icon, f = S2.fmt;
  const NVT = "NOT VERIFIED";
  const NV = `<span class="badge nv" title="Naapa nahi gaya">${NVT}</span>`;
  const isNum = v => typeof v === "number" && isFinite(v);
  const money = v => (isNum(v) ? f.signedMoney(v) : NV);

  function ring(net, pct, target) {
    const r = 52, c = 2 * Math.PI * r;
    const w = isNum(pct) ? Math.max(0, Math.min(100, pct)) : 0;
    const label = isNum(net) ? `${f.signedMoney(net)} / $${target.toFixed(2)}` : NVT;
    const sub = isNum(pct) ? `${pct.toFixed(0)}%` : "";
    return `<svg class="mring" viewBox="0 0 128 128" role="img" aria-label="Mission progress: ${esc(label)} ${esc(sub)}">
      <circle cx="64" cy="64" r="${r}" class="mring-bg"/>
      ${w > 0 ? `<circle cx="64" cy="64" r="${r}" class="mring-fg" stroke-dasharray="${(c * w / 100).toFixed(1)} ${c.toFixed(1)}" transform="rotate(-90 64 64)"/>` : ""}
      <text x="64" y="60" text-anchor="middle" class="mring-t">${esc(sub || "—")}</text>
      <text x="64" y="80" text-anchor="middle" class="mring-s">of $${esc(target.toFixed(0))}</text></svg>
      <div class="mono ${S2.cls(net)}" style="font-size:20px;font-weight:600">${esc(label)}${sub ? " = " + esc(sub) : ""}</div>`;
  }

  function calendar(days) {
    if (!days || !days.length) return S2.empty("Abhi koi din record nahi", "Pehla din poora hone ke baad yahan dots aayenge.", "clock");
    return `<div class="mcal">${days.map(d => `<span class="mdot ${d.hit ? "hit" : d.pnl < 0 ? "loss" : "miss"}" title="${esc(d.day)}: ${esc(f.signedMoney(d.pnl))}${d.hit ? " (target pura)" : ""}"
      aria-label="${esc(d.day)} ${esc(f.signedMoney(d.pnl))} ${d.hit ? "hit" : "miss"}"></span>`).join("")}</div>
      <div class="t-hint" style="margin-top:6px"><span class="mdot hit sm"></span> $3 pura &nbsp; <span class="mdot miss sm"></span> nahi hua &nbsp; <span class="mdot loss sm"></span> nuksan (UTC din)</div>`;
  }

  function btc(b, net) {
    if (!b || b.status !== "OK") return `${NV} <span class="t-3">${esc((b && b.why) || "")}</span>`;
    return `BTC buy-and-hold: <span class="${S2.cls(b.pct)}">${f.signedPct(b.pct)}</span> (${esc(b.since || "--")} se; $100 par ${f.signedMoney(b.usd_on_100)})`;
  }

  async function render(el, o) {
    o.actions.innerHTML = `<button class="btn sm" id="msRefresh" type="button">${icon("refresh-cw")}Refresh</button>`;
    document.getElementById("msRefresh").onclick = () => S2.route();
    const d = await S2.api("/api/v4/mission", { timeout: 25000 });
    if (o.stale()) return;
    const target = isNum(d.target_usd) ? d.target_usd : 3;
    const t = d.today || {}, h = d.history || {};
    const top = `<div class="paper-tag" role="note">${icon("info")}<strong>${esc(d.label || "PAPER TRADING — asli paisa nahi")}</strong></div>
      <div class="notice" style="margin-top:12px">${icon("info")}<div>${esc(d.truth || "")}</div></div>`;
    if (d.status === NVT) {
      el.innerHTML = top + `<div class="card" style="margin-top:12px"><div class="card-b">${S2.empty("Mission abhi naapa nahi ja saka", "NOT VERIFIED: " + (d.why || ""), "triangle-alert")}</div></div>`;
      return;
    }
    const trades = d.trades_today || [];
    el.innerHTML = top + `
      <div class="ds-grid" style="margin-top:12px">
        <div class="card span-4"><div class="card-h"><h3>Aaj (wallet ka UTC din)</h3>${t.target_reached ? `<span class="badge chip chip-ok">${icon("circle-check")}Target pura</span>` : ""}</div>
          <div class="card-b mring-box">${ring(t.net_usd, t.progress_pct, target)}
            <dl class="kv" style="margin-top:12px;width:100%"><dt>Wallet ka %</dt><dd class="${S2.cls(t.pct_of_wallet)}">${isNum(t.pct_of_wallet) ? f.signedPct(t.pct_of_wallet) : NV}</dd>
              <dt>Equity ab</dt><dd>${isNum(t.equity) ? f.money(t.equity) : NV}</dd><dt>Din ke shuru mein</dt><dd>${isNum(t.day_start_equity) ? f.money(t.day_start_equity) : NV}</dd></dl>
            <p class="t-hint" style="margin-top:8px">Net = equity ab minus din ke shuru ki equity (fees aur slippage shamil, khule trades aaj ki keemat par). Din = ${esc(d.day_utc || "--")} UTC.</p></div></div>
        <div class="card span-8"><div class="card-h"><h3>Rules</h3><span class="t-hint">sirf zyada saavdhaan, kabhi zyada risk nahi</span></div>
          <div class="card-b"><ul style="margin:0;padding-left:18px">${(d.rules || []).map(r => `<li style="margin:4px 0">${esc(r)}</li>`).join("") || "<li>--</li>"}</ul></div>
          <div class="card-h" style="border-top:1px solid var(--line-soft)"><h3>Pichhle din</h3><span class="t-hint">${esc(h.days_hit ?? 0)} pure, ${esc(h.days_missed ?? 0)} nahi</span></div>
          <div class="card-b">${calendar(h.days)}
            <dl class="kv" style="margin-top:12px"><dt>Is hafte (7 din)</dt><dd class="${S2.cls(h.week_total)}">${money(h.week_total)}</dd>
              <dt>Is mahine (30 din)</dt><dd class="${S2.cls(h.month_total)}">${money(h.month_total)}</dd>
              <dt>Average / din</dt><dd class="${S2.cls(h.avg_per_day)}">${money(h.avg_per_day)}</dd>
              <dt>Sabse achha din</dt><dd>${h.best_day ? `${esc(h.best_day.day)} <span class="${S2.cls(h.best_day.pnl)}">${f.signedMoney(h.best_day.pnl)}</span>` : "—"}</dd>
              <dt>Sabse bura din</dt><dd>${h.worst_day ? `${esc(h.worst_day.day)} <span class="${S2.cls(h.worst_day.pnl)}">${f.signedMoney(h.worst_day.pnl)}</span>` : "—"}</dd>
              <dt>Muqabla</dt><dd>${btc(d.btc_buy_hold)}</dd></dl></div></div>
      </div>
      <h3 style="margin:20px 0 10px">Aaj ke trades</h3><div id="msTrades"></div>`;
    S2.table(document.getElementById("msTrades"), { rows: trades, search: false, pageSize: 10, csv: "mission_trades_today",
      columns: [{ key: "opened", label: "Khula (UTC + PKT)" }, { key: "closed", label: "Band (UTC + PKT)" },
        { key: "symbol", label: "Coin", render: v => `<span class="mono">${esc(v || "--")}</span>` }, { key: "strategy", label: "Strategy", fmt: v => String(v || "--").slice(0, 40) },
        { key: "entry", label: "Entry", num: true, fmt: f.price }, { key: "exit", label: "Exit", num: true, fmt: f.price },
        { key: "pnl", label: "P&L", num: true, fmt: v => (isNum(v) ? f.signedMoney(v) : "--"), cls: v => S2.cls(v) }, { key: "reason", label: "Kyun" }],
      emptyTitle: "Aaj abhi koi trade nahi", emptyText: "Wallet tabhi trade kholta hai jab signal saare gates pass kare. Target ke liye koi gate dheela nahi hota." });
  }

  S2.pages.mission = { title: "Mission", crumb: "$3 roz · paper trading", render };
})();
