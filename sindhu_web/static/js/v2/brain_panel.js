/* "Sindhu Brain" panel on Home (Prompt 3 Part E). Read-only: polls GET /api/v4/brain every 20 s (never while the tab is hidden).
   E1 compact live brain (blue = trading allowed, amber = idle, dim red = paused; one pulse per completed scan), E2 one Hinglish status line,
   E3 "Sindhu kya soch raha hai" feed, E4 market light, E5 vitals strip, E6 wallet + strategy cards. No write calls. */
(function () {
  "use strict";
  const S2 = window.S2, esc = S2.esc, icon = S2.icon, f = S2.fmt;
  const LIGHT = { green: ["up", "circle-check", "Hari batti"], amber: ["warnc", "triangle-alert", "Peeli batti"], red: ["down", "circle-x", "Laal batti"] };
  const EV_ICON = { opened: "arrow-up", closed: "check", rejected: "x", shadow: "eye", paused: "pause", daily_limit: "triangle-alert" };
  const v = (x, suffix) => (x === null || x === undefined || x === "" ? '<span class="t-3">NOT VERIFIED</span>' : esc(x) + (suffix || ""));

  function shell() {
    return `<section class="sb" aria-label="Sindhu Brain">
      <div class="sb-hero card">
        <div class="sb-canvas-wrap"><canvas class="sb-canvas" id="sbCanvas" aria-hidden="true"></canvas></div>
        <div class="sb-say">
          <p class="sb-sentence" id="sbSentence" aria-live="polite"><span class="sk w-60"></span></p>
          <div class="sb-light" id="sbLight"><span class="sk w-40"></span></div>
          <div class="sb-cards" id="sbCards"><span class="sk h-32"></span></div>
        </div>
      </div>
      <div class="sb-vitals card" id="sbVitals"><span class="sk w-60"></span></div>
      <div class="card sb-feed"><div class="card-h"><h3>Sindhu kya soch raha hai</h3><span class="t-hint">aakhri 10 faisle &middot; UTC aur PKT</span></div>
        <div class="card-b flush" id="sbFeed">${S2.skeleton(4)}</div></div>
    </section>`;
  }

  function paint(d) {
    const L = LIGHT[d.light.color] || LIGHT.amber, w = d.wallet || {}, s = d.strategies, vi = d.vitals || {};
    document.getElementById("sbSentence").textContent = d.sentence;
    document.getElementById("sbLight").innerHTML = `<span class="sb-dot ${esc(d.light.color)}" aria-hidden="true"></span>
      <strong class="${L[0]}">${icon(L[1])} ${L[2]}</strong><span class="t-2"> &middot; ${esc(d.light.reason || d.state)}</span>`;
    const dayCls = S2.cls(w.day_pnl), dayIcon = w.day_pnl > 0 ? "trending-up" : w.day_pnl < 0 ? "trending-down" : "activity";
    document.getElementById("sbCards").innerHTML = `
      <div class="sb-card"><span class="k">${icon("wallet")}Wallet (paper)</span><span class="val mono">${w.equity == null ? "--" : f.money(w.equity)}</span>
        <span class="d">cash ${w.cash == null ? "--" : f.money(w.cash)} &middot; khule trades ${v(w.open_positions)} &middot; epoch ${v(w.epoch)}</span>
        <span class="d ${dayCls}">${icon(dayIcon)} aaj ${w.day_pnl == null ? "--" : f.signedMoney(w.day_pnl)}</span></div>
      <div class="sb-card"><span class="k">${icon("layers")}Strategies</span>
        <span class="val mono">${s ? esc(s.active) : "--"}<small> active</small></span>
        <span class="d">${s ? `${esc(s.shadow)} shadow &middot; ${esc(s.paused)} paused` : "NOT VERIFIED"}</span>
        <span class="d t-3">${s && s.shadow_new ? "naye shadow: " + s.shadow_new.map(esc).join(", ") : ""}</span></div>`;
    document.getElementById("sbVitals").innerHTML = [
      ["Aakhri scan", v(vi.last_scan)], ["Scan ka waqt", v(vi.scan_duration_s, " s")], ["Coins", v(vi.coins_scanned)],
      ["Errors", vi.scan_errors == null ? v(null) : `<span class="${vi.scan_errors ? "down" : "up"}">${esc(vi.scan_errors)}</span>`],
      ["Version", v(vi.build)], ["Database", v(vi.db_size_mb, " MB")]].map(x => `<span class="sb-vital"><span class="k">${x[0]}</span><span class="mono">${x[1]}</span></span>`).join("");
    document.getElementById("sbFeed").innerHTML = (d.feed || []).length ? `<ul class="sb-list">${d.feed.map(it => `<li>
        <span class="sb-ev" aria-hidden="true">${icon(EV_ICON[it.event] || "activity")}</span>
        <div><strong>${esc(it.text)}</strong>${it.code ? ` <span class="badge">${esc(it.code)}</span>` : ""}
          <div class="t-3 sb-detail">${esc(it.detail || "")}</div></div>
        <time class="mono t-3">${esc(it.at || "")}</time></li>`).join("")}</ul>`
      : S2.empty("Abhi koi faisla nahi", "Jab Sindhu koi signal dekhega, usay lega ya chhorega, wajah ke saath yahan dikhega.", "activity");
  }

  S2.brainPanel = function (host, o) {
    host.innerHTML = shell();
    let brain = null, lastScan = null, stopped = false;
    const reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
    try { if (window.SXBrain) { brain = window.SXBrain.create(document.getElementById("sbCanvas"), { compact: true, still: reduce }); brain.start(); } } catch (e) { brain = null; }
    async function load() {
      if (stopped || document.hidden) return;
      let d;
      try { d = await S2.api("/api/v4/brain", { timeout: 20000 }); }
      catch (e) { const n = document.getElementById("sbSentence"); if (n && !o.stale()) n.textContent = "Sindhu ki halat abhi load nahi ho saki. Thori der mein dobara koshish hogi."; return; }
      if (o.stale() || stopped || !document.getElementById("sbSentence")) return;
      paint(d);
      if (brain) {
        brain.setMood(d.mood);
        const raw = (d.vitals || {}).last_scan_raw;
        if (raw && lastScan && raw !== lastScan) brain.pulse();          // one pulse per newly completed scan
        lastScan = raw || lastScan;
      }
    }
    load();
    const iv = setInterval(() => { if (o.stale()) stop(); else load(); }, 20000);
    function stop() { stopped = true; clearInterval(iv); if (brain) { brain.stop(); brain = null; } }
    return stop;
  };
})();
