/* Demo shell: the same layout as the main site (sidebar, top bar, cards, phone tabs) with NO DATA. Every box is empty on purpose.
   The only requests: /api/me (is the guest session still valid) and sign-out. */
(function () {
  "use strict";
  const DASH = "--";
  const icon = (name, cls) => `<svg class="icon ${cls || ""}" aria-hidden="true"><use href="/static/vendor/icons.svg#i-${name}"></use></svg>`;
  const $ = id => document.getElementById(id);

  const NAV = [["home", "Aaj ka haal", "house"], ["mission", "Mission", "layers"], ["chart", "Chart", "trending-up"], ["edge", "Edge", "flask-conical"],
    ["system", "System", "activity"], ["settings", "Settings", "settings"]];
  const MORE = [["scorecard", "Scorecard", "list"], ["results", "Results", "list"], ["lab", "Lab", "flask-conical"], ["limits", "Limits", "shield"],
    ["reports", "Reports", "file-text"], ["school", "School", "trending-up"]];
  const TABS = ["home", "mission", "chart", "system"];

  // ---------- building blocks (empty on purpose)
  const empty = (title, name) => `<div class="empty">${icon(name || "info")}<h4>${title || "Abhi koi data nahi"}</h4></div>`;
  const card = (title, body, span, hint) => `<div class="card ${span || ""}"><div class="card-h"><h3>${title}</h3>${hint ? `<span class="t-hint">${hint}</span>` : ""}</div><div class="card-b">${body}</div></div>`;
  const stat = (label, name, span) => `<div class="card ${span || "span-3"}"><div class="stat"><span class="k">${icon(name)}${label}</span><span class="v big">${DASH}</span><span class="d">${DASH}</span></div></div>`;
  const kv = keys => `<dl class="kv">${keys.map(k => `<dt>${k}</dt><dd>${DASH}</dd>`).join("")}</dl>`;
  const grid = (...cells) => `<div class="ds-grid">${cells.join("")}</div>`;
  const chartBox = () => `<div class="chart-empty">Abhi koi data nahi</div>`;
  const table = (cols) => `<div class="tbl-wrap"><table class="tbl dense"><thead><tr>${cols.map(c => `<th>${c}</th>`).join("")}</tr></thead>
    <tbody><tr><td colspan="${cols.length}" class="t-3">Abhi koi data nahi</td></tr></tbody></table></div>`;
  const gap = html => `<div class="stack">${html}</div>`;

  // ---------- pages
  function home() {
    return gap(`<section class="sb" aria-label="Sindhu">
        <div class="sb-hero card"><div class="sb-orb" aria-hidden="true"></div><div>
          <p class="sb-sentence">Abhi koi data nahi.</p><div class="sb-light"><span class="t-3">${DASH}</span></div>
          <div class="sb-cards">
            <div class="sb-card"><span class="k">${icon("layers")}Summary</span><span class="val mono">${DASH}</span><span class="d">${DASH}</span></div>
            <div class="sb-card"><span class="k">${icon("list")}Modules</span><span class="val mono">${DASH}</span><span class="d">${DASH}</span></div>
          </div></div></div>
        <div class="sb-vitals card">${["Aakhri update", "Waqt", "Items", "Errors", "Version", "Database"].map(k => `<span class="sb-vital"><span class="k">${k}</span><span class="mono">${DASH}</span></span>`).join("")}</div>
        <div class="card"><div class="card-h"><h3>Sindhu kya soch raha hai</h3><span class="t-hint">UTC aur PKT</span></div><div class="card-b">${empty("Abhi kuch nahi", "activity")}</div></div>
      </section>
      <h2 class="sb-h2">Aaj ke number</h2>
      <div class="card"><div class="card-b"><div class="aaj-big">Halat: ${DASH}</div><div class="t-2">Aakhri update: ${DASH}</div></div></div>
      ${grid(stat("Aaj ke runs", "refresh-cw"), stat("Aaj ke events", "bell"), stat("Aaj ke kaam", "list"), stat("Aaj ka nateeja", "activity"))}
      <div class="card"><div class="card-b"><div class="mission"><div class="mission-h"><strong>Mission: aaj ka hadaf</strong><span class="mono">${DASH}</span></div>
        <div class="mbar" role="img" aria-label="Koi data nahi"></div></div></div></div>
      ${card("Report", empty("", "file-text"))}`);
  }
  const mission = () => gap(`<div class="card"><div class="card-b"><div class="mission"><div class="mission-h"><strong>Mission</strong><span class="mono">${DASH}</span></div><div class="mbar"></div></div></div></div>
    ${grid(stat("Aaj", "clock", "span-4"), stat("Is hafte", "layers", "span-4"), stat("Is mahine", "trending-up", "span-4"))}${card("Tareekh", chartBox())}`);
  const chart = () => gap(`<div class="row wrap"><select class="select" disabled aria-label="Item"><option>${DASH}</option></select><select class="select" disabled aria-label="Range"><option>${DASH}</option></select></div>
    ${card("Chart", chartBox())}${card("Neeche", chartBox())}`);
  const edge = () => gap(`${grid(stat("Score", "flask-conical", "span-4"), stat("Samples", "list", "span-4"), stat("Halat", "shield", "span-4"))}
    ${card("Scoreboard", table(["Naam", "Samples", "Score", "Halat"]))}`);
  const system = () => gap(`${grid(stat("Engine", "activity"), stat("Database", "database"), stat("Version", "file-text"), stat("Errors", "bell"))}
    ${grid(card("Self-check", kv(["Aakhri check", "Waqt", "Nateeja"]), "span-6"), card("Data freshness", kv(["Fresh", "Purana", "Sab se purana"]), "span-6"))}
    ${card("Events", table(["Waqt", "Kya hua", "Detail"]))}`);
  const GROUPS = ["General", "Data", "Notifications", "Security", "Appearance"];
  function settings(query) {
    const g = GROUPS.find(x => x.toLowerCase() === query) || GROUPS[0];
    const nav = `<nav class="span-3" aria-label="Settings groups"><div class="card">${GROUPS.map(x =>
      `<a class="btn ghost set-nav" href="#/settings/${x.toLowerCase()}"${x === g ? ' aria-current="page"' : ""}>${x}</a>`).join("")}</div></nav>`;
    const row = (label, control) => `<div class="field-row"><div class="field"><span class="field-label">${label}</span></div><div>${control}</div></div>`;
    const body = g === "Appearance"
      ? row("Theme", `<button class="btn" type="button" data-theme-toggle>Dark / Light</button>`)
      : [1, 2, 3, 4].map(n => row(`${g} ${n}`, `<input class="input" disabled placeholder="${DASH}" aria-label="${g} ${n}">`)).join("") +
        `<p class="t-hint">Sirf dekhne ke liye: yahan kuch badla nahi ja sakta.</p>`;
    return `<div class="ds-grid">${nav}<div class="span-8">${card(g, body)}</div></div>`;
  }
  const more = () => grid(...MORE.map(([id, label, name]) => `<a class="card span-3" href="#/${id}"><div class="stat"><span class="k">${icon(name)}${label}</span><span class="d">${DASH}</span></div></a>`));
  const simple = label => () => gap(`${grid(stat("Total", "list", "span-4"), stat("Aaj", "clock", "span-4"), stat("Halat", "shield", "span-4"))}${card(label, table(["Waqt", "Naam", "Detail"]))}`);

  const PAGES = { home: ["Aaj ka haal", "Simple view", home], mission: ["Mission", "Roz ka hadaf", mission], chart: ["Chart", "Dekhne ke liye", chart],
    edge: ["Edge", "Research", edge], system: ["System", "Halat", system], settings: ["Settings", "Preferences", settings], more: ["Advanced", "Baaki pages", more] };
  MORE.forEach(([id, label]) => { PAGES[id] = [label, "Advanced", simple(label)]; });

  // ---------- shell
  function shellHtml() {
    const links = NAV.map(([id, label, name]) => `<a href="#/${id}" data-id="${id}">${icon(name, "lg")}<span class="lbl">${label}</span></a>`).join("");
    const tabs = TABS.map(id => { const n = NAV.find(x => x[0] === id); return `<a href="#/${id}" data-id="${id}">${icon(n[2])}<span>${n[1]}</span></a>`; }).join("") +
      `<a href="#/more" data-id="more">${icon("ellipsis")}<span>Advanced</span></a>`;
    return `<a class="sr-only" href="#main">Skip to content</a>
    <div class="shell" id="shell">
      <aside class="side" aria-label="Main menu">
        <div class="brand"><span class="mark">S</span><span class="word">SINDHU</span></div>
        <nav>${links}<div class="sep"></div><a href="#/more" data-id="more">${icon("ellipsis", "lg")}<span class="lbl">Advanced</span></a></nav>
        <div class="foot"><span>Sirf dekhne ke liye</span><span class="mono" id="sideBuild"></span></div>
        <button class="btn ghost sm" id="railBtn" type="button" aria-label="Collapse menu">${icon("panel-left")}</button>
      </aside>
      <div class="main">
        <header class="topbar2">
          <span class="paper">DEMO<span class="long"> &mdash; koi data nahi</span></span>
          <span class="row" id="freshBox"><span class="dot"></span><span class="t-hint" id="left">session ...</span></span>
          <span class="grow"></span>
          <span class="t-hint mono" id="clock" title="PKT = UTC+5"></span>
          <button class="btn ghost icon-only" id="themeBtn" type="button" data-theme-toggle></button>
          <span class="menu-host">
            <button class="btn ghost icon-only" id="userBtn" type="button" aria-haspopup="menu" aria-expanded="false" aria-label="Account">${icon("user")}</button>
            <div class="menu" id="userMenu" role="menu" hidden><button type="button" role="menuitem" id="logoutBtn">${icon("log-out")}Logout</button></div>
          </span>
        </header>
        <main id="main" class="page" tabindex="-1"></main>
        <footer class="app-foot"><span>SINDHU research desk</span> <span class="mono" id="buildTag"></span></footer>
      </div>
    </div>
    <nav class="tabbar" aria-label="Main menu (phone)">${tabs}</nav>`;
  }

  function route() {
    const parts = location.hash.replace(/^#\/?/, "").split("/");
    const id = PAGES[parts[0]] ? parts[0] : "home";
    const [title, crumb, render] = PAGES[id];
    $("main").innerHTML = `<div class="page-h"><div><div class="crumb">${crumb}</div><h1>${title}</h1></div></div>${render(parts[1] || "")}`;
    const active = NAV.some(n => n[0] === id) ? id : "more";
    document.querySelectorAll(".side nav a, .tabbar a").forEach(a => {
      if (a.dataset.id === active) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
    });
    window.scrollTo(0, 0);
  }

  function theme(t) {
    document.documentElement.setAttribute("data-theme", t);
    try { localStorage.setItem("sindhu_theme", t); } catch (e) { /* private mode */ }
    const b = $("themeBtn");
    b.innerHTML = icon(t === "dark" ? "sun" : "moon");
    b.setAttribute("aria-label", t === "dark" ? "Light theme" : "Dark theme");
  }

  function clock() {
    const d = new Date(), hm = x => x.toISOString().slice(11, 16);
    $("clock").textContent = `${hm(d)} UTC · ${hm(new Date(d.getTime() + 5 * 3600 * 1000))} PKT`;
  }

  const toLogin = () => location.replace("/login");

  async function check() {
    try {
      const d = (await (await fetch("/api/me", { credentials: "same-origin", cache: "no-store" })).json()).data;
      if (!d.signed_in) { toLogin(); return; }
      $("left").textContent = `session: ${Math.max(1, Math.ceil(d.seconds_left / 60))} min baqi`;
    } catch (e) { /* offline: try again later */ }
  }

  async function logout() {
    try {
      const t = (await (await fetch("/api/auth/csrf", { credentials: "same-origin", cache: "no-store" })).json()).csrf;
      await fetch("/api/auth/logout", { method: "POST", credentials: "same-origin", headers: { "X-Login-CSRF": t } });
    } catch (e) { /* leave anyway */ }
    toLogin();
  }

  $("app").innerHTML = shellHtml();
  let build = "";
  try { build = JSON.parse($("sindhu-build").textContent || '""'); } catch (e) { /* none */ }
  $("sideBuild").textContent = build;
  $("buildTag").textContent = build;
  theme(document.documentElement.getAttribute("data-theme") === "light" ? "light" : "dark");
  document.addEventListener("click", e => {
    if (e.target.closest("[data-theme-toggle]")) theme(document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark");
    const open = !!e.target.closest("#userBtn") && $("userMenu").hidden;
    $("userMenu").hidden = !open;
    $("userBtn").setAttribute("aria-expanded", String(open));
  });
  $("railBtn").addEventListener("click", () => $("shell").classList.toggle("collapsed"));
  $("logoutBtn").addEventListener("click", logout);
  window.addEventListener("hashchange", route);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) check(); });
  route();
  clock();
  check();
  setInterval(clock, 15000);
  setInterval(check, 30000);
})();
