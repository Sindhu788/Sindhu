/* SINDHU sign-in (login v3). Phase 1: short intro (once per browser session; never with reduced motion).
   Phase 2: the core moves aside and the sign-in card slides in. The form works without the animation. */
(function () {
  "use strict";
  const $ = id => document.getElementById(id);
  const root = document.documentElement;
  const KEY = "sx_intro_done";
  const BOOT = ["Neural core initializing", "Memory lattice mapped", "Data streams 48 / 48 synchronized",
                "Reasoning layer coherent", "Identity check awaiting operator"];
  const INTRO_MS = 5600;
  const reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  let mode = "login", csrf = "", core = null, timers = [], phase = "";

  const narrow = () => window.innerWidth < 820;
  function setPhase(p) { phase = p; root.setAttribute("data-phase", p); }
  function introSeen() { try { return sessionStorage.getItem(KEY) === "1"; } catch (e) { return false; } }
  function markSeen() { try { sessionStorage.setItem(KEY, "1"); } catch (e) { /* private mode */ } }

  // ---------- core animation
  function startCore() {
    if (!window.SXCore) return;
    const cores = navigator.hardwareConcurrency || 8, mem = navigator.deviceMemory || 8;
    try {
      core = window.SXCore.create($("sxCanvas"), { low: cores <= 4 || mem <= 4, still: reduce });
    } catch (e) { core = null; }
  }

  // ---------- phase 1: intro
  function runIntro() {
    setPhase("intro");
    $("sxCard").inert = true;
    if (core) { core.layout("center", true); core.start(); }
    const log = $("sxLog"), bar = $("sxBar");
    BOOT.forEach((line, i) => timers.push(setTimeout(() => {
      const li = document.createElement("li");
      li.textContent = line;
      log.appendChild(li);
    }, 500 + i * 1000)));
    const t0 = performance.now();
    const tick = () => {
      const p = Math.min(1, (performance.now() - t0) / INTRO_MS);
      bar.style.transform = "scaleX(" + p.toFixed(3) + ")";
      $("sxPct").textContent = Math.round(p * 100) + "%";
      if (p < 1) timers.push(setTimeout(tick, 50)); else ready();
    };
    tick();
  }

  function ready() {
    if (phase !== "intro") return;
    setPhase("ready");
    $("sxEnter").focus({ preventScroll: true });
  }

  // ---------- phase 2: sign-in card
  function showLogin(instant) {
    timers.forEach(clearTimeout); timers = [];
    markSeen();
    setPhase("login");
    if (instant) root.setAttribute("data-instant", "1");
    $("sxCard").inert = false;
    if (core) { core.layout(narrow() ? "top" : "side", instant || reduce); core.start(); }
    setTimeout(() => $("sxUser").focus({ preventScroll: true }), instant ? 0 : 450);
  }

  // ---------- form
  async function getCsrf() {
    try { const r = await fetch("/api/auth/csrf", { credentials: "same-origin", cache: "no-store" }); csrf = (await r.json()).csrf || ""; }
    catch (e) { csrf = ""; }
  }
  function showError(msg) { const e = $("sxError"); e.textContent = msg; e.hidden = !msg; }
  function busy(on) {
    const b = $("sxSubmit");
    b.disabled = on;
    b.textContent = on ? (mode === "setup" ? "Creating..." : "Signing in...") : (mode === "setup" ? "Create account" : "Sign in");
    $("sxForm").setAttribute("aria-busy", String(on));
  }
  function setMode(m) {
    mode = m;
    $("sxTitle").textContent = m === "setup" ? "Create account" : "Sign in";
    $("sxConfirmF").hidden = m !== "setup";
    $("sxPass").setAttribute("autocomplete", m === "setup" ? "new-password" : "current-password");
    busy(false);
  }

  async function submit(e) {
    e.preventDefault();
    showError("");
    const username = $("sxUser").value.trim(), password = $("sxPass").value;
    if (!username || !password) { showError("Enter your username and password."); (username ? $("sxPass") : $("sxUser")).focus(); return; }
    if (mode === "setup") {
      if (password.length < 8) { showError("Use at least 8 characters."); return; }
      if (password !== $("sxPass2").value) { showError("The two passwords do not match."); return; }
    }
    busy(true);
    try {
      if (!csrf) await getCsrf();
      const r = await fetch(mode === "setup" ? "/api/auth/setup" : "/api/auth/login", {
        method: "POST", credentials: "same-origin",
        headers: { "Content-Type": "application/json", "X-Login-CSRF": csrf, "X-Login-Soft": "1" },
        body: JSON.stringify({ username, password }) });
      let d = {};
      try { d = await r.json(); } catch (x) { /* not json */ }
      const status = r.ok && d.ok === false ? d.status : r.status;   // a failed sign-in comes back as 200 + ok:false (no console noise)
      if (r.ok && d.ok !== false) {
        if (core) core.stop();
        location.replace("/");
        return;
      }
      const detail = String(d.detail || "");
      const wait = (detail.match(/(\d+)\s*s/) || [])[1];
      if (status === 401) showError("Incorrect username or password.");
      else if (status === 429) showError(wait ? "Too many attempts. Try again in " + wait + " s." : "Too many attempts. Try again later.");
      else if (status === 403) { await getCsrf(); showError(mode === "setup" ? "Not allowed." : "The page was out of date. Press Sign in again."); }
      else showError("The server did not respond. Try again in a minute.");
      $("sxPass").select();
    } catch (err) {
      showError("Cannot reach the server. Check the connection and try again.");
    }
    busy(false);
  }

  function wire() {
    const rev = $("sxReveal");
    rev.addEventListener("click", () => {
      const p = $("sxPass"), show = p.type === "password";
      p.type = show ? "text" : "password";
      rev.textContent = show ? "Hide" : "Show";
      rev.setAttribute("aria-pressed", String(show));
      rev.setAttribute("aria-label", show ? "Hide password" : "Show password");
      p.focus();
    });
    const caps = e => { if (e.getModifierState) $("sxCaps").hidden = !e.getModifierState("CapsLock"); };
    ["sxUser", "sxPass", "sxPass2"].forEach(id => { $(id).addEventListener("keydown", caps); $(id).addEventListener("keyup", caps); });
    $("sxForm").addEventListener("submit", submit);
    $("sxSkip").addEventListener("click", () => showLogin(false));
    $("sxEnter").addEventListener("click", () => showLogin(false));
    document.addEventListener("keydown", e => {
      if (phase === "ready" && e.key === "Enter") { e.preventDefault(); showLogin(false); }
      else if ((phase === "intro" || phase === "ready") && e.key === "Escape") showLogin(false);
    });
    window.addEventListener("resize", () => { if (phase === "login" && core) core.layout(narrow() ? "top" : "side", true); });
    const clock = () => { $("sxClock").textContent = new Date().toISOString().slice(11, 19) + " UTC"; };
    clock(); setInterval(clock, 1000);
    try { $("sxBuild").textContent = JSON.parse($("sx-build").textContent || '""'); } catch (e) { /* none */ }
  }

  async function status() {
    try {
      const d = await (await fetch("/api/auth/status", { credentials: "same-origin", cache: "no-store" })).json();
      if (d.logged_in) { if (core) core.stop(); location.replace("/"); return; }
      setMode(d.configured ? "login" : "setup");
    } catch (e) { setMode("login"); }
  }

  function boot() {
    root.setAttribute("data-motion", reduce ? "reduced" : "full");
    wire();
    startCore();
    if (reduce || introSeen()) showLogin(true); else runIntro();
    status();
    getCsrf();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot); else boot();
})();
