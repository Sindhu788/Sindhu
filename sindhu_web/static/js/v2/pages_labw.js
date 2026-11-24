/* Web LAB wallets (owner only, PAPER ONLY). Wallets page = three groups: MAIN (the real paper wallet, unchanged), the research groups LAB-1..LAB-5
   (auto, from a frozen backtest snapshot) and custom LAB wallets the owner made. LAB detail page (#/labwallet?id=...) for both LAB kinds.
   API: /api/v5/lab/* (sindhu_web/api/lab_web.py). Every write asks for confirmation first; MAIN is never a target. */
(function () {
  "use strict";
  const S2 = window.S2, esc = S2.esc, icon = S2.icon, F = S2.fmt;
  const z = v => (v === null || v === undefined || isNaN(v) ? v : (Math.abs(Number(v)) < 0.005 ? 0 : Number(v)));   // no "-$0.00"
  const usd = v => F.money(z(v), 2), sUsd = v => F.signedMoney(z(v));
  const cls = v => (v >= 0.005 ? "up" : v <= -0.005 ? "down" : "");
  const when = v => (v ? S2.tz.time(v) : "--");
  const CHIP = { Active: "chip-ok", Paused: "chip-warn", Empty: "chip-unknown", Archived: "chip-unknown" };
  const chip = t => `<span class="badge chip ${CHIP[t] || "chip-unknown"}">${esc(t || "--")}</span>`;
  const VERD = v => S2.badge(String(v || "").toUpperCase() === "FAILED" || String(v || "").toUpperCase() === "FAIL" ? "FAILED" : "INSUFFICIENT", String(v || "INCONCLUSIVE").toUpperCase() === "FAIL" ? "FAILED" : (v || "INCONCLUSIVE"));
  const DISC = d => `<div class="notice warn lw-disc" role="note">${icon("flask-conical")}<div><strong>${esc(d.disclaimer_hi)}</strong><div class="t-hint">${esc(d.disclaimer_en)}</div></div></div>`;
  let flash = null;           // one-shot success message shown after a create / action (survives the re-render)

  // ------------------------------------------------------------------ cards
  function labCard(c) {
    const href = "#/labwallet?id=" + encodeURIComponent(c.id);
    return `<a class="card wl-card lab lw-card" href="${href}" data-lw="${esc(c.id)}">
      <div class="card-h"><h3>${esc(c.name)}</h3>${chip(c.status_chip)}</div>
      <div class="card-b"><div class="t-hint">${esc(c.rule)}</div>
        <div class="wl-eq">${usd(c.equity)}</div>
        <div class="${cls(c.pnl)}">${sUsd(c.pnl)} <span class="t-hint">(${F.signedPct(Math.abs(c.pnl_pct) < 0.005 ? 0 : c.pnl_pct, 2)}, fees ke baad)</span></div>
        <div class="t-hint">${c.members} strategies &middot; ${c.open_positions} khule &middot; ${c.closed_trades} band</div>
        <div class="t-hint">Aakhri activity: ${esc(when(c.last_activity))}</div></div></a>`;
  }

  function mainCard(m) {
    return `<div class="card wl-card main lw-main"><div class="card-h"><h3>MAIN_WALLET</h3><span class="badge live">MAIN</span></div>
      <div class="card-b"><div class="wl-eq">${usd(m.equity)}</div><div class="${cls(m.pnl)}">${sUsd(m.pnl)}</div>
      <div class="t-hint">${m.open_positions} khule &middot; ${m.closed_trades} band &middot; state <span class="mono">${esc(m.state || "--")}</span></div></div></div>`;
  }

  // ------------------------------------------------------------------ strategy picker (searchable checklist)
  function picker(box, list) {
    const chosen = new Set();
    box.innerHTML = `<div class="lw-pick-bar"><input class="input" id="lwSearch" type="search" placeholder="Strategy dhoondo (naam, ST no., verdict)" aria-label="Strategy dhoondo">
        <button class="btn sm" type="button" id="lwAll">Sab chuno</button><button class="btn sm" type="button" id="lwNone">Clear</button>
        <span class="t-hint" id="lwCount" aria-live="polite">0 chuni</span></div>
      <div class="lw-pick" id="lwList" role="group" aria-label="Strategies">${list.map(s => `<label class="lw-opt" data-q="${esc((s.short + " " + s.name + " " + s.verdict + " " + (s.timeframe || "")).toLowerCase())}">
        <input type="checkbox" value="${esc(s.id)}"><span class="lw-opt-main"><strong>${esc(s.short || "")}</strong> ${esc(String(s.name).slice(0, 60))}
        <span class="lw-opt-meta">${VERD(s.verdict)} <span class="t-hint">win ${s.backtest_win_pct === null || s.backtest_win_pct === undefined ? "--" : F.pct(s.backtest_win_pct, 1)} &middot; ${s.backtest_trades === null || s.backtest_trades === undefined ? "--" : s.backtest_trades} backtest trades &middot; ${esc(s.timeframe || "")}${/live/.test(s.signal) ? "" : " &middot; live signal nahi"}</span></span></span></label>`).join("")}</div>`;
    const count = () => { document.getElementById("lwCount").textContent = chosen.size + " chuni"; };
    box.querySelectorAll(".lw-opt input").forEach(i => i.addEventListener("change", () => { if (i.checked) chosen.add(i.value); else chosen.delete(i.value); count(); }));
    document.getElementById("lwSearch").addEventListener("input", e => {
      const q = e.target.value.trim().toLowerCase();
      box.querySelectorAll(".lw-opt").forEach(l => { l.hidden = q && l.dataset.q.indexOf(q) < 0; });
    });
    const setAll = on => { box.querySelectorAll(".lw-opt").forEach(l => { if (l.hidden) return; const i = l.querySelector("input"); i.checked = on; if (on) chosen.add(i.value); else chosen.delete(i.value); }); count(); };
    document.getElementById("lwAll").addEventListener("click", () => setAll(true));
    document.getElementById("lwNone").addEventListener("click", () => { box.querySelectorAll(".lw-opt input").forEach(i => { i.checked = false; }); chosen.clear(); count(); });
    return () => Array.from(chosen);
  }

  // client-side checks: same rules as the server (paper_trading/lab_web.py validate_create)
  function check(v, taken) {
    if (v.name.length < 3 || v.name.length > 40) return ["name", "Naam 3 se 40 characters ka ho.", "Name must be 3-40 characters."];
    if (!/^[A-Za-z0-9][A-Za-z0-9_-]{2,39}$/.test(v.name)) return ["name", "Naam mein sirf letters, numbers, - aur _ (space nahi).", "Letters, numbers, dash and underscore only (no spaces)."];
    if (/^(MAIN|MAIN_WALLET|MAIN-WALLET|LAB-[1-5])$/i.test(v.name)) return ["name", "Ye naam reserved hai (MAIN / LAB-1..5).", "This name is reserved."];
    if (taken.indexOf(v.name.toLowerCase()) >= 0) return ["name", "Is naam ka LAB wallet pehle se hai.", "A LAB wallet with this name already exists."];
    if (!isFinite(v.bal) || v.bal < 10 || v.bal > 10000) return ["start_balance", "Starting balance 10 se 10000 USD (paper) ke beech ho.", "Starting balance must be 10-10000 USD."];
    if (!v.ids.length) return ["strategies", "Kam se kam 1 strategy chuno.", "Pick at least 1 strategy."];
    return null;
  }

  function showErr(field, hi, en) {
    document.querySelectorAll("#lwForm [data-err]").forEach(e => { e.textContent = ""; });
    document.querySelectorAll("#lwForm [aria-invalid]").forEach(e => e.removeAttribute("aria-invalid"));
    const box = document.getElementById("lwFormErr");
    if (!field) { box.hidden = true; return; }
    const slot = document.querySelector(`#lwForm [data-err="${field}"]`) || document.querySelector('#lwForm [data-err="name"]');
    slot.textContent = hi + " / " + en;
    const inp = { name: "lwName", start_balance: "lwBal", strategies: "lwSearch", exit_profile: "lwProf" }[field];
    if (inp && document.getElementById(inp)) { document.getElementById(inp).setAttribute("aria-invalid", "true"); document.getElementById(inp).focus(); }
    box.hidden = false;
    box.innerHTML = `${icon("circle-x")}<div><strong>LAB wallet nahi bana.</strong> ${esc(hi)}<div class="t-hint">${esc(en)}</div></div>`;
  }

  async function renderWallets(el, o) {
    o.actions.innerHTML = `<button class="btn sm" id="wlRefresh" type="button">${icon("refresh-cw")}Refresh</button>`;
    const [ov, st, pr] = await Promise.all([S2.api("/api/v5/lab/overview", { timeout: 30000 }), S2.api("/api/v5/lab/strategies", { timeout: 30000 }),
      S2.api("/api/v5/exit-profiles", { timeout: 20000 })]);
    if (o.stale()) return;
    el.classList.add("lw-page");
    const m = ov.main, c = ov.counts;
    const full = c.custom >= ov.max_custom;
    el.innerHTML = `<div class="notice" style="margin-bottom:12px">${icon("info")}<div><strong>Paper trading only.</strong> MAIN = asli paper wallet, saare gates ke saath. LAB = experiment (bharosa nahi): alag paisa, MAIN se kabhi mix nahi hota, kabhi apne aap MAIN nahi banta.</div></div>
      ${flash ? `<div class="notice lw-ok" role="status" id="lwFlash">${icon("circle-check")}<div>${esc(flash)}</div></div>` : ""}
      <h2 class="rs-h" id="lwTotal">Kul wallets: ${ov.count} <span class="t-hint">(${c.main} MAIN &middot; ${c.auto} research groups &middot; ${c.custom} custom${c.custom_archived ? ` &middot; ${c.custom_archived} archived (chhupe)` : ""})</span></h2>

      <section aria-labelledby="lwMainH"><h3 class="rs-h" id="lwMainH">MAIN (asli paper wallet)</h3>
        <div class="wl-grid">${mainCard(m)}</div>
        ${m.explain_hi ? `<div class="notice lw-explain">${icon("circle-help")}<div><strong>NO_ELIGIBLE_STRATEGY ka matlab:</strong> ${esc(m.explain_hi)}<div class="t-hint">${esc(m.explain_en)}</div></div></div>` : ""}
        <details class="lw-maindash"><summary>MAIN ka poora dashboard kholo</summary><div id="wlDash">${S2.skeleton(3)}</div></details></section>

      <section aria-labelledby="lwAutoH"><h3 class="rs-h" id="lwAutoH">Research groups (auto) &mdash; LAB-1 to LAB-5</h3>
        <p class="t-hint">Har group ek purane backtest snapshot (${esc(ov.snapshot_id || "--")}) se bana hai: jis strategy ka backtest win ratio jis range mein tha, woh us group mein. ${esc(ov.research_note)}</p>
        <div class="wl-grid" id="lwAuto">${ov.auto.length ? ov.auto.map(labCard).join("") : `<p class="t-hint">Abhi research groups ka snapshot nahi bana.</p>`}</div></section>

      <section aria-labelledby="lwCustH"><h3 class="rs-h" id="lwCustH">Custom LAB (aapke banaye)</h3>
        <div class="wl-grid" id="lwCustom">${ov.custom.length ? ov.custom.map(labCard).join("") : `<p class="t-hint">Abhi koi custom LAB wallet nahi. Neeche form se banao.</p>`}</div>
        <div class="card" id="lwForm"><div class="card-h"><h3>Naya LAB wallet</h3><span class="t-hint">${c.custom} / ${ov.max_custom}</span></div><div class="card-b lw-form">
          ${DISC(ov)}
          ${full ? `<p class="notice warn">${icon("triangle-alert")}<span>Zyada se zyada ${ov.max_custom} custom LAB wallets. Naya banane se pehle ek archive karo.</span></p>` : ""}
          <div class="notice err" id="lwFormErr" role="alert" hidden></div>
          <label class="field">Naam <span class="t-hint">3-40: letters, numbers, - _ (space nahi)</span>
            <input class="input" id="lwName" maxlength="40" autocomplete="off" autocapitalize="none" spellcheck="false" placeholder="jaise test-4h" aria-describedby="lwNameErr"><span class="lw-err" id="lwNameErr" data-err="name"></span></label>
          <label class="field">Starting balance (USD, paper, 10 se 10000)
            <input class="input" id="lwBal" type="number" inputmode="decimal" value="100" min="10" max="10000" step="any" aria-describedby="lwBalErr"><span class="lw-err" id="lwBalErr" data-err="start_balance"></span></label>
          <div class="field"><span>Strategies <span class="t-hint">(sirf LAB ke liye: inme se koi bhi test pass nahi; baad mein bhi badal sakte ho)</span></span>
            <div id="lwPicker"></div><span class="lw-err" data-err="strategies"></span></div>
          <label class="field">Exit profile <select class="select" id="lwProf">${Object.keys(pr.profiles).map(p => `<option>${esc(p)}</option>`).join("")}</select><span class="lw-err" data-err="exit_profile"></span></label>
          <div><button class="btn primary" id="lwCreate" type="button" ${full ? "disabled" : ""}>${icon("play")}LAB wallet banao</button></div>
        </div></div></section>`;
    const fl = document.getElementById("lwFlash"); if (fl) { flash = null; setTimeout(() => fl && fl.remove(), 12000); }
    document.getElementById("wlRefresh").addEventListener("click", () => S2.route());
    const chosen = picker(document.getElementById("lwPicker"), st.strategies);
    const md = el.querySelector(".lw-maindash");
    md.addEventListener("toggle", async () => {
      if (!md.open || md.dataset.loaded) return; md.dataset.loaded = "1";
      try { await S2._mainDashboard(document.getElementById("wlDash"), "MAIN_WALLET", [], {}, () => S2.route()); }
      catch (e) { document.getElementById("wlDash").innerHTML = S2.errorBlock(e); }
    });
    const taken = ov.custom.map(x => String(x.name).toLowerCase());
    document.getElementById("lwCreate").addEventListener("click", async () => {
      const v = { name: document.getElementById("lwName").value.trim(), bal: Number(document.getElementById("lwBal").value), ids: chosen(), prof: document.getElementById("lwProf").value };
      const bad = check(v, taken);
      if (bad) { showErr(bad[0], bad[1], bad[2]); return; }
      showErr(null);
      if (!(await S2.confirm("LAB wallet banayein?", `${v.name}: ${v.bal} USD (paper), ${v.ids.length} strategies. Experiment hai; MAIN par koi asar nahi.`, "Haan, banao", false))) return;
      const btn = document.getElementById("lwCreate"); btn.disabled = true;
      try {
        const r = await S2.api("/api/v5/lab/wallets", { method: "POST", body: { name: v.name, start_balance: v.bal, strategies: v.ids, exit_profile: v.prof }, timeout: 30000 });
        flash = `LAB wallet "${r.wallet.name}" ban gaya (${r.wallet.id}). ${r.message_en}`;
        S2.toast("LAB wallet ban gaya.");
        S2.route();
      } catch (e) {
        btn.disabled = false;
        const d = e.data || {};
        if (d.field) showErr(d.field, d.hi || e.message, d.en || "");
        else showErr("name", "Server ne mana kiya: " + e.message, e.status === 429 ? "Too many changes; wait 10 minutes." : "The server refused the request.");
      }
    });
  }

  // ------------------------------------------------------------------ charts (SVG, hover/tap tooltip, range zoom)
  function chart(box, pts, key, opts) {
    const W = 720, H = 220, P = 36;
    let range = "all";
    const draw = () => {
      let data = pts;
      if (range !== "all" && pts.length) {
        const last = S2.tz.toDate(pts[pts.length - 1].t), days = range === "7d" ? 7 : 30;
        data = pts.filter(p => { const d = S2.tz.toDate(p.t); return d && last && (last - d) <= days * 86400000; });
      }
      const btns = `<div class="lw-range" role="group" aria-label="Zoom">${["7d", "30d", "all"].map(r => `<button class="btn sm ${r === range ? "on" : ""}" type="button" data-r="${r}" aria-pressed="${r === range}">${r === "all" ? "Sab" : r}</button>`).join("")}</div>`;
      if (data.length < 2) { box.innerHTML = btns + `<p class="t-hint">${esc(opts.empty)}</p>`; bind(); return; }
      const t0 = S2.tz.toDate(data[0].t).getTime(), t1 = S2.tz.toDate(data[data.length - 1].t).getTime();
      const extra = (opts.extra || []).map(x => ({ cls: x.cls, label: x.label, pts: (x.pts || []).filter(p => { const t = S2.tz.toDate(p.t); return t && t.getTime() >= t0 && t.getTime() <= t1; }) }));
      const shown = extra.filter(x => x.pts.length > 1);
      const ys = data.map(p => Number(p[key])).concat(...shown.map(x => x.pts.map(p => Number(p.equity)))), y0 = Math.min.apply(null, ys.concat(opts.zero ? [0] : [])), y1 = Math.max.apply(null, ys.concat(opts.zero ? [0] : []));
      const XT = t => P + (W - 2 * P) * ((S2.tz.toDate(t).getTime() - t0) / ((t1 - t0) || 1));
      const X = i => XT(data[i].t), Y = v => H - P - (H - 2 * P) * (v - y0) / ((y1 - y0) || 1);
      const ax = v => (y1 - y0 < 0.05 ? Number(v).toFixed(4) : opts.fmt(v));                // tiny ranges: show enough decimals
      const path = data.map((p, i) => (i ? "L" : "M") + X(i).toFixed(1) + " " + Y(Number(p[key])).toFixed(1)).join(" ");
      const xpaths = shown.map(x => `<path d="${x.pts.map((p, i) => (i ? "L" : "M") + XT(p.t).toFixed(1) + " " + Y(Number(p.equity)).toFixed(1)).join(" ")}" class="${x.cls}"/>`).join("");
      const legend = shown.length ? `<p class="t-hint lw-legend"><span class="wi-key after"></span>Wallet ${shown.map(x => `<span class="wi-key ${x.cls}"></span>${esc(x.label)}`).join(" ")}</p>` : "";
      box.innerHTML = btns + `<div class="lw-chart"><svg viewBox="0 0 ${W} ${H}" class="wi-chart" role="img" aria-label="${esc(opts.label)}">
        ${xpaths}<path d="${path}" class="${opts.cls}"/><line class="zero lw-cross" x1="0" x2="0" y1="${P / 2}" y2="${H - P}" visibility="hidden"/>
        <text x="4" y="14" class="lbl">${esc(ax(y1))}</text><text x="4" y="${H - P + 4}" class="lbl">${esc(ax(y0))}</text>
        <text x="${P}" y="${H - 8}" class="lbl">${esc(S2.tz.pktDay(data[0].t))}</text><text x="${W - P}" y="${H - 8}" class="lbl" text-anchor="end">${esc(S2.tz.pktDay(data[data.length - 1].t))}</text></svg>
        <div class="lw-tip" hidden></div></div>${legend}`;
      const svg = box.querySelector("svg"), tip = box.querySelector(".lw-tip"), cross = box.querySelector(".lw-cross");
      const move = ev => {
        const r = svg.getBoundingClientRect(), x = (ev.clientX - r.left) / r.width * W;
        const i = Math.max(0, Math.min(data.length - 1, Math.round((x - P) / (W - 2 * P) * (data.length - 1))));
        cross.setAttribute("x1", X(i)); cross.setAttribute("x2", X(i)); cross.setAttribute("visibility", "visible");
        tip.hidden = false; tip.textContent = `${S2.tz.time(data[i].t)}: ${opts.fmt(Number(data[i][key]))}`;
      };
      svg.addEventListener("pointermove", move); svg.addEventListener("pointerdown", move);
      svg.addEventListener("pointerleave", () => { tip.hidden = true; cross.setAttribute("visibility", "hidden"); });
      bind();
    };
    const bind = () => box.querySelectorAll("[data-r]").forEach(b => b.addEventListener("click", () => { range = b.dataset.r; draw(); }));
    draw();
  }

  // ------------------------------------------------------------------ tables
  function table(cols, rows, empty, opts) {
    opts = opts || {};
    if (!rows.length) return `<p class="t-hint">${esc(empty)}</p>`;
    const th = c => {
      const sortable = opts.sort && c.sort;
      const as = sortable && opts.sort.key === c.sort ? (opts.sort.dir === "asc" ? "ascending" : "descending") : "none";
      return `<th class="${c.num ? "num" : ""} ${sortable ? "sortable" : ""}" ${sortable ? `data-sort="${c.sort}" aria-sort="${as}" tabindex="0"` : ""}>${esc(c.h)}${sortable ? `<span class="sort">${as === "ascending" ? "▲" : as === "descending" ? "▼" : "↕"}</span>` : ""}</th>`;
    };
    return `<div class="tbl-wrap lw-tw"><table class="tbl dense"><thead><tr>${cols.map(th).join("")}</tr></thead><tbody>${rows.map(r => `<tr>${cols.map(c => {
      const v = c.f ? c.f(r) : esc(r[c.k] === null || r[c.k] === undefined ? "--" : r[c.k]);
      return `<td class="${c.num ? "num" : ""} ${c.wrap ? "wrap" : ""} ${c.cls ? c.cls(r) : ""}">${v}</td>`;
    }).join("")}</tr>`).join("")}</tbody></table></div>`;
  }

  async function renderDetail(el, o) {
    const id = o.q.id || "";
    if (!id) { el.innerHTML = '<p class="t-hint">Koi LAB wallet chuna nahi gaya. <a href="#/wallets">Wallets</a> page se ek chuno.</p>'; return; }
    o.actions.innerHTML = `<a class="btn sm" href="#/wallets">${icon("chevron-left")}Wallets</a> <button class="btn sm" id="lwRef" type="button">${icon("refresh-cw")}Refresh</button>`;
    const [d, wn] = await Promise.all([S2.api("/api/v5/lab/wallets/" + encodeURIComponent(id), { timeout: 30000 }),
      S2.api("/api/v5/lab/wallets/" + encodeURIComponent(id) + "/why-not?days=7", { timeout: 30000 })]);
    if (o.stale()) return;
    el.classList.add("lw-page");
    document.title = d.name + " - SINDHU";
    const h1 = document.querySelector(".page-h h1"); if (h1) h1.textContent = d.name;
    const s = d.stats, auto = d.kind === "auto";
    const stat = (k, v, sub, c) => `<div class="card span-3"><div class="stat"><span class="k">${esc(k)}</span><span class="v ${c || ""}">${v}</span><span class="d">${sub || ""}</span></div></div>`;
    el.innerHTML = `${DISC(d)}
      ${flash ? `<div class="notice lw-ok" role="status" id="lwFlash">${icon("circle-check")}<div>${esc(flash)}</div></div>` : ""}
      <div class="card lw-head"><div class="card-b"><div class="lw-headrow"><span class="badge chip-warn">${auto ? "Research group (auto)" : "Custom LAB"}</span> ${chip(d.status_chip)}
          <span class="t-hint">Rule: ${esc(d.rule)}</span>${d.snapshot_id ? `<span class="t-hint mono">Snapshot ${esc(d.snapshot_id)}</span>` : ""}<span class="t-hint">Bana: ${esc(when(d.created_at))}</span>
          <span class="t-hint">Aakhri activity: ${esc(when(d.last_activity))}</span></div>
        ${d.paused_why ? `<div class="notice warn">${icon("pause")}<div>Wallet ruka hua: ${esc(d.paused_why)}. Naye trades nahi khulte; khule trades normal band hote hain.</div></div>` : ""}
        <div class="lw-acts"><button class="btn sm" id="lwPause" type="button">${icon(d.status === "paused" ? "play" : "pause")}${d.status === "paused" ? "Wallet resume karo" : "Wallet pause karo"}</button>
          ${auto ? "" : `<button class="btn sm danger" id="lwArch" type="button">${icon("x")}Archive (soft)</button>`}</div></div></div>
      <div class="ds-grid lw-stats">
        ${stat("Start cash", usd(d.start_cash), "paper")}
        ${stat("Equity", usd(d.equity), d.open_positions + " khule trades")}
        ${stat("P&L (fees ke baad)", sUsd(d.pnl), F.signedPct(d.pnl_pct, 2), cls(d.pnl))}
        ${stat("Win %", s.win_pct === null || s.win_pct === undefined ? "--" : F.pct(s.win_pct, 1), s.closed_trades + " band trades")}
        ${stat("Max drawdown", F.pct(d.max_drawdown_pct, 2), "peak se")}
        ${stat("Profit factor", s.profit_factor === null || s.profit_factor === undefined ? "--" : F.num(s.profit_factor, 2), "jeet / haar")}
        ${stat("Fee drag", usd(s.fees), `gross ${sUsd(s.gross_pnl)} &rarr; net ${sUsd(s.net_pnl)}`)}
        ${stat("Members", String(d.members.length), "strategies")}
      </div>
      <div class="card"><div class="card-h"><h3>Equity curve</h3><span class="t-hint">${auto ? "har ghante ka snapshot" : "har band trade ke baad"}</span></div><div class="card-b" id="lwEq"></div></div>
      <div class="card"><div class="card-h"><h3>Drawdown</h3><span class="t-hint">peak se kitna neeche (%)</span></div><div class="card-b" id="lwDd"></div></div>
      <div class="card"><div class="card-h"><h3>Strategies (members)</h3></div><div class="card-b flush" id="lwMem"></div></div>
      <div class="card"><div class="card-h"><h3>Khule trades</h3></div><div class="card-b flush">${table([
        { h: "Entry time", f: r => esc(when(r.opened_at)) }, { h: "Coin", k: "symbol" }, { h: "Side", k: "side" }, { h: "Entry", num: 1, f: r => F.price(r.entry_price) },
        { h: "Size", num: 1, f: r => usd(r.notional) }, { h: "Stop", num: 1, f: r => F.price(r.stop_loss) }, { h: "Target", num: 1, f: r => F.price(r.take_profit) },
        { h: "Abhi P&L", num: 1, f: r => (r.unrealized_pnl === null || r.unrealized_pnl === undefined ? `<span class="t-hint">price nahi</span>` : sUsd(r.unrealized_pnl)), cls: r => cls(r.unrealized_pnl) },
        { h: "Strategy", f: r => `<span class="mono">${esc(r.strategy_id)}</span>` }], d.open, "Koi khula trade nahi.")}</div></div>
      <div class="card"><div class="card-h"><h3>Band trades</h3><a class="btn sm" href="/api/v5/lab/wallets/${encodeURIComponent(id)}/trades.csv" download>${icon("download")}CSV</a></div><div class="card-b flush" id="lwTr"></div></div>
      <div class="card"><div class="card-h"><h3>Trade kyun nahi liya (pichle 7 din)</h3><span class="t-hint">${wn.total} baar</span></div><div class="card-b flush">${table([
        { h: "Wajah", f: r => `<span class="mono">${esc(r.code)}</span>` }, { h: "Kitni baar", num: 1, k: "count" },
        { h: "Matlab", wrap: 1, f: r => `${esc(r.hi)}<div class="t-hint">${esc(r.en)}</div>` }, { h: "Aakhri baar", f: r => esc(when(r.last_at)) }],
        wn.items, "Pichle 7 din mein koi signal nahi chhoda gaya (ya is wallet tak koi signal pahuncha hi nahi).")}
        <details class="lw-why"><summary>Saari wajahon ka matlab</summary><ul>${Object.keys(wn.explain).map(k => `<li><span class="mono">${esc(k)}</span>: ${esc(wn.explain[k].hi)}</li>`).join("")}</ul><p class="t-hint">${esc(wn.note)}</p></details></div></div>`;
    const fl = document.getElementById("lwFlash"); if (fl) { flash = null; setTimeout(() => fl && fl.remove(), 12000); }
    document.getElementById("lwRef").addEventListener("click", () => S2.route());
    const eqOpts = { cls: "after", label: "Equity curve", fmt: v => usd(v), empty: "Abhi curve ke liye kaafi data nahi.", extra: [] };
    chart(document.getElementById("lwEq"), d.equity_curve, "equity", eqOpts);
    if (d.equity_curve.length > 1 && d.start_cash) {           // GGM T8: BTC buy-and-hold + monthly DCA with the same start cash
      S2.api(`/api/v6/ggm/benchmarks?start=${encodeURIComponent(d.equity_curve[0].t)}&start_cap=${d.start_cash}`, { timeout: 20000 }).then(b => {
        if (!b || !b.available || o.stale()) return;
        eqOpts.extra = [{ cls: "before", label: "BTC buy-and-hold", pts: b.bh }, { cls: "ggm-dca", label: "BTC monthly DCA", pts: b.dca }];
        chart(document.getElementById("lwEq"), d.equity_curve, "equity", eqOpts);
      }).catch(() => { /* benchmark is optional */ });
    }
    chart(document.getElementById("lwDd"), d.drawdown_curve, "dd_pct", { cls: "before", zero: true, label: "Drawdown", fmt: v => F.pct(v, 2), empty: "Abhi drawdown nahi." });

    const ST = { active: "chip-ok", manual: "chip-warn", decay: "chip-bad" };
    document.getElementById("lwMem").innerHTML = table([
      { h: "Strategy", wrap: 1, f: r => `${esc(r.name)}<div class="t-hint mono">${esc(r.strategy_id)}</div>` }, { h: "Verdict", f: r => VERD(r.verdict) },
      { h: "Backtest win", num: 1, f: r => (r.backtest_win_pct === null || r.backtest_win_pct === undefined ? "--" : F.pct(r.backtest_win_pct, 1)) },
      { h: "Backtest trades", num: 1, f: r => (r.backtest_trades === null || r.backtest_trades === undefined ? "--" : String(r.backtest_trades)) },
      { h: "Paper trades", num: 1, k: "paper_trades" }, { h: "Paper P&L", num: 1, f: r => sUsd(r.paper_pnl), cls: r => cls(r.paper_pnl) },
      { h: "Status", wrap: 1, f: r => `<span class="badge chip ${ST[r.status]}">${esc(r.status_text)}</span>${r.status_reason ? `<div class="t-hint">${esc(r.status_reason)}</div>` : ""}${/live/.test(r.signal) ? "" : `<div class="t-hint">${esc(r.signal)}</div>`}` },
      { h: "", f: r => `<button class="btn sm" type="button" data-sp="${esc(r.strategy_id)}" data-to="${r.status === "active" ? "pause" : "resume"}">${icon(r.status === "active" ? "pause" : "play")}${r.status === "active" ? "Pause" : "Resume"}</button>` }],
      d.members, "Is wallet mein koi strategy nahi.");
    document.querySelectorAll("[data-sp]").forEach(b => b.addEventListener("click", async () => {
      const sid = b.dataset.sp, to = b.dataset.to, row = d.members.find(x => x.strategy_id === sid) || {};
      const decay = to === "resume" && row.status === "decay";
      const text = to === "pause" ? `${row.name}: is wallet mein iske naye trades band. Khule trades normal band honge.`
        : decay ? `Decay monitor ne isko roka tha: ${row.status_reason}. Resume karne se ye decay pause SAARE LAB wallets ke liye hat jayega. Pakka?`
        : `${row.name}: is wallet mein phir se naye trades le sakti hai.`;
      if (!(await S2.confirm(to === "pause" ? "Strategy pause karein?" : "Strategy resume karein?", text, to === "pause" ? "Haan, pause" : "Haan, resume", decay))) return;
      try {
        await S2.api(`/api/v5/lab/wallets/${encodeURIComponent(id)}/strategies/${encodeURIComponent(sid)}/${to}`, { method: "POST", body: { confirm: true, confirm_decay: decay } });
        flash = `${row.name}: ${to === "pause" ? "pause" : "resume"} ho gaya. Record aur Telegram mein likha.`; S2.route();
      } catch (e) { S2.toast("Nahi hua: " + e.message, "err"); }
    }));
    document.getElementById("lwPause").addEventListener("click", async () => {
      const to = d.status === "paused" ? "resume" : "pause";
      if (!(await S2.confirm(to === "pause" ? "Poora wallet pause karein?" : "Wallet resume karein?", `${d.name}: ${to === "pause" ? "naye trades band; khule trades normal band honge." : "naye trades phir se."} MAIN par koi asar nahi.`, "Haan", to === "pause"))) return;
      try { await S2.api(`/api/v5/lab/wallets/${encodeURIComponent(id)}/${to}`, { method: "POST", body: { confirm: true } }); flash = `${d.name}: ${to} ho gaya.`; S2.route(); }
      catch (e) { S2.toast("Nahi hua: " + e.message, "err"); }
    });
    const arch = document.getElementById("lwArch");
    if (arch) arch.addEventListener("click", async () => {
      if (!(await S2.confirm("Wallet archive karein?", `${d.name}: list se chhup jayega, naye trades nahi. Trade history kabhi delete nahi hoti. Khule trades ho to pehle unke band hone ka intezar.`, "Haan, archive", true))) return;
      try { await S2.api(`/api/v5/lab/wallets/${encodeURIComponent(id)}/archive`, { method: "POST", body: { confirm: true } }); flash = `${d.name} archive ho gaya (history rakhi gayi).`; location.hash = "#/wallets"; }
      catch (e) { S2.toast("Nahi hua: " + e.message, "err"); }
    });

    // closed trades: paged + sortable (server side)
    const tst = { page: 1, size: 25, key: "closed_at", dir: "desc" };
    const loadTrades = async () => {
      const box = document.getElementById("lwTr"); if (!box) return;
      const t = await S2.api(`/api/v5/lab/wallets/${encodeURIComponent(id)}/trades?page=${tst.page}&size=${tst.size}&sort=${tst.key}&dir=${tst.dir}`, { timeout: 30000 });
      box.innerHTML = table([
        { h: "Entry", sort: "opened_at", f: r => esc(when(r.opened_at)) }, { h: "Exit", sort: "closed_at", f: r => esc(when(r.closed_at)) },
        { h: "Coin", sort: "symbol", k: "symbol" }, { h: "Strategy", sort: "strategy_id", f: r => `<span class="mono">${esc(r.strategy_id)}</span>` },
        { h: "P&L", sort: "pnl", num: 1, f: r => sUsd(r.pnl), cls: r => cls(r.pnl) }, { h: "Fees", sort: "fees", num: 1, f: r => usd(r.fees) },
        { h: "Kyun band", k: "close_reason" }, { h: "", f: r => `<a class="btn sm" href="#/tradereplay?id=${encodeURIComponent(r.id)}">Replay</a>` }], t.items, "Abhi koi band trade nahi.", { sort: { key: tst.key, dir: tst.dir } }) +
        `<div class="tbl-foot"><span class="grow">${t.total} band trades &middot; page ${t.page}</span>
          <button class="btn sm" type="button" id="lwPrev" ${t.page <= 1 ? "disabled" : ""}>${icon("chevron-left")}Pichla</button>
          <button class="btn sm" type="button" id="lwNext" ${t.has_more ? "" : "disabled"}>Agla${icon("chevron-right")}</button></div>`;
      box.querySelectorAll("th[data-sort]").forEach(th => {
        const go = () => { const k = th.dataset.sort; tst.dir = tst.key === k && tst.dir === "desc" ? "asc" : "desc"; tst.key = k; tst.page = 1; loadTrades(); };
        th.addEventListener("click", go); th.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(); } });
      });
      document.getElementById("lwPrev").addEventListener("click", () => { tst.page--; loadTrades(); });
      document.getElementById("lwNext").addEventListener("click", () => { tst.page++; loadTrades(); });
    };
    try { await loadTrades(); } catch (e) { document.getElementById("lwTr").innerHTML = S2.errorBlock(e); }
  }

  S2.pages.wallets = { title: "Wallets", crumb: "MAIN, research groups aur custom LAB", render: renderWallets };
  S2.pages.labwallet = { title: "LAB wallet", crumb: "Experiment (paper) - not trusted", render: renderDetail };
})();
