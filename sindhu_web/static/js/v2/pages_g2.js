/* GRAND2 Part F pages (owner only, paper only): Real-money meter, Why not taken, Coin report card (+ probation sizing), Trade replay.
   Every page has a Hinglish "Ye page kya hai?" box. Nothing here places a trade or loosens a gate. */
(function () {
  "use strict";
  const S2 = window.S2, esc = S2.esc, icon = S2.icon;
  const explain = t => `<details class="sc-explain" open><summary>Ye page kya hai?</summary><p class="t-2">${t}</p></details>`;
  const lamp = ok => `<span class="badge ${ok ? "live" : "chip-bad"}">${ok ? "green" : "red"}</span>`;

  // ---------------------------------------------------------------- F: Ready for real money?
  async function realmoney(el, o) {
    const d = await S2.api("/api/g2/realmoney", { timeout: 30000 });
    if (o.stale()) return;
    el.innerHTML = `${explain("Ye 8 conditions batati hai jo asli paise se pehle poori honi chahiye. Abhi sab paper hai. Har condition green ya red hai aur red mein <strong>kitni kami hai</strong> wo likha hai. Ye sirf meter hai: isse koi trade ya setting nahi badalti.")}
      <div class="notice">${icon("shield")}<div><strong>${d.green} / ${d.total} green.</strong> ${esc(d.plain)}</div></div>
      <div class="ds-grid">${d.conditions.map(c => `<div class="card span-6"><div class="card-h"><h3>${esc(c.label)}</h3>${lamp(c.ok)}</div><div class="card-b">
        <p class="t-2">${esc(c.explain)}</p><dl class="kv"><dt>Abhi</dt><dd>${esc(c.current)}</dd><dt>Chahiye</dt><dd>${esc(c.needed)}</dd>${c.ok ? "" : `<dt>Kami</dt><dd><strong>${esc(c.missing)}</strong></dd>`}</dl>
        ${c.id === "approval" ? `<button class="btn sm" type="button" id="rmApprove">${c.ok ? "Approval wapas lo" : "Meri approval on karo"}</button>` : ""}</div></div>`).join("")}</div>
      <p class="t-hint">MAIN: epoch ${esc(d.main.epoch)}, ${esc(d.main.closed_trades)} band trade, ${esc(d.main.days)} din. Paper-only system: asli paise ka koi feature maujood nahi hai.</p>`;
    const b = document.getElementById("rmApprove");
    if (b) b.addEventListener("click", async () => {
      const on = !d.conditions.find(c => c.id === "approval").ok;
      if (!(await S2.confirm("Owner approval", on ? "Approval flag on karein? Isse koi trade ya real paisa nahi chalta, sirf meter ki ek condition green hoti hai." : "Approval flag off karein?", "Haan", false))) return;
      try { await S2.api("/api/g2/realmoney/approval", { method: "POST", body: { on, confirm: true } }); S2.route(); } catch (e) { S2.toast(e.message, "err"); }
    });
  }
  S2.pages.realmoney = { title: "Asli paise ke liye taiyaar?", crumb: "8 conditions, green/red", render: realmoney };

  // ---------------------------------------------------------------- B: Why not taken
  const OUT = { STOP: ["live", "Stop lagta: nuksan bacha"], TARGET: ["chip-warn", "Target lagta: kamai chhooti"], OPEN: ["", "Abhi khula"], UNKNOWN: ["", "pata nahi"] };
  async function whynot(el, o) {
    const d = await S2.api("/api/g2/whynot?limit=40", { timeout: 60000 });
    if (o.stale()) return;
    const gates = Object.entries(d.by_gate || {}).sort((a, b) => b[1] - a[1]);
    el.innerHTML = `${explain("Jo signal gates ne roke wo yahan hain: kaunsa gate, kaunsa coin, kyun. 'Baad mein kya hota' sirf padhai hai (shadow): kuch trade nahi hua. Isse dekhte hain ki gates sahi the ya nahi.")}
      <div class="card"><div class="card-h"><h3>Gate ke hisaab se</h3></div><div class="card-b">${gates.length ? gates.map(g => `<span class="badge">${esc(g[0])} &middot; ${g[1]}</span> `).join("") : `<p class="t-hint">Abhi koi rejected signal nahi.</p>`}</div></div>
      <div id="wnTable"></div>`;
    S2.table(document.getElementById("wnTable"), { columns: [
      { key: "at", label: "Kab", render: v => `<span class="mono">${esc(String(v || "").slice(0, 16).replace("T", " "))}</span>` },
      { key: "symbol", label: "Coin" }, { key: "strategy", label: "Strategy", cls: "wrap" }, { key: "gate", label: "Gate" },
      { key: "reason", label: "Wajah", cls: "wrap", render: v => `<span class="t-2">${esc(String(v).slice(0, 120))}</span>` },
      { key: "outcome", label: "Baad mein kya hota", get: r => (r.outcome ? r.outcome.state : "--"), render: (v, r) => (r.outcome ? `<span class="badge ${(OUT[v] || [""])[0]}">${esc((OUT[v] || ["", v])[1])}</span><div class="t-hint">${r.outcome.r !== undefined ? esc(r.outcome.r + " R") : ""}</div>` : `<span class="t-3">--</span>`) },
    ], rows: d.rows, csv: "why_not_taken", sortKey: "at", sortDir: "desc", filters: [{ key: "gate", label: "Gate" }], searchPlaceholder: "coin ya gate", emptyTitle: "Koi rejected signal nahi" });
  }
  S2.pages.whynot = { title: "Kyun nahi liya", crumb: "Gate-rejected signals + shadow outcome", render: whynot };

  // ---------------------------------------------------------------- D + G: Coin report card, probation sizing
  async function coins(el, o) {
    const [d, p] = await Promise.all([S2.api("/api/g2/coins", { timeout: 30000 }), S2.api("/api/g2/probation", { timeout: 60000 }).catch(() => null)]);
    if (o.stale()) return;
    el.innerHTML = `${explain("Har coin ka report: kitne trade, jeet %, P&L. 'Block' coin ko MAIN ki allowlist se hatata hai (sirf aur sakht karna, confirm ke saath, change log mein likha jata hai). Neeche naye strategies ka probation size dikhta hai: 0.25% se shuru, sirf proof ke baad badhta hai (sirf dikhawa, koi asli effect nahi).")}
      <div id="cnTable"></div>
      ${p ? `<h2 class="rs-h">Probation sizing (G)</h2><p class="t-2">${esc(p.rule)}</p><div id="prTable"></div>` : ""}`;
    S2.table(document.getElementById("cnTable"), { columns: [
      { key: "symbol", label: "Coin", render: v => `<strong>${esc(v)}</strong>` },
      { key: "trades", label: "Trades", num: true }, { key: "win_pct", label: "Win %", num: true, fmt: v => (v === null ? "--" : v + " %") },
      { key: "pnl", label: "P&L $", num: true, fmt: v => Number(v).toFixed(2) },
      { key: "allowed", label: "Halat", get: r => (r.allowed ? "allowed" : "blocked"), render: v => `<span class="badge ${v === "allowed" ? "live" : "chip-bad"}">${v}</span>` },
      { key: "act", label: "", render: (v, r) => `<button class="btn sm" type="button" data-coin="${esc(r.symbol)}" data-to="${r.allowed ? "block" : "allow"}">${r.allowed ? "Block" : "Allow"}</button>` },
    ], rows: d.coins, csv: "coin_report", sortKey: "symbol", sortDir: "asc", emptyTitle: "Koi coin nahi" });
    document.getElementById("cnTable").addEventListener("click", async e => {
      const b = e.target.closest("[data-coin]"); if (!b) return;
      const to = b.dataset.to, sym = b.dataset.coin;
      if (!(await S2.confirm(sym + " " + to + "?", to === "block" ? `${sym} MAIN allowlist se hat jayega (naye trade nahi). Ye change log mein likha jayega.` : `${sym} wapas allowlist mein aayega.`, "Haan, " + to, to === "block"))) return;
      try { await S2.api("/api/g2/coins/" + sym, { method: "POST", body: { allowed: to === "allow", confirm: true } }); S2.toast("Ho gaya. Change log mein likha."); S2.route(); } catch (err) { S2.toast(err.message, "err"); }
    });
    if (p) S2.table(document.getElementById("prTable"), { columns: [
      { key: "short", label: "ST" }, { key: "name", label: "Strategy", cls: "wrap", render: v => esc(String(v).slice(0, 48)) },
      { key: "status", label: "Status" }, { key: "closed_forward_trades", label: "Forward trades", num: true },
      { key: "probation_risk_pct", label: "Risk %", num: true, fmt: v => Number(v).toFixed(2) },
      { key: "proven", label: "Proof", get: r => (r.proven ? "PASS" : "nahi"), render: v => `<span class="badge ${v === "PASS" ? "live" : ""}">${v}</span>` },
    ], rows: p.rows, csv: "probation", sortKey: "short", sortDir: "asc", emptyTitle: "Koi strategy nahi" });
  }
  S2.pages.coins = { title: "Coin report card", crumb: "Coin ke hisaab se trades, allow/block", render: coins };

  // ---------------------------------------------------------------- C: Trade replay (opens the School chart on that coin)
  async function replay(el, o) {
    const id = decodeURIComponent((location.hash.split("?id=")[1] || "").split("&")[0]);
    el.innerHTML = explain("Ek trade ko School chart par candle-by-candle dekho: entry, stop, target aur wo kyun liya gaya ya kyun haara. Chart pe 'Replay' dabao aur candle-by-candle chalao.");
    if (!id) { el.insertAdjacentHTML("beforeend", `<p class="t-hint">Trades page se koi band trade chuno (Replay button), ya yahan trade id do.</p>`); return; }
    const d = await S2.api("/api/g2/replay/" + encodeURIComponent(id), { timeout: 30000 });
    if (o.stale()) return;
    const p = d.position;
    el.insertAdjacentHTML("beforeend", `<div class="card"><div class="card-h"><h3>${esc(p.symbol)} ${esc(p.side || "")} &middot; ${esc(p.strategy_name || p.strategy_id)}</h3></div><div class="card-b"><dl class="kv">
      <dt>Entry</dt><dd>${esc(p.entry_price)}</dd><dt>Stop</dt><dd>${esc(p.stop_loss)}</dd><dt>Target</dt><dd>${esc(p.take_profit)}</dd>
      <dt>Result</dt><dd>${p.status === "closed" ? `exit ${esc(p.exit_price)}, P&L $${Number(p.pnl || 0).toFixed(2)} (${esc(p.exit_reason || "")})` : "abhi khula"}</dd>
      <dt>Kyun liya</dt><dd>${d.journal.map(j => esc(j.event + ": " + j.reason)).join("<br>") || "--"}</dd></dl>
      <button class="btn primary" type="button" id="rpOpen">School chart par dekho</button></div></div>`);
    document.getElementById("rpOpen").addEventListener("click", () => {
      try { const k = "sindhu_school_chart_v1"; const cur = JSON.parse(localStorage.getItem(k) || "{}"); cur.coin = d.coin; cur.tf = p.timeframe && ["15m", "1h", "4h", "1d"].includes(p.timeframe) ? p.timeframe : "1h"; cur.layers = Object.assign({ trades: true }, cur.layers || {}); localStorage.setItem(k, JSON.stringify(cur)); } catch (e) { /* prefs optional */ }
      S2.go("school_chart");
    });
  }
  S2.pages.replay = { title: "Trade replay", crumb: "School chart par ek trade", render: replay };
})();
