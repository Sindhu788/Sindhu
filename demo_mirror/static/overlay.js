/* DEMO overlay (external file so it works under a strict CSP). The server is the real enforcement (every write answers 403,
   every data endpoint is empty, the browser may only talk to this origin); this file only makes that visible. */
(function () {
  "use strict";
  var BANNER = "DEMO - sirf dekhne ke liye, real data/real paisa nahi";
  var NOTE = "Demo - yahan data nahi dikhta";
  var TIP = "Demo - sirf dekhne ke liye";
  // buttons whose job is to change something; matched on their visible text (MAIN's markup is not modified)
  var WRITE = /^(start|stop|save|apply|create|delete|revoke|approve|activate|deactivate|unpause|switch|submit|send|pair|generate|add|reset|change|rename|set|enable|disable|restore|run|analy[sz]e|mark|new|remove|confirm|kill|unpause|pause|archive|revoke|publish|backup)\b/i;
  var KEEP = /^(sign in|log ?out|sign out|refresh|close|cancel|ok|next|back|show|hide|more|dark|light|english|hinglish|en|hi)\b/i;

  function once() {
    if (document.querySelector(".demo-banner")) return;
    var b = document.createElement("div"); b.className = "demo-banner"; b.setAttribute("role", "note"); b.textContent = BANNER;
    document.body.insertBefore(b, document.body.firstChild); document.body.classList.add("demo-on");
    var n = document.createElement("div"); n.className = "demo-note"; n.textContent = NOTE; n.setAttribute("aria-hidden", "true"); document.body.appendChild(n);
  }

  function lockInputs() {                                   // settings fields would only ever show 0 / blank: make them visibly read-only
    var f = document.querySelectorAll("input[type=number]:not([disabled]), input[type=password]:not(#sxPass):not(#sxPass2), textarea:not([disabled])");
    for (var i = 0; i < f.length; i++) { f[i].disabled = true; f[i].title = TIP; f[i].classList.add("demo-disabled"); }
  }

  function mark(root) {
    lockInputs();
    var btns = (root || document).querySelectorAll("button:not(.demo-disabled)");
    for (var i = 0; i < btns.length; i++) {
      var el = btns[i], t = (el.textContent || "").trim();
      if (!t || KEEP.test(t) || !WRITE.test(t) || el.closest(".demo-banner, .sx-panel, form#sxForm")) continue;
      el.classList.add("demo-disabled"); el.setAttribute("aria-disabled", "true"); el.title = TIP;
      el.addEventListener("click", function (e) { e.preventDefault(); e.stopImmediatePropagation(); }, true);
    }
  }

  // the browser may talk to this origin only (the server's CSP also enforces this); a live-market page then shows its own offline state
  var realFetch = window.fetch;
  if (realFetch) window.fetch = function (input, init) {
    try { var u = new URL(typeof input === "string" ? input : input.url, location.href); if (u.origin !== location.origin) return Promise.reject(new TypeError("Demo: external requests are blocked")); } catch (e) {}
    return realFetch.apply(this, arguments);
  };
  var RealWS = window.WebSocket;
  if (RealWS) window.WebSocket = function (url) {
    var same = false;
    try { same = new URL(url, location.href).host === location.host; } catch (e) {}
    if (!same) throw new DOMException("Demo: external connections are blocked", "SecurityError");
    // the demo has no live log socket: an inert, closed socket (the old dashboard then shows its own "offline" state)
    var sock = { readyState: 3, url: String(url), close: function () {}, send: function () {}, addEventListener: function () {}, removeEventListener: function () {}, onclose: null, onerror: null, onopen: null, onmessage: null };
    setTimeout(function () { if (typeof sock.onclose === "function") sock.onclose({ code: 1006, reason: "demo", wasClean: false }); }, 30000);
    return sock;
  };
  window.WebSocket.CONNECTING = 0; window.WebSocket.OPEN = 1; window.WebSocket.CLOSING = 2; window.WebSocket.CLOSED = 3;

  function start() {
    once(); mark(document);
    var queued = false;
    new MutationObserver(function () {                     // any change: re-scan once per frame (covers a button added on its own or inside a new block)
      if (queued) return; queued = true;
      requestAnimationFrame(function () { queued = false; mark(document); });
    }).observe(document.body, { childList: true, subtree: true });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
