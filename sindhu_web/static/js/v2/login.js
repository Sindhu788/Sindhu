/* SINDHU sign-in (login v4). First view: the core sphere in the centre. "Sign in" (top right) slides a glass panel in from the right;
   the core moves aside behind it. Esc / the close button / a click outside closes it. The form works without the animation or JS styling. */
(function () {
  "use strict";
  const $ = id => document.getElementById(id);
  const root = document.documentElement;
  const reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  let mode = "login", csrf = "", core = null, open = false;

  // ---------- core backdrop
  function startCore() {
    if (!window.SXCore) return;
    const cores = navigator.hardwareConcurrency || 8, mem = navigator.deviceMemory || 8;
    try {
      core = window.SXCore.create($("sxCanvas"), { low: cores <= 4 || mem <= 4, still: reduce });
      core.layout("center", true);
      core.start();
    } catch (e) { core = null; }
  }

  // ---------- panel
  function focusables() {
    return Array.from($("sxCard").querySelectorAll("button, input, [href], [tabindex]:not([tabindex='-1'])"))
      .filter(el => !el.disabled && !el.closest("[hidden]") && el.offsetParent !== null);
  }
  function openPanel() {
    if (open) return;
    open = true;
    const card = $("sxCard");
    card.inert = false; card.removeAttribute("aria-hidden");
    root.setAttribute("data-panel", "open");
    $("sxOpen").setAttribute("aria-expanded", "true");
    if (core) core.layout("side", reduce);
    requestAnimationFrame(() => $("sxUser").focus({ preventScroll: true }));
  }
  function closePanel() {
    if (!open) return;
    open = false;
    const card = $("sxCard");
    card.inert = true; card.setAttribute("aria-hidden", "true");
    root.setAttribute("data-panel", "closed");
    $("sxOpen").setAttribute("aria-expanded", "false");
    if (core) core.layout("center", reduce);
    $("sxOpen").focus({ preventScroll: true });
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
      if (r.ok && d.ok !== false) {                                    // success: the brain brightens once, then the app opens (<= 600 ms)
        if (core && core.flash && !reduce) {
          core.flash(); document.documentElement.setAttribute("data-leave", "1");
          setTimeout(() => { if (core) core.stop(); location.replace("/"); }, 360);
        } else { if (core) core.stop(); location.replace("/"); }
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
    $("sxOpen").addEventListener("click", openPanel);
    $("sxClose").addEventListener("click", closePanel);
    $("sxScrim").addEventListener("click", closePanel);
    const lost = $("sxLost");
    lost.addEventListener("click", () => {
      const note = $("sxLostNote"), show = note.hidden;
      note.hidden = !show;
      lost.setAttribute("aria-expanded", String(show));
    });
    document.addEventListener("keydown", e => {
      if (!open) return;
      if (e.key === "Escape") { e.preventDefault(); closePanel(); return; }
      if (e.key !== "Tab") return;
      const f = focusables();                                    // keep Tab inside the open panel
      if (!f.length) return;
      const first = f[0], lastEl = f[f.length - 1];
      if (!$("sxCard").contains(document.activeElement)) { e.preventDefault(); first.focus(); }
      else if (e.shiftKey && document.activeElement === first) { e.preventDefault(); lastEl.focus(); }
      else if (!e.shiftKey && document.activeElement === lastEl) { e.preventDefault(); first.focus(); }
    });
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
    root.setAttribute("data-js", "1");
    root.setAttribute("data-motion", reduce ? "reduced" : "full");
    root.setAttribute("data-panel", "closed");
    const card = $("sxCard");
    card.inert = true; card.setAttribute("aria-hidden", "true");
    wire();
    startCore();
    status();
    getCsrf();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot); else boot();
})();
