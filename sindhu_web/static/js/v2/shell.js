/* SINDHU v2 app shell (master plan V2 PG1 / W3): sidebar (desktop), bottom tabs + More sheet (phone), top bar with the paper-trading
   tag, kill switch, data-freshness dot, theme toggle and user menu; hash router; footer with the build tag. */
(function () {
  "use strict";
  const S2 = window.S2, h = S2.h, esc = S2.esc, icon = S2.icon;
  S2.pages = S2.pages || {};

  // master plan V4 U2: main menu has at most 6 items; every other page sits under "Advanced" (#/more); /legacy stays reachable but
  // is not in any menu (the Advanced page links it inside a closed "old pages" section).
  const NAV = [
    { id: "home", label: "Aaj ka haal", icon: "house" },
    { id: "mission", label: "Mission", icon: "wallet" },
    { id: "chart", label: "Chart", icon: "trending-up" },
    { id: "edge", label: "Edge", icon: "flask-conical" },
    { id: "system", label: "System", icon: "activity" },
    { id: "settings", label: "Settings", icon: "settings" },
  ];
  // GGM W6: Advanced pages grouped (nothing removed; old ids unchanged). Groups: research, wallets & trades, tools, system & learning.
  const ADVANCED = [
    { id: "scorecard", label: "Scorecard", icon: "list", group: "Research" },
    { id: "prereg", label: "Pre-registration", icon: "lock", group: "Research" },
    { id: "scoreboard", label: "Edge scoreboard", icon: "file-text", group: "Research" },
    { id: "results", label: "Results", icon: "list", group: "Research" },
    { id: "backtests", label: "Backtests", icon: "flask-conical", group: "Research" },
    { id: "lab", label: "Portfolio Lab", icon: "flask-conical", group: "Research" },
    { id: "whatif", label: "What-If", icon: "flask-conical", group: "Research" },
    { id: "chartlab", label: "Chart Lab (shadow)", icon: "trending-up", group: "Research" },
    { id: "wallets", label: "Wallets", icon: "wallet", group: "Wallets & trades" },
    { id: "rwallets", label: "Research wallets", icon: "flask-conical", group: "Wallets & trades" },
    { id: "labnofee", label: "Lab bina fee", icon: "flask-conical", group: "Research" },
    { id: "wallet", label: "Wallet (detail)", icon: "wallet", group: "Wallets & trades" },
    { id: "trades", label: "Trades", icon: "arrow-left-right", group: "Wallets & trades" },
    { id: "leaderboard", label: "Leaderboard", icon: "trending-up", group: "Wallets & trades" },
    { id: "heatmap", label: "Monthly heatmap", icon: "layers", group: "Wallets & trades" },
    { id: "whynot", label: "Kyun nahi liya", icon: "list", group: "Wallets & trades" },
    { id: "strategies", label: "Strategies", icon: "layers", group: "Wallets & trades" },
    { id: "limits", label: "Limits", icon: "shield", group: "Tools" },
    { id: "tools", label: "Risk tools", icon: "shield", group: "Tools" },
    { id: "execution", label: "Execution quality", icon: "activity", group: "Tools" },
    { id: "realmoney", label: "Asli paise meter", icon: "shield", group: "Tools" },
    { id: "coins", label: "Coin report", icon: "layers", group: "Tools" },
    { id: "aichart", label: "AI chart opinion", icon: "trending-up", group: "Tools" },
    { id: "alerts", label: "Alerts & Errors", icon: "bell", group: "System & learning" },
    { id: "reports", label: "Reports", icon: "file-text", group: "System & learning" },
    { id: "school", label: "School", icon: "trending-up", group: "System & learning" },
  ];

  const TABBAR = ["home", "mission", "chart", "system"];
  // old hash ids (legacy app) -> new page; anything else opens in /legacy so no bookmark breaks
  const OLD = { wallet: "home", paper_trading: "trades", strategies: "strategies", backtesting: "backtests", settings: "settings",
                configuration_panel: "settings", control_center: "system", project_status: "system" };
  S2.NAV = NAV;
  S2.ADVANCED = ADVANCED;
  const ADV_IDS = new Set(ADVANCED.map(a => a.id).concat(["more", "ui-kit", "school_chart", "school_exams", "school_teacher", "school_cards", "school_mistakes", "replay", "tradereplay", "labwallet"]));
  // every page id of the old dashboard (app.js PAGES), so old bookmarks keep working; anything else is a real 404
  const LEGACY_IDS = new Set(["ai_center", "backtest_history", "backtesting", "ceo", "challenge_mode", "clarification_center", "compare", "configuration_panel", "control_center", "data", "evolution", "evolution_history", "external_signals", "home", "incidents", "knowledge", "knowledge_compiler", "live_logs", "market", "memory_core", "paper_trading", "pipeline_history", "practice_mode", "project_status", "reports", "risk_department", "self_learning", "settings", "signal_tracker", "sindhu_strategy", "strategies", "strategy_lab", "strategy_lifecycle", "strategy_overview", "strategy_wizard", "telegram_dashboard", "wallet", "web_sourced_strategies"]);

  let ctx = { theme: "dark" };
  const state = { ks: null, fresh: null, details: null, timer: null, route: null };

  function setTheme(t) {
    ctx.theme = t;
    document.documentElement.setAttribute("data-theme", t);
    try { localStorage.setItem("sindhu_theme", t); } catch (e) { /* private mode */ }
    const b = document.getElementById("themeBtn");
    if (b) { b.innerHTML = icon(t === "dark" ? "sun" : "moon"); b.setAttribute("aria-label", t === "dark" ? "Light theme" : "Dark theme"); b.dataset.tip = t === "dark" ? "Light theme" : "Dark theme"; }
    window.dispatchEvent(new CustomEvent("s2:theme", { detail: t }));
  }

  function shellHtml() {
    const nav = NAV.map(n => `<a href="#/${n.id}" data-id="${n.id}">${icon(n.icon, "lg")}<span class="lbl">${n.label}</span></a>`).join("");
    const tabs = TABBAR.map(id => { const n = NAV.find(x => x.id === id); return `<a href="#/${id}" data-id="${id}">${icon(n.icon)}<span>${n.label}</span></a>`; }).join("") +
      `<a href="#/more" data-id="more">${icon("ellipsis")}<span>Advanced</span></a>`;
    return `
    <a class="sr-only" href="#main">Skip to content</a>
    <div class="shell" id="shell">
      <aside class="side" aria-label="Main menu">
        <div class="brand"><span class="mark">S</span><span class="word">SINDHU</span></div>
        <nav>${nav}<div class="sep"></div>
          <a href="#/more" data-id="more">${icon("ellipsis", "lg")}<span class="lbl">Advanced</span></a>
        </nav>
        <div class="foot"><span>Paper trading only</span><span class="mono" id="sideBuild"></span></div>
        <button class="btn ghost sm" id="railBtn" type="button" aria-label="Collapse menu" style="margin:8px 4px 0">${icon("panel-left")}</button>
      </aside>
      <div class="main">
        <header class="topbar2">
          <span class="paper" title="No real money is used anywhere in SINDHU">PAPER<span class="long"> TRADING</span> &mdash; asli paisa nahi</span>
          <span class="row" style="gap:6px" id="freshBox" data-tip="Candle data freshness"><span class="dot" id="freshDot"></span><span class="t-hint" id="freshTxt">data ...</span></span>
          <span class="grow"></span>
          <span class="t-hint mono" id="clock" aria-label="Time in UTC and Pakistan (PKT)" title="PKT = UTC+5"></span>
          <span id="ksBox" class="row" style="gap:8px"></span>
          <button class="btn ghost icon-only" id="themeBtn" type="button"></button>
          <span style="position:relative">
            <button class="btn ghost icon-only" id="userBtn" type="button" aria-haspopup="menu" aria-expanded="false" aria-label="Account" data-tip="Account">${icon("user")}</button>
            <div class="menu" id="userMenu" role="menu" hidden>
              <a href="#/settings?g=security" role="menuitem">${icon("lock")}Password &amp; login</a>
              <button type="button" role="menuitem" id="logoutBtn">${icon("log-out")}Logout</button>
            </div>
          </span>
        </header>
        <main id="main" class="page" tabindex="-1"></main>
        <footer class="app-foot"><span>SINDHU paper-trading research desk</span><span class="mono" id="buildTag"></span>
          <span>Not financial advice. Past results do not predict future results.</span></footer>
      </div>
    </div>
    <nav class="tabbar" aria-label="Main menu (phone)">${tabs}</nav>`;
  }

  function build() { try { return JSON.parse(document.getElementById("sindhu-build").textContent || '""'); } catch (e) { return ""; } }

  async function logout() {
    try { await S2.api("/api/auth/logout", { method: "POST", body: {}, noRedirect: true }); } catch (e) { /* go to login anyway */ }
    location.href = "/login";
  }

  function drawKillSwitch() {
    const box = document.getElementById("ksBox"); if (!box) return;
    const ks = state.ks;
    if (!ks) { box.innerHTML = ""; return; }
    box.innerHTML = ks.active
      ? `<span class="ks-on">${icon("power")}<span class="lbl"> Trading stopped</span></span><button class="btn sm" id="ksBtn" type="button" aria-label="Resume trading">Resume</button>`
      : `<button class="btn sm danger outline" id="ksBtn" type="button" aria-label="Kill switch: stop all new paper entries" data-tip="Stops all new paper entries">${icon("power")}<span class="lbl-ks">Kill switch</span></button>`;
    document.getElementById("ksBtn").addEventListener("click", toggleKs);
  }

  async function toggleKs() {
    const active = state.ks && state.ks.active;
    const ok = active
      ? await S2.confirm("Resume trading?", "New paper entries will be allowed again. Every safety gate still applies.", "Resume", false)
      : await S2.confirm("Stop all trading now?", "No new paper entries until you resume. Open positions stay open and keep their stops.", "Stop trading", true);
    if (!ok) return;
    try {
      if (active) await S2.api("/api/paper-trading/kill-switch/deactivate", { method: "POST", body: { actor: "owner (dashboard v2)" } });
      else await S2.api("/api/paper-trading/kill-switch/activate", { method: "POST", body: { reason: "owner pressed the kill switch (dashboard v2)", close_positions: false, actor: "owner (dashboard v2)" } });
      S2.toast(active ? "Trading resumed" : "Trading stopped. Positions stay open.", active ? "" : "warn");
    } catch (e) { S2.toast("Kill switch change failed: " + e.message, "err"); }
    refreshStatus();
  }

  async function refreshStatus() {
    if (document.hidden) return;
    try { state.ks = await S2.api("/api/paper-trading/kill-switch/status", { noRedirect: true }); } catch (e) { /* keep last */ }
    drawKillSwitch();
    try {
      const d = state.details = await S2.api("/health/details", { noRedirect: true, timeout: 15000 });
      const c = d.candles;
      const dot = document.getElementById("freshDot"), txt = document.getElementById("freshTxt");
      if (c && c.series) {
        const share = c.stale / c.series;
        dot.className = "dot " + (share > 0.5 ? "bad" : share > 0.2 ? "warn" : "ok");
        txt.textContent = `${c.fresh}/${c.series} fresh`;
      } else { dot.className = "dot"; txt.textContent = "data: local"; }
    } catch (e) {
      document.getElementById("freshDot").className = "dot bad";
      document.getElementById("freshTxt").textContent = "server slow";
    }
  }

  function tickClock() {          // V4 T1: "UTC 14:05 | PKT 19:05" (two short lines on a phone, see ds.css)
    const el = document.getElementById("clock"); if (!el) return;
    const [u, p] = S2.tz.clock().split(" | ");
    el.innerHTML = `<span>${esc(u)}</span><span class="sep"> | </span><span>${esc(p || "")}</span>`;
  }

  function parseHash() {
    let raw = (location.hash || "").replace(/^#\/?/, "");
    let q = {};
    const i = raw.indexOf("?");
    if (i >= 0) { new URLSearchParams(raw.slice(i + 1)).forEach((v, k) => { q[k] = v; }); raw = raw.slice(0, i); }
    return { id: raw || "home", q };
  }

  async function route() {
    const { id: rawId, q } = parseHash();
    let id = rawId;
    if (!S2.pages[id]) {
      if (OLD[id]) { location.replace("#/" + OLD[id]); return; }
      if (LEGACY_IDS.has(id)) { location.href = "/legacy#" + id; return; }
      id = "404";
    }
    state.route = id;
    const navId = ADV_IDS.has(id) ? "more" : id;             // an Advanced page lights up the Advanced item
    document.querySelectorAll("[data-id]").forEach(a => { if (a.dataset.id === navId) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current"); });
    const page = S2.pages[id];
    const main = document.getElementById("main");
    document.title = (page.title ? page.title + " - " : "") + "SINDHU";
    main.innerHTML = `<div class="page-h"><div><div class="crumb">${esc(page.crumb || "SINDHU")}</div><h1>${esc(page.title)}</h1></div>
      <div class="actions" id="pageActions"></div></div><div id="pageBody">${S2.skeleton(4, "h-24")}</div>`;
    if (S2._cleanup) { try { S2._cleanup(); } catch (e) { /* ignore */ } S2._cleanup = null; }
    const token = (S2._routeToken = (S2._routeToken || 0) + 1);
    try {
      await page.render(document.getElementById("pageBody"), { q, actions: document.getElementById("pageActions"), stale: () => token !== S2._routeToken, ctx });
    } catch (e) {
      if (token === S2._routeToken) document.getElementById("pageBody").innerHTML = S2.errorBlock(e, "pageRetry");
      const b = document.getElementById("pageRetry"); if (b) b.addEventListener("click", route);
      // GGM W10: the free server sleeps; when it is waking (timeout / 502 / 503) retry by itself with a visible countdown
      if (b && token === S2._routeToken && (e.timeout || e.status === 502 || e.status === 503) && (S2._wakeTries = (S2._wakeTries || 0) + 1) <= 6) {
        let left = 15;
        const note = document.createElement("p"); note.className = "t-hint wake-count"; note.setAttribute("aria-live", "polite");
        b.parentNode.appendChild(note);
        const tick = () => {
          if (token !== S2._routeToken) return;
          if (left <= 0) { route(); return; }
          note.textContent = `Server jaag raha hai... ${left} second mein khud dobara koshish (${S2._wakeTries}/6).`; left--; setTimeout(tick, 1000);
        };
        tick();
      }
    }
    if (token === S2._routeToken && document.getElementById("pageBody") && !document.getElementById("pageRetry")) S2._wakeTries = 0;
    if (token === S2._routeToken) explainBox(id);
    if (q.focus !== "keep") main.focus({ preventScroll: true });
  }
  const EXPLAIN = {
    home: "Ye aapka ghar hai: paper wallet ka haal, aaj ka signal aur report. Sab paper (nakli paise) hai, asli paisa nahi.",
    mission: "Mission page batata hai ki system ka maqsad kya hai aur abhi kitna aage badha hai.",
    chart: "Coin ka price chart. Yahan sirf dekhna hai, koi trade nahi lagta.",
    edge: "Edge matlab strategy ka asli faida jo sirf kismat se na ho. Yahan uski jaanch dikhti hai.",
    system: "System ki sehat: server, data feed aur errors yahan dikhte hain.",
    settings: "Settings: security, links aur options. Kuch bhi badalne se pehle confirm poochha jata hai.",
    more: "Baaki saare pages ka rasta.",
    lab: "Portfolio Lab: S-A-vt strategy ka nakli-paise (paper) tracker. Sirf record hota hai, koi order ya wallet nahi chhoota. Verdict table purane tests ka nateeja hai.",
    wallet: "Wallet mein paper paise, khule aur band trades dikhte hain.",
    trades: "Saare paper trades ki list: kab liya, kyun, aur kitna fayda ya nuksan.",
    strategies: "Strategies ki list aur unka verdict (PASS/FAIL/INCONCLUSIVE). Sirf pass hone wali hi MAIN tak ja sakti hai, aur wo bhi aapki manzoori se.",
    results: "Backtest ke nateeje. Verdict aur lockbox test yahan dikhte hain. FAIL matlab bharosa nahi.",
    chartlab: "Chart Lab (SHADOW): band candles par School ke concepts, checklist, scanner aur shadow log. Sirf signals likhe jaate hain, koi trade ya order nahi.",
    whatif: "Agar ye limit ya strategy hoti to kya hota: sirf andaza, kuch change nahi hota.",
    wallets: "Alag alag paper wallets. MAIN wallet ko koi cheez khud se nahi chhoo sakti.",
    rwallets: "Sirf research (experiment) wallets: profit/loss filter aur purane epochs. MAIN wallet yahan nahi aata.",
    labnofee: "Lab, bina fee: har strategy aur combined book ka nakli-paise record, fee ke saath shadow number bhi. Real paisa nahi, advice nahi.",
    limits: "Risk limits: ek trade mein kitna risk aur kitne coins. Badalne ke liye confirm chahiye.",
    backtests: "Purane data par strategy ki jaanch. Ye guarantee nahi ki aage bhi chalegi.",
    reports: "Roz aur hafte ki reports."
  };
  function explainBox(id) {
    const body = document.getElementById("pageBody");
    if (!body || !EXPLAIN[id] || body.querySelector(".sc-explain")) return;
    const d = document.createElement("details");
    d.className = "sc-explain";
    d.innerHTML = "<summary>Ye page kya hai?</summary><p class=\"t-2\"></p>";
    d.querySelector("p").textContent = EXPLAIN[id];
    body.insertBefore(d, body.firstChild);
  }
  S2.route = route;
  S2.go = id => { location.hash = "#/" + id; };

  S2.pages["404"] = {
    title: "Page not found", crumb: "SINDHU",
    render(el) {
      el.innerHTML = `<div class="card"><div class="empty">${icon("circle-help")}<h4>Yeh page nahi mila</h4>
        <p>Link purana ho sakta hai. Neeche se apni jagah chuno, ya purane dashboard mein dekho.</p>
        <div class="row wrap"><a class="btn primary" href="#/home">${icon("house")}Aaj ka haal</a><a class="btn" href="#/more">${icon("ellipsis")}Advanced</a></div></div></div>`;
    },
  };

  // V4 U2: honest placeholders, registered only when no real page exists (another change builds Mission and Chart)
  function placeholder(id, title, text) {
    if (S2.pages[id]) return;
    S2.pages[id] = { title, crumb: "Jald aa raha hai", render(el) {
      el.innerHTML = `<div class="card"><div class="empty">${icon("clock")}<h4>Jald aa raha hai</h4><p>${esc(text)}</p>
        <div class="row wrap"><a class="btn primary" href="#/home">${icon("house")}Aaj ka haal</a></div></div></div>`;
    } };
  }

  function start() {
    placeholder("mission", "Mission", "Mission page ($3 roz ka paper target) abhi ban raha hai. Aaj ki progress \"Aaj ka haal\" page par hai.");
    placeholder("chart", "Chart", "Live chart page abhi ban raha hai. Is page par abhi koi data nahi dikhaya jata.");
    let t = "dark";
    try { t = localStorage.getItem("sindhu_theme") || (matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark"); } catch (e) { /* default */ }
    document.getElementById("app").innerHTML = shellHtml();
    setTheme(t);
    const b = build();
    document.getElementById("buildTag").textContent = "build " + b;
    document.getElementById("sideBuild").textContent = b;
    document.getElementById("themeBtn").addEventListener("click", () => setTheme(ctx.theme === "dark" ? "light" : "dark"));
    const ub = document.getElementById("userBtn"), um = document.getElementById("userMenu");
    ub.addEventListener("click", e => { e.stopPropagation(); const open = um.hidden; um.hidden = !open; ub.setAttribute("aria-expanded", String(open)); if (open) um.querySelector("a,button").focus(); });
    document.addEventListener("click", e => { if (!um.hidden && !um.contains(e.target)) { um.hidden = true; ub.setAttribute("aria-expanded", "false"); } });
    um.addEventListener("keydown", e => { if (e.key === "Escape") { um.hidden = true; ub.focus(); } });
    document.getElementById("logoutBtn").addEventListener("click", logout);
    const shell = document.getElementById("shell");
    try { if (localStorage.getItem("sindhu_rail") === "1") shell.classList.add("collapsed"); } catch (e) { /* ignore */ }
    document.getElementById("railBtn").addEventListener("click", () => {
      shell.classList.toggle("collapsed");
      try { localStorage.setItem("sindhu_rail", shell.classList.contains("collapsed") ? "1" : "0"); } catch (e) { /* ignore */ }
    });
    // GRAND2 M2: every table gets data-label on its cells so the phone CSS can show each row as a stacked card.
    (function labelTables() {
      let t = 0;
      const run = () => { t = 0; document.querySelectorAll("#main table").forEach(tb => {
        const heads = [...tb.querySelectorAll("thead th, tr:first-child th")].map(x => x.textContent.trim());
        if (!heads.length) return;
        tb.querySelectorAll("tr").forEach(tr => [...tr.children].forEach((td, i) => { if (td.tagName === "TD" && td.getAttribute("data-label") == null) td.setAttribute("data-label", heads[i] || ""); }));
      }); };
      const m = document.getElementById("main");
      if (m && window.MutationObserver) new MutationObserver(() => { if (!t) t = setTimeout(run, 120); }).observe(m, { childList: true, subtree: true });
    })();
    window.addEventListener("hashchange", route);
    window.addEventListener("offline", () => S2.toast("Internet chala gaya. Data purana ho sakta hai.", "warn"));
    window.addEventListener("online", () => { S2.toast("Internet wapas aa gaya"); refreshStatus(); });
    document.addEventListener("visibilitychange", () => { if (!document.hidden) refreshStatus(); });
    tickClock(); setInterval(tickClock, 15000);
    refreshStatus(); state.timer = setInterval(refreshStatus, 60000);
    S2.api("/api/v4/confidence-display", { noRedirect: true }).then(r => {          // V4 R5: stays hidden unless the server allows it
      if (r && typeof r.text === "string" && r.text) S2.conf.text = r.text;
      S2.conf.visible = !!(r && r.visible === true);
    }).catch(() => {});
    route();
  }
  S2.status = state;
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else setTimeout(start, 0);
})();
