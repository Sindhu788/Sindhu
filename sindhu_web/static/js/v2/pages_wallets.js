/* Wallets + Limits (Grand Phase 3, owner only): all wallets side by side (MAIN vs LAB clearly separated), a dashboard per wallet, LAB creation and the
   limits editor with hard floors/ceilings, old -> new confirmation and a reset to the safe defaults. Paper trading only. Old UI style. */
(function () {
  "use strict";
  const S2 = window.S2, esc = S2.esc, icon = S2.icon;
  const num = (v, d) => (v === null || v === undefined ? "--" : Number(v).toFixed(d === undefined ? 2 : d));
  const usd = v => (v === null || v === undefined ? "--" : "$" + Number(v).toFixed(2));
  const ST = { active: ["live", "chal raha"], paused: ["chip-bad", "ruka hua"] };
  let selected = null;

  function card(c) {
    const lab = c.type === "LAB";
    const st = ST[c.status] || ["", c.status];
    return `<button class="card wl-card ${lab ? "lab" : "main"} ${selected === c.id ? "sel" : ""}" type="button" data-w="${esc(c.id)}">
      <div class="card-h"><h3>${esc(c.name)}</h3><span class="badge ${lab ? "chip-warn" : "live"}">${c.type}</span></div>
      <div class="card-b"><div class="wl-eq">${usd(c.equity)}</div>
        <div class="${c.pnl >= 0 ? "good" : "bad"}">${c.pnl >= 0 ? "+" : ""}${num(c.pnl)} USD</div>
        <div class="t-hint">${c.open_positions} khule &middot; ${c.closed_trades} band &middot; <span class="badge ${st[0]}">${esc(st[1])}</span></div>
        <div class="t-hint">${lab ? "experiment - not trusted" : esc(c.state || "")}</div></div></button>`;
  }

  function curve(pts) {
    if (!pts || pts.length < 2) return `<p class="t-hint">Abhi equity curve ke liye band trades nahi.</p>`;
    const W = 640, H = 200, P = 30, ys = pts.map(p => p.equity), y0 = Math.min.apply(null, ys), y1 = Math.max.apply(null, ys);
    const X = i => P + (W - 2 * P) * i / (pts.length - 1), Y = v => H - P - (H - 2 * P) * (v - y0) / ((y1 - y0) || 1);
    return `<svg viewBox="0 0 ${W} ${H}" class="wi-chart" role="img" aria-label="Equity curve"><path d="${pts.map((p, i) => (i ? "L" : "M") + X(i).toFixed(1) + " " + Y(p.equity).toFixed(1)).join(" ")}" class="after"/>
      <text x="${P}" y="14" class="lbl">${usd(y1)}</text><text x="${P}" y="${H - 6}" class="lbl">${usd(y0)}</text></svg>`;
  }

  function table(cols, rows, empty) {
    if (!rows.length) return `<p class="t-hint">${empty}</p>`;
    return `<table class="tbl"><thead><tr>${cols.map(c => `<th>${c[1]}</th>`).join("")}</tr></thead><tbody>${rows.map(r => `<tr>${cols.map(c => `<td class="${c[2] || ""}">${c[3] ? c[3](r[c[0]], r) : esc(r[c[0]] === null || r[c[0]] === undefined ? "--" : r[c[0]])}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
  }

  async function dashboard(box, id, strategies, profiles, rerender) {
    const d = await S2.api("/api/v5/wallets/" + encodeURIComponent(id), { timeout: 30000 });
    const lab = d.type === "LAB", s = d.stats || {};
    const why = d.why_not_taken || {};
    const whyRows = lab ? Object.keys(why).map(k => ({ code: k, n: why[k] })) : Object.keys(why.rejected || {}).map(k => ({ code: "reject: " + k, n: why.rejected[k] })).concat(Object.keys(why.shadow || {}).map(k => ({ code: "shadow: " + k, n: why.shadow[k] })));
    box.innerHTML = `<h2 class="rs-h">${esc(d.name)} ${lab ? `<span class="badge chip-warn">experiment - not trusted</span>` : `<span class="badge live">MAIN</span>`}</h2>
      <div class="ds-grid">
        <div class="card span-3"><div class="stat"><span class="k">Equity</span><span class="v">${usd(d.equity)}</span><span class="d">start ${usd(d.start_balance)}</span></div></div>
        <div class="card span-3"><div class="stat"><span class="k">Profit factor</span><span class="v">${num(s.profit_factor)}</span><span class="d">${s.closed_trades || 0} band trades</span></div></div>
        <div class="card span-3"><div class="stat"><span class="k">Win %</span><span class="v">${s.win_pct === null || s.win_pct === undefined ? "--" : num(s.win_pct, 1)}</span><span class="d">fees ke baad</span></div></div>
        <div class="card span-3"><div class="stat"><span class="k">Max drawdown</span><span class="v">${num(d.max_drawdown_pct, 1)} %</span><span class="d">peak se</span></div></div>
      </div>
      ${d.paused_why ? `<div class="notice warn">${icon("triangle-alert")}<div>Wallet ruka hua: ${esc(d.paused_why)}</div></div>` : ""}
      <div class="card"><div class="card-h"><h3>Equity curve</h3></div><div class="card-b">${curve(d.equity_curve)}</div></div>
      <div class="card"><div class="card-h"><h3>Khule trades</h3></div><div class="card-b">${table([["symbol", "Coin"], ["strategy_id", "Strategy", "mono"], ["entry_price", "Entry", "mono", v => num(v, 4)], ["notional", "Size", "mono", v => usd(v)], ["stop_loss", "Stop", "mono", v => num(v, 4)], ["take_profit", "Target", "mono", v => num(v, 4)], ["opened_at", "Kab", "mono"]], d.open || [], "Koi khula trade nahi.")}</div></div>
      <div class="card"><div class="card-h"><h3>Trade list (last 100)</h3></div><div class="card-b">${table([["symbol", "Coin"], ["strategy_id", "Strategy", "mono"], ["pnl", "PnL", "mono", v => num(v, 4)], ["close_reason", "Kyun band"], ["closed_at", "Kab", "mono"]], d.trades || [], "Abhi koi band trade nahi.")}</div></div>
      <div class="card"><div class="card-h"><h3>Trade kyun nahi liye (why-not-taken)</h3></div><div class="card-b">${table([["code", "Wajah"], ["n", "Kitni baar", "mono"]], whyRows, "Abhi koi record nahi.")}</div></div>
      ${lab ? `<div class="card"><div class="card-h"><h3>Is wallet ke settings</h3></div><div class="card-b" id="wlEdit"></div></div>` : ""}
      <p class="t-hint">Limits badalne ke liye: <a href="#/limits" id="wlToLimits">Limits page</a>. Badlav agle scan se lagta hai; khule trades nahi badalte.</p>`;
    document.getElementById("wlToLimits").addEventListener("click", () => { try { sessionStorage.setItem("limitsWallet", id); } catch (e) { /* storage may be blocked */ } });
    if (lab) {
      const ed = document.getElementById("wlEdit");
      ed.innerHTML = `<p class="t-hint">Strategies (kai ek saath chun sakte hain; FAILED/shadow bhi chalte hain kyunki ye experiment hai):</p>
        <div class="wl-strats" id="wlStrats">${strategies.map(x => `<label class="wl-s"><input type="checkbox" value="${esc(x.id)}" ${(d.strategies || []).indexOf(x.id) >= 0 ? "checked" : ""}> <strong>${esc(x.short)}</strong> ${esc(String(x.name).slice(0, 46))} <span class="t-3">${esc(x.class || "")} ${esc(x.tf || "")}</span></label>`).join("")}</div>
        <button class="btn sm" id="wlSaveS" type="button">Strategies save karo</button>
        <p class="t-hint" style="margin-top:12px">Exit profile (default none). Abhi profile sirf chuna aur save hota hai; live trades par lagana agla kadam hai, aur What-If page mein pehle test hota hai.</p>
        <select class="inp" id="wlProf">${Object.keys(profiles).map(p => `<option ${p === d.exit_profile ? "selected" : ""}>${esc(p)}</option>`).join("")}</select> <button class="btn sm" id="wlSaveP" type="button">Profile save karo</button>
        <div style="margin-top:12px"><button class="btn sm" id="wlPause" type="button">${d.status === "paused" ? "Resume" : "Pause"}</button> <button class="btn sm" id="wlArch" type="button">Archive</button></div>`;
      document.getElementById("wlSaveS").addEventListener("click", async () => {
        const ids = Array.from(document.querySelectorAll("#wlStrats input:checked")).map(i => i.value);
        if (!(await S2.confirm("Strategies badlein?", `${ids.length} strategies is LAB wallet mein rahengi.`, "Haan, save", false))) return;
        try { await S2.api("/api/v5/wallets/" + encodeURIComponent(id) + "/strategies", { method: "POST", body: { strategy_ids: ids } }); S2.toast("Save ho gaya."); rerender(); } catch (e) { S2.toast("Fail: " + e.message, "err"); }
      });
      document.getElementById("wlSaveP").addEventListener("click", async () => {
        const p = document.getElementById("wlProf").value;
        if (!(await S2.confirm("Exit profile badlein?", `${d.exit_profile} -> ${p}`, "Haan, save", false))) return;
        try { await S2.api("/api/v5/wallets/" + encodeURIComponent(id) + "/exit-profile", { method: "POST", body: { profile: p } }); S2.toast("Save ho gaya."); rerender(); } catch (e) { S2.toast("Fail: " + e.message, "err"); }
      });
      document.getElementById("wlPause").addEventListener("click", async () => {
        const to = d.status === "paused" ? "resume" : "pause";
        if (!(await S2.confirm(to + " wallet?", d.name, "Haan", to === "pause"))) return;
        try { await S2.api("/api/v5/wallets/" + encodeURIComponent(id) + "/" + to, { method: "POST", body: {} }); rerender(); } catch (e) { S2.toast("Fail: " + e.message, "err"); }
      });
      document.getElementById("wlArch").addEventListener("click", async () => {
        if (!(await S2.confirm("Archive wallet?", d.name + ": data rahega, par naye trade nahi aayenge.", "Haan, archive", true))) return;
        try { await S2.api("/api/v5/wallets/" + encodeURIComponent(id) + "/archive", { method: "POST", body: { confirm: true } }); selected = null; rerender(); } catch (e) { S2.toast("Fail: " + e.message, "err"); }
      });
    }
  }

  async function renderWallets(el, o) {
    o.actions.innerHTML = `<button class="btn sm" id="wlRefresh" type="button">${icon("refresh-cw")}Refresh</button>`;
    const [w, st, pr] = await Promise.all([S2.api("/api/v5/wallets", { timeout: 30000 }), S2.api("/api/v5/strategies", { timeout: 30000 }), S2.api("/api/v5/exit-profiles", { timeout: 20000 })]);
    if (o.stale()) return;
    const strategies = st.strategies;
    if (!selected && w.main.length) selected = w.main[0].id;
    el.innerHTML = `<div class="notice" style="margin-bottom:12px">${icon("info")}<div><strong>Paper trading only.</strong> MAIN = asli paper wallet, saare gates ke saath. LAB = experiment wallets (not trusted): alag paisa, MAIN se kabhi mix nahi hota, kabhi apne aap MAIN nahi banta.</div></div>
      <h2 class="rs-h">Kul wallets: ${w.count}</h2>
      <h3 class="rs-h">MAIN</h3><div class="ds-grid wl-grid">${w.main.map(card).join("")}</div>
      <h3 class="rs-h">LAB (experiment - not trusted)</h3><div class="ds-grid wl-grid">${w.lab.length ? w.lab.map(card).join("") : `<p class="t-hint">Abhi koi LAB wallet nahi.</p>`}</div>
      <div class="card"><div class="card-h"><h3>Naya LAB wallet</h3></div><div class="card-b wi-scope">
        <label>Naam <input class="inp" id="nwName" maxlength="32" placeholder="jaise test-4h"></label>
        <label>Starting balance (USD, paper, 10 se 10000) <input class="inp" id="nwBal" type="number" value="100" min="10" max="10000"></label>
        <label>Strategies (baad mein bhi badal sakte hain) <select class="inp" id="nwStr" multiple size="6">${strategies.map(x => `<option value="${esc(x.id)}">${esc(x.short)}  ${esc(String(x.name).slice(0, 44))}  [${esc(x.class || "")} ${esc(x.tf || "")}]</option>`).join("")}</select></label>
        <label>Exit profile <select class="inp" id="nwProf">${Object.keys(pr.profiles).map(p => `<option>${esc(p)}</option>`).join("")}</select></label>
        <button class="btn pri" id="nwCreate" type="button">${icon("play")}LAB wallet banao</button></div></div>
      <div id="wlDash"></div>`;
    const again = () => S2.route();
    document.getElementById("wlRefresh").addEventListener("click", again);
    el.querySelectorAll(".wl-card").forEach(b => b.addEventListener("click", () => { selected = b.dataset.w; again(); }));
    document.getElementById("nwCreate").addEventListener("click", async () => {
      const name = document.getElementById("nwName").value.trim(), bal = Number(document.getElementById("nwBal").value);
      const ids = Array.from(document.getElementById("nwStr").selectedOptions).map(x => x.value), prof = document.getElementById("nwProf").value;
      if (!(await S2.confirm("LAB wallet banayein?", `${name} - ${bal} USD (paper) - ${ids.length} strategies. Experiment hai, MAIN se alag.`, "Haan, banao", false))) return;
      try { const r = await S2.api("/api/v5/wallets", { method: "POST", body: { name, start_balance: bal, strategies: ids, exit_profile: prof } }); selected = r.wallet.id; S2.toast("LAB wallet ban gaya."); again(); }
      catch (e) { S2.toast("Fail: " + e.message, "err"); }
    });
    if (selected) { try { await dashboard(document.getElementById("wlDash"), selected, strategies, pr.profiles, again); } catch (e) { document.getElementById("wlDash").innerHTML = `<p class="t-hint">Dashboard nahi khula: ${esc(e.message)}</p>`; } }
  }

  // ------------------------------------------------------------ Limits
  async function renderLimits(el, o) {
    o.actions.innerHTML = "";
    const w = await S2.api("/api/v5/wallets", { timeout: 30000 });
    if (o.stale()) return;
    const all = w.main.concat(w.lab);
    let cur = null;
    try { cur = sessionStorage.getItem("limitsWallet"); } catch (e) { cur = null; }
    if (!cur || !all.some(x => x.id === cur)) cur = all[0].id;
    el.innerHTML = `<div class="notice" style="margin-bottom:12px">${icon("shield")}<div><strong>Hard limits code mein hain</strong>: yahan se unse bahar nahi ja sakte. MAIN mein Prompt 1 ke gates sirf <em>sakht</em> kiye ja sakte hain, dheele nahi. Badlav agle scan se lagta hai, khule trades nahi badalte. Har badlav change-log mein likha jata hai.</div></div>
      <label>Wallet <select class="inp" id="lmWallet">${all.map(x => `<option value="${esc(x.id)}" ${x.id === cur ? "selected" : ""}>${esc(x.name)} (${x.type})</option>`).join("")}</select></label>
      <div id="lmBody"></div>`;
    const load = async id => {
      try { sessionStorage.setItem("limitsWallet", id); } catch (e) { /* ignore */ }
      const d = await S2.api("/api/v5/wallets/" + encodeURIComponent(id) + "/limits", { timeout: 30000 });
      const body = document.getElementById("lmBody");
      const rowHtml = k => {
        const sp = d.spec[k], v = d.values[k];
        const rng = sp.locked ? "locked" : (sp.floor !== null && sp.floor !== undefined ? `${sp.floor} .. ${sp.ceiling} ${esc(sp.unit)}` : "");
        let input;
        if (sp.locked) input = `<span class="mono">${esc(JSON.stringify(v))}</span> <span class="badge">locked</span>`;
        else if (sp.kind === "bool") input = `<input type="checkbox" data-k="${k}" ${v ? "checked" : ""}>`;
        else if (sp.kind === "list") input = `<input class="inp" data-k="${k}" value="${esc((v || []).join(", "))}" placeholder="${esc((sp.options || []).join(", "))}">`;
        else input = `<input class="inp wi-n" data-k="${k}" type="number" value="${v}" step="any">`;
        return `<tr><td>${esc(sp.label)}<div class="t-hint">${esc(sp.help)}</div></td><td>${input}</td><td class="t-hint">${rng}</td><td class="mono">${esc(Array.isArray(sp.default) ? sp.default.join(", ") : String(sp.default))}</td></tr>`;
      };
      body.innerHTML = `<div class="card"><div class="card-b"><table class="tbl"><thead><tr><th>Limit</th><th>Abhi</th><th>Hard range</th><th>Safe default</th></tr></thead><tbody>${Object.keys(d.spec).map(rowHtml).join("")}</tbody></table>
        <p><button class="btn pri" id="lmSave" type="button">Badlav dekhein aur save karein</button> <button class="btn" id="lmReset" type="button">Safe defaults par wapas</button></p></div></div>`;
      const read = (k, sp) => {
        const e = body.querySelector(`[data-k="${k}"]`);
        if (!e) return undefined;
        if (sp.kind === "bool") return e.checked;
        if (sp.kind === "list") return e.value.split(",").map(x => x.trim()).filter(Boolean);
        return Number(e.value);
      };
      document.getElementById("lmSave").addEventListener("click", async () => {
        const changes = {}, lines = [];
        Object.keys(d.spec).forEach(k => {
          const sp = d.spec[k]; if (sp.locked) return;
          const nv = read(k, sp);
          if (JSON.stringify(nv) !== JSON.stringify(d.values[k])) { changes[k] = nv; lines.push(`${sp.label}: ${JSON.stringify(d.values[k])} -> ${JSON.stringify(nv)}`); }
        });
        if (!lines.length) { S2.toast("Kuch badla nahi."); return; }
        if (!(await S2.confirm("Ye limits badlein?", lines.join(" | "), "Haan, badlo", true))) return;
        try { await S2.api("/api/v5/wallets/" + encodeURIComponent(id) + "/limits", { method: "POST", body: { changes, confirm: true } }); S2.toast("Save ho gaya. Agle scan se lagega."); load(id); }
        catch (e) { S2.toast("Fail: " + e.message, "err"); }
      });
      document.getElementById("lmReset").addEventListener("click", async () => {
        if (!(await S2.confirm("Safe defaults par wapas?", "Is wallet ke saare limits default par aa jayenge.", "Haan, reset", true))) return;
        try { await S2.api("/api/v5/wallets/" + encodeURIComponent(id) + "/limits/reset", { method: "POST", body: { confirm: true } }); S2.toast("Reset ho gaya."); load(id); }
        catch (e) { S2.toast("Fail: " + e.message, "err"); }
      });
    };
    document.getElementById("lmWallet").addEventListener("change", e => load(e.target.value));
    await load(cur);
  }

  S2.pages.wallets = { title: "Wallets", crumb: "MAIN aur LAB wallets", render: renderWallets };
  S2.pages.limits = { title: "Limits", crumb: "Hard floors aur ceilings", render: renderLimits };
})();
