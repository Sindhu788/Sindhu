/* SINDHU Intelligence demo frontend. Same-origin only (CSP connect-src 'self'): every request goes to this demo server.
   All numbers are generated sample data. No third-party code. */
(function () {
  "use strict";

  // ---------------------------------------------------------------- text (English + Hinglish)
  var T = {
    en: {
      tagline: "An adaptive research lab that runs experiments, measures them honestly, and learns.",
      guest: "Guest access", user: "Username", pass: "Password", enter: "Enter the lab", waking: "Waking up the lab… (first visit can take up to a minute)",
      fail: "Login failed. Check the details or ask for a new guest login.", many: "Too many tries. Please wait a minute and try again.",
      unavail: "The lab is busy waking up. Please try again in a moment.", ended: "Your session has ended. Please log in again.",
      home: "Home", cells: "Cells", experiments: "Experiments", results: "Scores", research: "Research", events: "Event log", health: "Health",
      school: "School", settings: "Settings", about: "About", more: "More", logout: "Log out",
      ends: "Session ends in {m} min", endsSec: "Session ends in {s} s",
      today: "Aaj ka haal", todayOne: "1 thing to check: an experiment is still running", round: "Learning round {n}",
      avg: "Average score", patterns: "Patterns found", evcount: "Events", env: "Environment", liveTitle: "Live sample score",
      envStates: { calm: "Calm", breezy: "Breezy", changing: "Changing", stormy: "Stormy" },
      score: "Score", dip: "Biggest dip", status: { running: "Running", did_not_pass: "Did not pass", too_few_events: "Too few events", passed: "Passed" },
      honest: "Most experiments fail. That is normal: an honest lab shows its failures. {p} of {t} passed the honest test.",
      sim: "Simulation", runs: "Runs passed", luck: "Luck test", folds: "Positive folds", zoom: "Range",
      collection: "Collection score", top: "Highest scores", bottom: "Lowest scores", spread: "How scores are spread",
      researchIntro: "How SINDHU tests an idea honestly, in four steps:",
      steps: [["Write it down first", "The rules and the pass test are written BEFORE any data is looked at (pre-registration). Nothing can be adjusted later."],
        ["Luck test", "When many ideas are tried, some look good by pure luck. The luck test raises the bar for every extra try."],
        ["Walk-forward", "The history is cut into back-to-back pieces. An idea must work in most pieces, not just on average."],
        ["Honest costs", "Every simulation includes realistic friction. Ideas that only work without friction are rejected."]],
      evKinds: { pattern_seen: "Pattern seen in Cell {c}", experiment_started: "Experiment started in Cell {c}", experiment_paused: "Experiment paused in Cell {c}",
        simulation_done: "Simulation finished for Cell {c}", check_ok: "Health check OK", learning_round: "Learning round completed" },
      ago: "{m} min ago", prev: "Previous", next: "Next", page: "Page {p}",
      lights: { heartbeat: "Server heartbeat", data: "Sample data", backup: "Backup", experiments: "Experiments", environment: "Environment meter", security: "Secure login" },
      lightText: { green: "OK", amber: "check", red: "problem" },
      schoolIntro: "Tap a word to see what it means.", whatIs: "Ye kya hai?",
      terms: [["Cell", "A group of experiments that share one idea."], ["Experiment", "One idea under test, with fixed rules."],
        ["Score", "How well an experiment is doing, from 0 to 100."], ["Pattern", "Something the system noticed in the sample data."],
        ["Event", "Something that happened, written in the event log."], ["Environment", "The current conditions the experiments run in."],
        ["Simulation", "Running an experiment on old sample data to see how it would have done."], ["Dip", "How far a score fell from its highest point."],
        ["Collection", "All experiments together."], ["Luck test", "A check that a good result is not just luck from trying many ideas."]],
      theme: "Theme", dark: "Dark", light: "Light", lang: "Language", motion: "Reduce motion", motionHelp: "Stops moving animations.",
      on: "On", off: "Off", session: "Session",
      aboutText: "SINDHU Intelligence is built by Sindhu, a BS Cyber Security student. This website is a demo: it shows the design and engineering with made-up sample data.",
      highlights: ["Cloud backend with automated health checks", "Secure login: hashed passwords, short sessions, rate limits", "Automated testing on every change",
        "Android mobile app with app lock and offline mode", "Honest experiment testing: pre-registration, luck test, walk-forward"],
      sampleNote: "All numbers here are sample data made up for this demo.", notFound: "Page not found.", back: "Back", loading: "Loading…",
      cellOf: "Cell {c}", expCount: "{n} experiments"
    },
    hi: {
      tagline: "Ek seekhne wali research lab jo experiments chalati hai, unhein imaandari se naapti hai, aur seekhti hai.",
      guest: "Guest access", user: "Username", pass: "Password", enter: "Lab mein jao", waking: "Lab jaag rahi hai… (pehli baar ek minute tak lag sakta hai)",
      fail: "Login nahi hua. Details check karein ya naya guest login maangein.", many: "Bahut koshishein. Ek minute ruk kar dobara karein.",
      unavail: "Lab abhi jaag rahi hai. Thodi der baad dobara koshish karein.", ended: "Aapka session khatam ho gaya. Dobara login karein.",
      home: "Home", cells: "Cells", experiments: "Experiments", results: "Scores", research: "Research", events: "Event log", health: "Sehat",
      school: "School", settings: "Settings", about: "Baare mein", more: "Aur", logout: "Log out",
      ends: "Session {m} min mein khatam", endsSec: "Session {s} s mein khatam",
      today: "Aaj ka haal", todayOne: "1 cheez dekhni hai: ek experiment abhi chal raha hai", round: "Seekhne ka round {n}",
      avg: "Ausat score", patterns: "Mile hue patterns", evcount: "Events", env: "Environment", liveTitle: "Live sample score",
      envStates: { calm: "Shaant", breezy: "Halki hawa", changing: "Badal raha", stormy: "Toofani" },
      score: "Score", dip: "Sab se bada dip", status: { running: "Chal raha", did_not_pass: "Paas nahi hua", too_few_events: "Kam events", passed: "Paas" },
      honest: "Zyada tar experiments fail hote hain. Yeh normal hai: imaandar lab apni nakamiyan dikhati hai. {t} mein se {p} imaandar test paas hue.",
      sim: "Simulation", runs: "Paas runs", luck: "Kismat test", folds: "Positive folds", zoom: "Range",
      collection: "Collection score", top: "Sab se ooncha score", bottom: "Sab se kam score", spread: "Scores kaise phaile hain",
      researchIntro: "SINDHU ek idea ko imaandari se kaise test karta hai, chaar qadam:",
      steps: [["Pehle likho", "Rules aur pass ki shart data dekhne se PEHLE likhi jati hain (pre-registration). Baad mein kuch nahi badalta."],
        ["Kismat test", "Jab bahut ideas try hon to kuch sirf kismat se ache lagte hain. Har extra koshish ke saath bar ooncha hota hai."],
        ["Walk-forward", "Purani history ko lagatar tukdon mein kaata jata hai. Idea ko zyada tar tukdon mein chalna chahiye."],
        ["Imaandar kharch", "Har simulation mein asli jaisi rukawat shamil hai. Jo idea sirf bina rukawat chale, woh reject."]],
      evKinds: { pattern_seen: "Cell {c} mein pattern mila", experiment_started: "Cell {c} mein experiment shuru", experiment_paused: "Cell {c} mein experiment ruka",
        simulation_done: "Cell {c} ka simulation poora", check_ok: "Sehat check theek", learning_round: "Seekhne ka round poora" },
      ago: "{m} min pehle", prev: "Pichhla", next: "Agla", page: "Page {p}",
      lights: { heartbeat: "Server ki dhadkan", data: "Sample data", backup: "Backup", experiments: "Experiments", environment: "Environment meter", security: "Mehfooz login" },
      lightText: { green: "Theek", amber: "dekhein", red: "masla" },
      schoolIntro: "Kisi lafz par tap karein, matlab dikhega.", whatIs: "Ye kya hai?",
      terms: [["Cell", "Experiments ka group jo ek idea share karte hain."], ["Experiment", "Ek idea jo jami hui rules ke saath test ho raha hai."],
        ["Score", "Experiment kitna acha chal raha hai, 0 se 100."], ["Pattern", "Kuch jo system ne sample data mein dekha."],
        ["Event", "Jo hua, event log mein likha hua."], ["Environment", "Abhi ke halaat jin mein experiments chalte hain."],
        ["Simulation", "Purane sample data par experiment chala kar dekhna."], ["Dip", "Score apni sab se oonchi jagah se kitna gira."],
        ["Collection", "Saare experiments ek saath."], ["Kismat test", "Check ke acha nateeja sirf bahut koshishon ki kismat na ho."]],
      theme: "Theme", dark: "Dark", light: "Light", lang: "Zubaan", motion: "Kam animation", motionHelp: "Hilne wali animation rok deta hai.",
      on: "On", off: "Off", session: "Session",
      aboutText: "SINDHU Intelligence Sindhu ne banaya hai, jo BS Cyber Security ki student hain. Yeh website ek demo hai: design aur engineering banaye hue sample data ke saath dikhati hai.",
      highlights: ["Cloud backend aur khud-ba-khud sehat checks", "Mehfooz login: hashed passwords, chhote sessions, rate limits", "Har badlav par automated testing",
        "Android mobile app, app lock aur offline mode ke saath", "Imaandar experiment testing: pre-registration, kismat test, walk-forward"],
      sampleNote: "Yahan ke saare numbers is demo ke liye banaye gaye sample data hain.", notFound: "Page nahi mila.", back: "Wapas", loading: "Load ho raha hai…",
      cellOf: "Cell {c}", expCount: "{n} experiments"
    }
  };

  // ---------------------------------------------------------------- prefs (per viewer, optional)
  function pget(k, d) { try { var v = localStorage.getItem("sx_" + k); return v === null ? d : v; } catch (e) { return d; } }
  function pset(k, v) { try { localStorage.setItem("sx_" + k, v); } catch (e) { /* private mode */ } }
  var S = { lang: pget("lang", "en"), theme: pget("theme", "dark"), reduce: pget("reduce", "0") === "1", me: null, csrf: null, endsAt: 0, timers: [] };
  function t(k) { var v = T[S.lang][k]; return v === undefined ? T.en[k] : v; }
  function f(s, o) { return String(s).replace(/\{(\w+)\}/g, function (_, k) { return o[k]; }); }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function osReduce() { return window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches; }
  function reduced() { return S.reduce || osReduce(); }
  function applyPrefs() {
    document.documentElement.setAttribute("data-theme", S.theme);
    document.documentElement.setAttribute("lang", S.lang === "hi" ? "en-IN" : "en");
    document.documentElement.classList.toggle("reduce", S.reduce);
    var m = document.querySelector('meta[name="theme-color"]'); if (m) m.setAttribute("content", S.theme === "dark" ? "#120A24" : "#FAF7FF");
  }

  // ---------------------------------------------------------------- network (same origin only)
  function api(path, opts) {
    opts = opts || {};
    var init = { method: opts.method || "GET", credentials: "same-origin", headers: { "Accept": "application/json" }, cache: "no-store" };
    if (opts.body) { init.headers["Content-Type"] = "application/json"; init.body = JSON.stringify(opts.body); }
    if (opts.csrf) init.headers["X-CSRF-Token"] = opts.csrf;
    return fetch(path, init).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) { return { status: r.status, data: j.data, error: j.error }; });
    });
  }
  function getCsrf() { return api("/api/csrf").then(function (r) { S.csrf = r.data && r.data.token; return S.csrf; }); }

  function clearTimers() { S.timers.forEach(function (x) { clearInterval(x); clearTimeout(x); }); S.timers = []; }
  var root = document.getElementById("root");

  // ---------------------------------------------------------------- icons (inline SVG paths)
  var IC = {
    home: "M3 11l9-8 9 8v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z", cells: "M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z",
    experiments: "M9 3h6M10 3v6l-5 9a2 2 0 0 0 2 3h10a2 2 0 0 0 2-3l-5-9V3", research: "M4 19h16M6 16V9M11 16V5M16 16v-4",
    more: "M5 12h.01M12 12h.01M19 12h.01", results: "M4 20V10M10 20V4M16 20v-7M22 20H2", events: "M5 5h14M5 10h14M5 15h10M5 20h7",
    health: "M3 12h4l2-5 4 10 2-5h6", school: "M2 9l10-5 10 5-10 5zM6 11v5c3 2 9 2 12 0v-5", settings: "M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM12 2v3M12 19v3M2 12h3M19 12h3",
    about: "M12 8h.01M11 12h1v5h1M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18z"
  };
  function icon(n) { return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' + IC[n] + '"/></svg>'; }

  // ---------------------------------------------------------------- login
  function renderLogin(msg) {
    clearTimers();
    S.me = null;
    root.innerHTML =
      '<div class="login"><div class="blob b1" aria-hidden="true"></div><div class="blob b2" aria-hidden="true"></div><div class="blob b3" aria-hidden="true"></div>' +
      '<main class="login-card" id="main"><img src="/icon.svg" alt="" width="56" height="56"><h1>SINDHU Intelligence</h1><p class="tag">' + esc(t("tagline")) + "</p>" +
      '<form id="lf" novalidate><h2 class="muted">' + esc(t("guest")) + "</h2>" +
      '<div class="field"><label for="u">' + esc(t("user")) + '</label><input id="u" name="username" autocomplete="username" autocapitalize="none" spellcheck="false" required></div>' +
      '<div class="field"><label for="p">' + esc(t("pass")) + '</label><input id="p" name="password" type="password" autocomplete="current-password" required></div>' +
      '<p class="err" id="err" role="alert">' + esc(msg || "") + "</p>" +
      '<button class="btn block" id="go" type="submit">' + esc(t("enter")) + "</button>" +
      '<div class="waking" id="wk" role="status"><span class="dot" aria-hidden="true"></span><span>' + esc(t("waking")) + "</span></div></form>" +
      '<div class="lang-row"><div class="seg" role="group" aria-label="' + esc(t("lang")) + '">' +
      '<button type="button" data-lang="en" aria-pressed="' + (S.lang === "en") + '">English</button><button type="button" data-lang="hi" aria-pressed="' + (S.lang === "hi") + '">Hinglish</button></div></div>' +
      "</main></div>";
    root.querySelectorAll("[data-lang]").forEach(function (b) { b.addEventListener("click", function () { S.lang = b.getAttribute("data-lang"); pset("lang", S.lang); applyPrefs(); renderLogin(); }); });
    document.getElementById("lf").addEventListener("submit", function (e) {
      e.preventDefault();
      var go = document.getElementById("go"), err = document.getElementById("err"), wk = document.getElementById("wk");
      var u = document.getElementById("u").value.trim(), p = document.getElementById("p").value;
      if (!u || !p) { err.textContent = t("fail"); return; }
      go.disabled = true; err.textContent = "";
      var slow = setTimeout(function () { wk.classList.add("on"); }, 2500);
      getCsrf().then(function (tok) { return api("/api/login", { method: "POST", body: { username: u, password: p }, csrf: tok }); }).then(function (r) {
        clearTimeout(slow); wk.classList.remove("on"); go.disabled = false;
        if (r.status === 200) { S.me = r.data; startApp(); return; }
        err.textContent = r.status === 429 ? t("many") : r.status === 503 ? t("unavail") : t("fail");
      }).catch(function () { clearTimeout(slow); wk.classList.remove("on"); go.disabled = false; err.textContent = t("unavail"); });
    });
    var u = document.getElementById("u"); if (u) u.focus();
  }

  // ---------------------------------------------------------------- shell
  var NAV = ["home", "cells", "experiments", "research", "more"];
  var ALL = ["home", "cells", "experiments", "results", "research", "events", "health", "school", "settings", "about"];
  function shell() {
    var side = '<nav class="side" aria-label="Main"><div class="brand"><img src="/icon.svg" alt="" width="28" height="28">SINDHU Intelligence</div>' +
      ALL.map(function (r) { return '<a class="nav" href="#/' + r + '" data-r="' + r + '">' + icon(r) + "<span>" + esc(t(r)) + "</span></a>"; }).join("") + "</nav>";
    var bottom = '<nav class="bottom" aria-label="Main">' + NAV.map(function (r) {
      return '<a class="nav" href="#/' + r + '" data-r="' + r + '">' + icon(r) + "<span>" + esc(t(r)) + "</span></a>"; }).join("") + "</nav>";
    root.innerHTML = '<div class="shell">' + side + '<div class="col"><header class="top"><h1 id="ttl">SINDHU Intelligence</h1>' +
      '<span class="timer" id="timer" role="timer" aria-live="off"></span></header><main id="main" tabindex="-1"></main></div>' + bottom + "</div>";
  }
  function tick() {
    var el = document.getElementById("timer"); if (!el) return;
    var s = Math.max(0, Math.round((S.endsAt - Date.now()) / 1000));
    el.textContent = s >= 120 ? f(t("ends"), { m: Math.ceil(s / 60) }) : f(t("endsSec"), { s: s });
    if (s <= 0) { renderLogin(t("ended")); }
  }
  function startApp() {
    applyPrefs(); shell();
    S.endsAt = Date.now() + (S.me.seconds_left || 0) * 1000;
    tick();
    S.timers.push(setInterval(tick, 1000));
    // re-check the session every 30 s: a revoked or expired guest is sent back to the login page (server re-checks <= 60 s)
    S.timers.push(setInterval(function () {
      api("/api/me").then(function (r) { if (r.status === 401 || (r.data && !r.data.signed_in)) renderLogin(t("ended")); else if (r.data) S.endsAt = Date.now() + r.data.seconds_left * 1000; });
    }, 30000));
    if (!location.hash) location.hash = "#/home"; else route();
  }

  var pageTimers = [];
  function clearPage() { pageTimers.forEach(function (x) { clearInterval(x); }); pageTimers = []; }

  function route() {
    if (!S.me) return;
    clearPage();
    var h = (location.hash || "#/home").slice(2).split("/");
    var name = h[0] || "home", arg = h[1];
    document.querySelectorAll("a.nav").forEach(function (a) {
      var r = a.getAttribute("data-r");
      var cur = r === name || (r === "more" && ["results", "events", "health", "school", "settings", "about"].indexOf(name) >= 0);
      if (cur) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
    });
    var main = document.getElementById("main");
    var fn = PAGES[name];
    if (!fn) { main.innerHTML = '<div class="page"><h2>' + esc(t("notFound")) + "</h2></div>"; return; }
    document.title = t(name === "more" ? "more" : name) + " · SINDHU Intelligence";
    main.innerHTML = '<p class="muted">' + esc(t("loading")) + "</p>";
    fn(main, arg);
  }
  function load(path, cb) {
    api(path).then(function (r) {
      if (r.status === 401) { renderLogin(t("ended")); return; }
      if (r.status !== 200) { document.getElementById("main").innerHTML = '<div class="page"><h2>' + esc(t("notFound")) + "</h2></div>"; return; }
      cb(r.data);
    }).catch(function () { document.getElementById("main").innerHTML = '<p class="err">' + esc(t("unavail")) + "</p>"; });
  }
  function page(main, html) {
    main.innerHTML = '<div class="page">' + html + '<p class="muted">' + esc(t("sampleNote")) + "</p></div>";
    main.querySelectorAll(".card.stagger").forEach(function (c, i) { c.style.animationDelay = (reduced() ? 0 : Math.min(i, 8) * 60) + "ms"; });
    main.focus({ preventScroll: true });
  }

  // ---------------------------------------------------------------- visuals
  function rng(seed) { return function () { seed |= 0; seed = seed + 0x6D2B79F5 | 0; var x = Math.imul(seed ^ seed >>> 15, 1 | seed); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; }; }
  function brainSvg() {
    var c = 100, nodes = [], i, s = "";
    for (i = 0; i < 8; i++) nodes.push([c + Math.cos(i * Math.PI / 4) * 80, c + Math.sin(i * Math.PI / 4) * 80]);
    for (i = 0; i < 6; i++) nodes.push([c + Math.cos(i * Math.PI / 3 + 0.5) * 40, c + Math.sin(i * Math.PI / 3 + 0.5) * 40]);
    for (i = 0; i < nodes.length; i++) for (var k = i + 1; k < nodes.length; k++) if ((i + k) % 3 === 0) s += '<line x1="' + nodes[i][0].toFixed(1) + '" y1="' + nodes[i][1].toFixed(1) + '" x2="' + nodes[k][0].toFixed(1) + '" y2="' + nodes[k][1].toFixed(1) + '"/>';
    nodes.forEach(function (n, j) { s += '<circle class="node" data-n="' + j + '" cx="' + n[0].toFixed(1) + '" cy="' + n[1].toFixed(1) + '" r="6"/>'; });
    return '<svg class="brain" viewBox="0 0 200 200" role="img" aria-label="Animated brain">' + s + "</svg>";
  }
  function litRound(el, n) {
    var r = rng(20261120 + n), lit = [];
    for (var i = 0; i < 4; i++) lit.push(Math.floor(r() * 14));
    el.querySelectorAll("circle.node").forEach(function (c) { c.classList.toggle("lit", lit.indexOf(+c.getAttribute("data-n")) >= 0); });
  }
  function ring(value, center, label) {
    var C = 2 * Math.PI * 40;
    return '<div class="ring"><svg viewBox="0 0 100 100" role="img" aria-label="' + esc(label + ": " + center) + '"><circle class="bg" cx="50" cy="50" r="40" fill="none" stroke-width="10"/>' +
      '<circle class="fg" cx="50" cy="50" r="40" fill="none" stroke-width="10" stroke-linecap="round" transform="rotate(-90 50 50)" stroke-dasharray="' + C.toFixed(1) +
      '" stroke-dashoffset="' + C.toFixed(1) + '" data-target="' + (C * (1 - Math.max(0, Math.min(1, value)))).toFixed(1) + '"/>' +
      '<text x="50" y="56" text-anchor="middle">' + esc(center) + "</text></svg><div>" + esc(label) + "</div></div>";
  }
  function fillRings(el) { requestAnimationFrame(function () { el.querySelectorAll(".ring .fg").forEach(function (c) { c.setAttribute("stroke-dashoffset", c.getAttribute("data-target")); }); }); }
  function meter(state) {
    var pos = { calm: 0.85, breezy: 0.62, changing: 0.38, stormy: 0.12 }[state] || 0.5;
    return '<svg class="meter" viewBox="0 0 200 115" role="img" aria-label="' + esc(t("env") + ": " + t("envStates")[state]) + '">' +
      '<path d="M20 100 A80 80 0 0 1 60 31" stroke="var(--bad)" stroke-width="14" fill="none" stroke-linecap="round"/>' +
      '<path d="M66 27 A80 80 0 0 1 134 27" stroke="var(--warn)" stroke-width="14" fill="none"/>' +
      '<path d="M140 31 A80 80 0 0 1 180 100" stroke="var(--good)" stroke-width="14" fill="none" stroke-linecap="round"/>' +
      '<line class="needle" x1="100" y1="100" x2="100" y2="35" data-deg="' + ((pos - 0.5) * 180).toFixed(1) + '"/><circle cx="100" cy="100" r="6" fill="var(--text)"/></svg>';
  }
  function swingNeedle(el) { requestAnimationFrame(function () { el.querySelectorAll(".needle").forEach(function (n) { n.style.transform = "rotate(" + n.getAttribute("data-deg") + "deg)"; }); }); }

  function chart(id, series, label) {
    return '<div class="chart" id="' + id + '"><svg viewBox="0 0 400 200" preserveAspectRatio="none" role="img" aria-label="' + esc(label) + '"></svg><div class="tip"></div></div>';
  }
  function drawChart(el, series, opts) {
    opts = opts || {};
    var svg = el.querySelector("svg"), tip = el.querySelector(".tip");
    var all = []; series.forEach(function (s) { all = all.concat(s.pts); });
    var lo = Math.min.apply(null, all), hi = Math.max.apply(null, all); if (hi - lo < 1e-9) hi = lo + 1;
    var pad = (hi - lo) * 0.1; lo -= pad; hi += pad;
    var n = series[0].pts.length;
    function x(i) { return 30 + i * (360 / Math.max(1, n - 1)); }
    function y(v) { return 190 - (v - lo) / (hi - lo) * 170; }
    var g = "";
    for (var k = 0; k < 4; k++) { var vy = lo + (hi - lo) * k / 3; g += '<line class="grid-line" x1="30" x2="390" y1="' + y(vy).toFixed(1) + '" y2="' + y(vy).toFixed(1) + '"/><text class="axis" x="2" y="' + (y(vy) + 3).toFixed(1) + '">' + vy.toFixed(0) + "</text>"; }
    series.forEach(function (s) {
      var d = s.pts.map(function (v, i) { return (i ? "L" : "M") + x(i).toFixed(1) + " " + y(v).toFixed(1); }).join(" ");
      if (s.area) g += '<path class="area" fill="' + s.color + '" d="' + d + " L" + x(n - 1).toFixed(1) + " 190 L30 190 Z" + '"/>';
      g += '<path class="line' + (opts.draw && !reduced() ? " draw" : "") + '" stroke="' + s.color + '" d="' + d + '"/>';
    });
    g += '<line class="cross" x1="0" x2="0" y1="10" y2="190" visibility="hidden"/>';
    svg.innerHTML = g;
    if (opts.draw && !reduced()) svg.querySelectorAll("path.line").forEach(function (p) { var L = p.getTotalLength(); p.style.strokeDasharray = L; p.style.strokeDashoffset = L; });
    var cross = svg.querySelector(".cross");
    function show(ev) {
      var r = svg.getBoundingClientRect(); var px = (ev.clientX - r.left) / r.width * 400;
      var i = Math.max(0, Math.min(n - 1, Math.round((px - 30) / (360 / Math.max(1, n - 1)))));
      cross.setAttribute("x1", x(i)); cross.setAttribute("x2", x(i)); cross.setAttribute("visibility", "visible");
      tip.textContent = series.map(function (s) { return s.label + ": " + s.pts[i].toFixed(1); }).join(" · ");
      tip.classList.add("on"); tip.style.left = Math.min(r.width - 140, Math.max(0, ev.clientX - r.left - 60)) + "px"; tip.style.top = "0px";
    }
    svg.onpointermove = show; svg.onpointerdown = show;
    svg.onpointerleave = function () { tip.classList.remove("on"); cross.setAttribute("visibility", "hidden"); };
  }

  // ---------------------------------------------------------------- pages
  var PAGES = {
    home: function (main) {
      load("/api/data/home", function (d) {
        page(main,
          '<div class="card stagger today"><h3>' + esc(t("today")) + "</h3><p>" + esc(t("todayOne")) + "</p></div>" +
          '<div class="grid"><div class="card stagger">' + brainSvg() + '<p class="muted" id="round">' + esc(f(t("round"), { n: d.learning_round })) + "</p></div>" +
          '<div class="card stagger"><h3>' + esc(t("env")) + "</h3>" + meter(d.environment) + "<p>" + esc(t("envStates")[d.environment]) + "</p></div></div>" +
          '<div class="card stagger"><div class="rings">' + ring(d.average_score / 100, d.average_score.toFixed(0), t("avg")) +
          ring((d.patterns % 100) / 100, String(d.patterns), t("patterns")) + ring((d.events % 1000) / 1000, String(d.events), t("evcount")) + "</div></div>" +
          '<div class="card stagger"><h3>' + esc(t("liveTitle")) + "</h3>" + chart("live", null, t("liveTitle")) + "</div>");
        var b = main.querySelector(".brain"), round = d.learning_round;
        litRound(b, round); fillRings(main); swingNeedle(main);
        var pts = d.live_start.slice(), r = rng(d.live_seed), el = main.querySelector("#live");
        drawChart(el, [{ pts: pts, color: "var(--primary)", label: t("score"), area: true }], { draw: true });
        if (!reduced()) {
          pageTimers.push(setInterval(function () { round += 1; litRound(b, round); var p = document.getElementById("round"); if (p) p.textContent = f(t("round"), { n: round }); }, 2500));
          pageTimers.push(setInterval(function () {
            var v = pts[pts.length - 1] + (r() - 0.5) * 3; pts.push(Math.max(5, Math.min(95, v))); if (pts.length > 40) pts.shift();
            drawChart(el, [{ pts: pts, color: "var(--primary)", label: t("score"), area: true }]);
          }, 1500));
        }
      });
    },
    cells: function (main, arg) {
      if (arg) return cellDetail(main, arg);
      load("/api/data/cells", function (d) {
        page(main, "<h2>" + esc(t("cells")) + '</h2><div class="list">' + d.items.map(function (c) {
          return '<a class="item card stagger" href="#/cells/' + esc(c.id) + '"><span><strong>' + esc(f(t("cellOf"), { c: c.name })) + '</strong><br><span class="muted">' +
            esc(f(t("expCount"), { n: c.experiments.length })) + '</span></span><svg class="spark" viewBox="0 0 100 30" aria-hidden="true" data-spark="' + esc(c.spark.join(",")) +
            '" data-color="' + esc(c.color) + '"></svg><span class="big">' + c.score.toFixed(1) + "</span></a>"; }).join("") + "</div>");
        main.querySelectorAll("svg.spark").forEach(function (s) {
          var v = s.getAttribute("data-spark").split(",").map(Number), lo = Math.min.apply(null, v), hi = Math.max.apply(null, v) || 1;
          var d2 = v.map(function (q, i) { return (i ? "L" : "M") + (i * 100 / (v.length - 1)).toFixed(1) + " " + (28 - (q - lo) / ((hi - lo) || 1) * 26).toFixed(1); }).join(" ");
          s.innerHTML = '<path d="' + d2 + '" fill="none" stroke="' + s.getAttribute("data-color") + '" stroke-width="2"/>';
        });
      });
    },
    experiments: function (main) {
      load("/api/data/experiments", function (d) {
        var cls = { running: "warn", did_not_pass: "bad", too_few_events: "warn", passed: "good" };
        page(main, "<h2>" + esc(t("experiments")) + '</h2><div class="card stagger"><p>' + esc(f(t("honest"), { p: d.passed, t: d.total })) + "</p></div>" +
          '<div class="grid">' + d.items.map(function (e) {
            return '<div class="card stagger"><div class="row"><strong>' + esc(e.name) + '</strong><span class="chip ' + cls[e.status] + '">' + esc(t("status")[e.status]) +
              '</span></div><div class="kv"><span>' + esc(t("score")) + "</span><span>" + e.score.toFixed(1) + '</span></div><div class="kv"><span>' + esc(t("dip")) +
              "</span><span>" + e.dip_pct.toFixed(1) + ' %</span></div><div class="kv"><span>' + esc(t("sim")) + " · " + esc(t("runs")) + "</span><span>" +
              e.simulation.passed_runs + " / " + e.simulation.runs + '</span></div><div class="kv"><span>' + esc(t("luck")) + "</span><span>" + e.simulation.luck_test.toFixed(2) +
              '</span></div><div class="kv"><span>' + esc(t("folds")) + "</span><span>" + e.simulation.folds_positive_pct + " %</span></div></div>"; }).join("") + "</div>");
      });
    },
    results: function (main) {
      load("/api/data/results", function (d) {
        function lst(a) { return a.map(function (e) { return '<div class="kv"><span>' + esc(e.name) + "</span><strong>" + e.score.toFixed(1) + "</strong></div>"; }).join(""); }
        var mx = Math.max.apply(null, Object.keys(d.buckets).map(function (k) { return d.buckets[k]; })) || 1;
        page(main, "<h2>" + esc(t("results")) + '</h2><div class="card stagger"><span class="muted">' + esc(t("collection")) + '</span><div class="big">' + d.collection_score.toFixed(1) + "</div></div>" +
          '<div class="grid"><div class="card stagger"><h3>' + esc(t("top")) + "</h3>" + lst(d.top) + '</div><div class="card stagger"><h3>' + esc(t("bottom")) + "</h3>" + lst(d.bottom) + "</div></div>" +
          '<div class="card stagger"><h3>' + esc(t("spread")) + '</h3><svg viewBox="0 0 400 160" class="bars" role="img" aria-label="' + esc(t("spread")) + '">' +
          Object.keys(d.buckets).map(function (k, i) { var h = d.buckets[k] / mx * 120; return '<rect x="' + (20 + i * 95) + '" y="' + (135 - h).toFixed(1) + '" width="70" height="' + h.toFixed(1) + '" rx="6" fill="var(--primary)"/>' +
            '<text x="' + (55 + i * 95) + '" y="152" text-anchor="middle" class="axis" fill="currentColor">' + k + "</text>"; }).join("") + "</svg></div>");
      });
    },
    research: function (main) {
      page(main, "<h2>" + esc(t("research")) + "</h2><p>" + esc(t("researchIntro")) + '</p><div class="grid">' + t("steps").map(function (s, i) {
        return '<div class="card stagger"><span class="chip">' + (i + 1) + "</span><h3>" + esc(s[0]) + "</h3><p>" + esc(s[1]) + "</p></div>"; }).join("") + "</div>");
    },
    events: function (main, arg) {
      var p = Math.max(1, parseInt(arg || "1", 10) || 1);
      load("/api/data/events?page=" + p, function (d) {
        page(main, "<h2>" + esc(t("events")) + '</h2><div class="card">' + d.items.map(function (e) {
          return '<div class="kv"><span>' + esc(f(t("evKinds")[e.kind], { c: e.cell_name })) + '</span><span class="muted">' + esc(f(t("ago"), { m: e.minutes_ago })) + "</span></div>"; }).join("") +
          '<div class="pager"><a class="btn ghost" href="#/events/' + Math.max(1, p - 1) + '"' + (p <= 1 ? ' aria-disabled="true"' : "") + ">" + esc(t("prev")) + "</a><span>" +
          esc(f(t("page"), { p: p })) + '</span><a class="btn ghost" href="#/events/' + (p + 1) + '"' + (d.has_more ? "" : ' aria-disabled="true"') + ">" + esc(t("next")) + "</a></div></div>");
      });
    },
    health: function (main) {
      load("/api/data/health", function (d) {
        page(main, "<h2>" + esc(t("health")) + '</h2><div class="card stagger"><ul class="lights">' + d.lights.map(function (l) {
          return '<li><span class="light ' + l.color + '" aria-hidden="true"></span><span>' + esc(t("lights")[l.key]) + '</span><span class="muted">' + esc(t("lightText")[l.color]) + "</span></li>"; }).join("") + "</ul></div>");
      });
    },
    school: function (main) {
      page(main, "<h2>" + esc(t("school")) + '</h2><p class="muted">' + esc(t("schoolIntro")) + "</p>" + t("terms").map(function (x) {
        return '<details class="term"><summary>' + esc(x[0]) + " · " + esc(t("whatIs")) + "</summary><p>" + esc(x[1]) + "</p></details>"; }).join(""));
    },
    settings: function (main) {
      function seg(name, opts, cur) { return '<div class="seg" role="group" aria-label="' + esc(name) + '">' + opts.map(function (o) {
        return '<button type="button" data-k="' + o[0] + '" data-v="' + o[1] + '" aria-pressed="' + (cur === o[1]) + '">' + esc(o[2]) + "</button>"; }).join("") + "</div>"; }
      page(main, "<h2>" + esc(t("settings")) + "</h2>" +
        '<div class="card stagger"><h3>' + esc(t("theme")) + "</h3>" + seg(t("theme"), [["theme", "dark", t("dark")], ["theme", "light", t("light")]], S.theme) + "</div>" +
        '<div class="card stagger"><h3>' + esc(t("lang")) + "</h3>" + seg(t("lang"), [["lang", "en", "English"], ["lang", "hi", "Hinglish"]], S.lang) + "</div>" +
        '<div class="card stagger"><h3>' + esc(t("motion")) + '</h3><p class="muted">' + esc(t("motionHelp")) + "</p>" +
        seg(t("motion"), [["reduce", "1", t("on")], ["reduce", "0", t("off")]], S.reduce ? "1" : "0") + "</div>" +
        '<div class="card stagger"><h3>' + esc(t("session")) + '</h3><p id="sesst"></p><button class="btn" id="out" type="button">' + esc(t("logout")) + "</button></div>");
      document.getElementById("sesst").textContent = document.getElementById("timer").textContent;
      main.querySelectorAll("[data-k]").forEach(function (b) {
        b.addEventListener("click", function () {
          var k = b.getAttribute("data-k"), v = b.getAttribute("data-v");
          if (k === "reduce") S.reduce = v === "1"; else S[k] = v;
          pset(k, v); applyPrefs(); shell(); tick(); route();
        });
      });
      document.getElementById("out").addEventListener("click", function () {
        getCsrf().then(function (tok) { return api("/api/logout", { method: "POST", csrf: tok }); }).then(function () { renderLogin(); });
      });
    },
    about: function (main) {
      page(main, "<h2>" + esc(t("about")) + '</h2><div class="card stagger"><p>' + esc(t("aboutText")) + "</p><ul>" + t("highlights").map(function (h) { return "<li>" + esc(h) + "</li>"; }).join("") + "</ul></div>");
    },
    more: function (main) {
      page(main, "<h2>" + esc(t("more")) + '</h2><div class="list">' + ["results", "events", "health", "school", "settings", "about"].map(function (r) {
        return '<a class="item" href="#/' + r + '"><span class="row">' + icon(r) + esc(t(r)) + "</span><span aria-hidden=\"true\">›</span></a>"; }).join("") + "</div>");
    }
  };

  function cellDetail(main, id) {
    load("/api/data/cells/" + encodeURIComponent(id), function (c) {
      var span = 120;
      page(main, '<p><a href="#/cells">‹ ' + esc(t("back")) + "</a></p><h2>" + esc(f(t("cellOf"), { c: c.name })) + "</h2>" +
        '<div class="card stagger"><div class="row"><span class="big">' + c.score.toFixed(1) + '</span><span class="muted">' + esc(t("score")) + "</span></div>" +
        '<div class="row"><span>' + esc(t("zoom")) + ':</span><div class="seg" role="group" aria-label="' + esc(t("zoom")) + '">' +
        [30, 60, 120].map(function (n) { return '<button type="button" data-z="' + n + '" aria-pressed="' + (n === 120) + '">' + n + "</button>"; }).join("") + "</div></div>" +
        chart("cc", null, t("score")) + "</div>" +
        '<div class="grid">' + c.experiment_items.map(function (e) {
          return '<div class="card stagger"><strong>' + esc(e.name) + '</strong><div class="kv"><span>' + esc(t("score")) + "</span><span>" + e.score.toFixed(1) +
            '</span></div><div class="kv"><span>' + esc(t("dip")) + "</span><span>" + e.dip_pct.toFixed(1) + " %</span></div></div>"; }).join("") + "</div>");
      var el = main.querySelector("#cc");
      function draw(nz, anim) { drawChart(el, [{ pts: c.scores.slice(-nz), color: c.color, label: t("score"), area: true }], { draw: anim }); }
      draw(span, true);
      main.querySelectorAll("[data-z]").forEach(function (b) {
        b.addEventListener("click", function () { main.querySelectorAll("[data-z]").forEach(function (x) { x.setAttribute("aria-pressed", x === b); }); draw(+b.getAttribute("data-z"), true); });
      });
    });
  }

  // ---------------------------------------------------------------- start
  window.addEventListener("hashchange", route);
  applyPrefs();
  var slow = setTimeout(function () {
    var b = document.getElementById("boot"); if (b) b.querySelector("p").textContent = t("waking");
  }, 2500);
  api("/api/me").then(function (r) {
    clearTimeout(slow);
    if (r.status === 200 && r.data && r.data.signed_in) { S.me = r.data; startApp(); } else renderLogin();
  }).catch(function () { clearTimeout(slow); renderLogin(t("unavail")); });
})();
