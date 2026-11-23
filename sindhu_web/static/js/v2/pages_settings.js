/* Settings v2 (master plan V2 PG6 / W8 + U10): six groups; every setting has a label, one-line help, unit, valid range and inline
   validation with the SAME rules as the server (/api/v2/settings-schema); each change is saved on its own ("Saved" toast); changes
   that add risk ask first. Secrets (bot token, DATABASE_URL, DASHBOARD_PASSWORD) are never shown or edited here. */
(function () {
  "use strict";
  const S2 = window.S2, esc = S2.esc, icon = S2.icon;

  const GROUPS = [["wallet", "Wallet & Risk"], ["signals", "Signals"], ["data", "Data"], ["notify", "Notifications"], ["security", "Security"], ["mobile", "Mobile app"], ["look", "Appearance"]];
  const PAPER_GROUP = {
    wallet: ["risk_pct_default", "max_open_trades", "max_open_positions_per_coin", "max_portfolio_risk_pct_per_coin", "cooldown_minutes",
             "cooling_off_loss_streak", "cooling_off_hours", "daily_goal_pct"],
    data: ["coin_filter_top_n", "tick_interval_seconds", "lookback_days"],
  };
  const ENUMS = {
    priority_rule: { label: "Which signal wins", help: "when two strategies want the same coin", opts: ["confidence_and_win_rate", "confidence", "win_rate", "profit", "manual"] },
    opposite_signal_policy: { label: "Opposite signal", help: "a new signal against an open position", opts: ["block", "allow", "close_and_reverse"] },
  };
  // differences found by tools/parity_check.py (docs/PARITY.md, master plan A22); owner decides, nothing is synced automatically
  const PARITY = [["coin_filter_top_n", "10", "50"], ["risk_pct_default", "0.5", "1.0"], ["tick_interval_seconds", "30", "60"],
    ["telegram bot token", "not set", "set (Render env)"], ["telegram master_send_enabled", "off", "on (Cloud is the single publisher)"]];

  function rangeText(r) {
    const lo = r.min, hi = r.max;
    if (lo !== null && lo !== undefined && hi !== null && hi !== undefined) return `${lo}-${hi} ${r.unit || ""}`.trim();
    if (lo !== null && lo !== undefined) return `${r.min_inclusive === false ? "above" : "at least"} ${lo} ${r.unit || ""}`.trim();
    return "";
  }
  function validate(r, raw) {
    if (raw === "" || raw === null || raw === undefined) return "Value chahiye";
    const v = Number(raw);
    if (isNaN(v)) return "Number likho";
    if ((r.kind === "int" || r.int) && !Number.isInteger(v)) return "Poora number (decimal nahi)";
    if (r.min !== null && r.min !== undefined && (r.min_inclusive === false ? v <= r.min : v < r.min)) return `Kam se kam ${r.min_inclusive === false ? "above " : ""}${r.min}`;
    if (r.max !== null && r.max !== undefined && v > r.max) return `Zyada se zyada ${r.max}`;
    return null;
  }

  function numberField(id, r, value, onSave) {
    const wrap = S2.h("div", { class: "field-row" });
    const left = S2.h("div", { class: "field" }, S2.h("label", { for: "f_" + id }, r.label), S2.h("span", { class: "help" }, `${r.help || ""}${rangeText(r) ? " · allowed " + rangeText(r) : ""}`));
    const inp = S2.h("input", { class: "input", id: "f_" + id, inputmode: "decimal", value: value === null || value === undefined ? "" : value, "aria-describedby": "e_" + id, autocomplete: "off" });
    const err = S2.h("span", { class: "error", id: "e_" + id, role: "alert" });
    const right = S2.h("div", { class: "field" }, S2.h("div", { class: "input-unit" }, inp, S2.h("span", { class: "unit" }, r.unit || "")), err);
    wrap.appendChild(left); wrap.appendChild(right);
    let last = value;
    const commit = async () => {
      const msg = validate(r, inp.value.trim());
      right.classList.toggle("invalid", !!msg); inp.setAttribute("aria-invalid", msg ? "true" : "false"); err.textContent = msg || "";
      if (msg || Number(inp.value) === Number(last)) return;
      const nv = Number(inp.value);
      if (r.danger_up && Number(last) < nv) {
        const ok = await S2.confirm("Risk barhana hai?", `${r.label}: ${last} -> ${nv} ${r.unit || ""}. This lets the system take more risk. Paper only, but please be sure.`, "Yes, increase", true);
        if (!ok) { inp.value = last; return; }
      }
      try { await onSave(nv); last = nv; S2.toast(`Saved ✓ ${r.label}: ${nv} ${r.unit || ""}`); }
      catch (e) {
        const se = e.data && e.data.detail && e.data.detail.errors ? Object.values(e.data.detail.errors)[0] : e.message;
        right.classList.add("invalid"); err.textContent = "Server: " + se; inp.value = last;
      }
    };
    inp.addEventListener("change", commit);
    inp.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); inp.blur(); } });
    return wrap;
  }
  function toggleField(id, label, help, value, onSave, dangerOn) {
    const wrap = S2.h("div", { class: "field-row" });
    wrap.appendChild(S2.h("div", { class: "field" }, S2.h("span", { class: "field-label", id: "l_" + id }, label), S2.h("span", { class: "help" }, help)));
    const cb = S2.h("input", { type: "checkbox", id: "f_" + id, "aria-labelledby": "l_" + id });
    cb.checked = !!value;
    wrap.appendChild(S2.h("div", {}, S2.h("label", { class: "toggle" }, cb, S2.h("span", { class: "track" }), S2.h("span", { class: "t-2" }, value ? "On" : "Off"))));
    cb.addEventListener("change", async () => {
      const nv = cb.checked;
      if (nv && dangerOn) { const ok = await S2.confirm(dangerOn[0], dangerOn[1], "Turn on", true); if (!ok) { cb.checked = false; return; } }
      try { await onSave(nv); cb.parentNode.lastChild.textContent = nv ? "On" : "Off"; S2.toast(`Saved ✓ ${label}: ${nv ? "on" : "off"}`); }
      catch (e) { cb.checked = !nv; S2.toast("Save failed: " + e.message, "err"); }
    });
    return wrap;
  }
  function selectField(id, def, value, onSave) {
    const wrap = S2.h("div", { class: "field-row" });
    wrap.appendChild(S2.h("div", { class: "field" }, S2.h("label", { for: "f_" + id }, def.label), S2.h("span", { class: "help" }, def.help)));
    const sel = S2.h("select", { class: "select", id: "f_" + id });
    def.opts.forEach(x => { const op = S2.h("option", { value: x }, x.replace(/_/g, " ")); if (x === value) op.selected = true; sel.appendChild(op); });
    wrap.appendChild(S2.h("div", { class: "field" }, sel));
    sel.addEventListener("change", async () => { try { await onSave(sel.value); S2.toast(`Saved ✓ ${def.label}`); } catch (e) { S2.toast("Save failed: " + e.message, "err"); } });
    return wrap;
  }
  function readonlyRow(label, help, valueHtml) {
    return S2.h("div", { class: "field-row" }, S2.h("div", { class: "field" }, S2.h("span", { class: "field-label" }, label), S2.h("span", { class: "help" }, help)),
      S2.h("div", { html: valueHtml }));
  }

  // ---------- Security (master plan V4 U4 / SEC-C): change username + password. Rules mirror sindhu_web/account_security.py.
  // Times: `YYYY-MM-DD HH:MM UTC (HH:MM PKT)`, PKT = UTC+5 (no daylight saving). Uses the shared ds.js helper when it exists.
  function utcPkt(iso) {
    if (!iso) return "--";
    if (S2.fmt && typeof S2.fmt.utcPkt === "function") return S2.fmt.utcPkt(iso);
    const d = new Date(iso); if (isNaN(d)) return String(iso);
    const u = d.toISOString(), p = new Date(d.getTime() + 5 * 3600 * 1000).toISOString();
    return `${u.slice(0, 10)} ${u.slice(11, 16)} UTC (${p.slice(11, 16)} PKT${p.slice(0, 10) !== u.slice(0, 10) ? ", " + p.slice(0, 10) : ""})`;
  }
  const COMMON = new Set(("123456 123456789 12345678 1234567890 12345 1234567 111111 000000 123123 654321 666666 121212 112233 123321 159753 987654321 " +
    "password passw0rd password1 password123 p@ssword p@ssw0rd qwerty qwertyuiop qwerty123 asdfgh asdfghjkl zxcvbnm 1q2w3e4r 1qaz2wsx " +
    "abc123 abcdef abcdefgh iloveyou admin administrator root welcome welcome1 letmein login master monkey dragon football baseball " +
    "sunshine princess shadow superman batman trustno1 freedom whatever starwars hello hello123 secret secret123 changeme default " +
    "pakistan karachi lahore islamabad bismillah allah786 pakistan123 cricket ilovepakistan sindhu sindhupass owner dashboard trading " +
    "crypto bitcoin").split(" "));
  const SEQS = ["abcdefghijklmnopqrstuvwxyz", "0123456789", "qwertyuiopasdfghjklzxcvbnm", "1qaz2wsx3edc4rfv5tgb6yhn7ujm8ik9ol0p"];
  const MIN_LEN = 12;
  function isSeq(s) {
    if (s.length < 4) return false;
    return SEQS.some(q => { const loop = q.repeat(Math.floor(s.length / q.length) + 2); return loop.includes(s) || loop.split("").reverse().join("").includes(s); });
  }
  function isCommon(pw, user) {
    const p = pw.trim().toLowerCase(), core = p.replace(/[^a-z]/g, "");
    if (COMMON.has(p) || (core.length >= 4 && COMMON.has(core))) return true;
    for (const w of COMMON) if (/^[a-z]{5,}$/.test(w) && core.includes(w) && core.length - w.length <= 3) return true;
    if (new Set(p).size <= 2) return true;
    if (isSeq(p.replace(/[^a-z0-9]/g, ""))) return true;
    const u = (user || "").trim().toLowerCase();
    return u.length >= 3 && (p === u || core === u.replace(/[^a-z]/g, ""));
  }
  const LABELS = ["bahut kamzor", "kamzor", "theek", "mazboot", "bahut mazboot"];
  function strength(pw, user) {
    if (!pw) return 0;
    const classes = [/[a-z]/, /[A-Z]/, /[0-9]/, /[^A-Za-z0-9]/].filter(r => r.test(pw)).length;
    let s = (pw.length >= MIN_LEN) + (pw.length >= 16) + (pw.length >= 20) + (classes >= 3) + (classes === 4 && pw.length >= MIN_LEN);
    if (/(.)\1\1/.test(pw)) s -= 1;
    if (new Set(pw).size < pw.length / 3) s -= 1;
    if (pw.length < MIN_LEN || isCommon(pw, user)) s = 0;
    return Math.max(0, Math.min(4, s));
  }
  function meter(score, pw) {
    const colors = ["var(--loss)", "var(--loss)", "var(--warn)", "var(--profit)", "var(--profit)"];
    const bars = [0, 1, 2, 3].map(i => `<span style="flex:1;height:6px;border-radius:3px;background:${pw && i < Math.max(1, score) ? colors[score] : "var(--border, rgba(127,127,127,.25))"}"></span>`).join("");
    return `<div style="display:flex;gap:4px" aria-hidden="true">${bars}</div><span class="help">Taaqat: <strong>${pw ? LABELS[score] : "--"}</strong>${pw && score < 2 ? " (kam se kam 'theek' chahiye)" : ""}</span>`;
  }

  // Prompt 2 P2-8: guest links (owner only). The link and the password are shown ONCE after creating; they are never stored in plain text.
  async function renderGuestLinks(body) {
    const box = S2.h("div", { class: "stack", id: "guestBox" });
    body.appendChild(box);
    let d;
    try { d = await S2.api("/api/guest-links"); }
    catch (e) { box.innerHTML = `<p class="error">Guest links load nahi hue: ${esc(e.message)}</p>`; return; }
    const st = d.status || {}, ttl = (d.options || {}).ttl || ["30m", "1h", "1d"], cap = (d.options || {}).max_uses_cap || 5;
    const TT = { "30m": "30 minute", "1h": "1 ghanta", "1d": "1 din" };
    const SL = { active: "chal raha", expired: "khatam (time)", revoked: "band kiya", locked: "lock (galat password)", used_up: "use ho chuka" };
    const warn = (st.warnings || []).map(w => `<li>${esc(w)}</li>`).join("");
    box.innerHTML = `<h3>Guest links (sirf dekhne ke liye)</h3>
      <p class="t-2">Kisi ko apna dashboard sirf <strong>dekhne</strong> ke liye dikhana ho to yahan se ek temporary link banao. Link ke saath ek alag password milta hai,
        dono <strong>alag alag raaste se</strong> bhejo (jaise link WhatsApp pe, password phone call pe). Guest kuch badal nahi sakta, koi key/setting/log nahi dekh sakta.
        Link time khatam hone par ya tumhare "Band karo" dabane par turant band ho jata hai.</p>
      ${warn ? `<div class="notice"><div><strong>Dhyan:</strong><ul>${warn}</ul>Steps: docs/PRIVATE_ACCESS.md</div></div>` : ""}
      <form id="glForm" class="row" style="gap:8px;flex-wrap:wrap;align-items:end">
        <label>Naam (label)<input id="glLabel" maxlength="60" placeholder="jaise Ali" required></label>
        <label>Kitni der<select id="glTtl">${ttl.map(t => `<option value="${t}">${TT[t] || t}</option>`).join("")}</select></label>
        <label>Kitni baar khul sakta hai<select id="glUses">${Array.from({ length: cap }, (_, i) => `<option>${i + 1}</option>`).join("")}</select></label>
        <button class="btn primary" type="submit">Link banao</button></form>
      <div id="glNew" style="min-width:0;max-width:100%;overflow-wrap:anywhere"></div>
      <h4>Banaye hue links</h4><div id="glList"></div>
      <p><button class="btn danger" id="glRevokeAll" type="button">Sab links band karo</button></p>
      <h4>Guest notices</h4><div id="glNotices" class="t-2"></div>`;
    const mins = s => s >= 3600 ? `${Math.floor(s / 3600)}h ${Math.floor(s % 3600 / 60)}m` : `${Math.floor(s / 60)}m`;
    const paint = d => {                                       // Prompt 3 fix: also called after "Link banao", so the new link shows in the list at once
    box.querySelector("#glList").innerHTML = d.links.length ? `<div style="overflow-x:auto"><table class="table"><tr><th>Naam</th><th>Halat</th><th>Bacha</th><th>Use</th><th>Pehli baar khula</th><th></th></tr>${d.links.map(l =>
      `<tr><td>${esc(l.label)}</td><td>${esc(SL[l.status] || l.status)}</td><td>${l.status === "active" ? mins(l.seconds_left) : "-"}</td><td>${l.uses}/${l.max_uses}</td>
       <td>${esc(l.first_opened_text || "-")}</td><td>${l.status === "active" || l.status === "used_up" ? `<button class="btn" data-rv="${esc(l.id)}">Band karo</button>` : ""}</td></tr>`).join("")}</table></div>` : `<p class="t-2">Abhi koi link nahi.</p>`;
    box.querySelector("#glNotices").innerHTML = (d.notices || []).slice(0, 10).map(n => `<div>${esc(String(n.created_at).slice(0, 16).replace("T", " "))} UTC · ${esc(n.text)}</div>`).join("") || "Koi notice nahi.";
    box.querySelectorAll("[data-rv]").forEach(b => b.addEventListener("click", async () => {
      try { await S2.api(`/api/guest-links/${b.dataset.rv}/revoke`, { method: "POST" }); S2.toast("Link band ✓"); box.remove(); renderGuestLinks(body); }
      catch (e) { S2.toast(e.message); }
    }));
    };
    paint(d);
    box.querySelector("#glRevokeAll").addEventListener("click", async () => {
      if (!confirm("Sab guest links abhi band kar dun?")) return;
      try { const r = await S2.api("/api/guest-links/revoke-all", { method: "POST" }); S2.toast(`${r.revoked} link band ✓`); box.remove(); renderGuestLinks(body); }
      catch (e) { S2.toast(e.message); }
    });
    box.querySelector("#glForm").addEventListener("submit", async e => {
      e.preventDefault();
      try {
        const r = await S2.api("/api/guest-links", { method: "POST", body: { label: box.querySelector("#glLabel").value.trim(), ttl: box.querySelector("#glTtl").value, max_uses: Number(box.querySelector("#glUses").value) } });
        box.querySelector("#glNew").innerHTML = `<div class="notice"><div><strong>Abhi copy karo: ye dobara nahi dikhega.</strong><br>
          Link: <span class="mono" id="glUrl" style="overflow-wrap:anywhere">${esc(r.url)}</span> <button class="btn" type="button" data-cp="glUrl">Copy</button><br>
          Password: <span class="mono" id="glPw">${esc(r.password)}</span> <button class="btn" type="button" data-cp="glPw">Copy</button><br>
          Khatam hoga: ${esc(r.expires_text)} · Khul sakta hai: ${r.max_uses} baar. Dono ko alag alag raaste se bhejo.</div></div>`;
        try { paint(await S2.api("/api/guest-links")); } catch (x) { /* the list refreshes on the next visit */ }
        box.querySelectorAll("[data-cp]").forEach(b => b.addEventListener("click", () => { navigator.clipboard && navigator.clipboard.writeText(document.getElementById(b.dataset.cp).textContent); S2.toast("Copied ✓"); }));
      } catch (err) { S2.toast(err.message); }
    });
  }

  // GRAND2 M1: QA link (owner only). Read-only, 30/60/120 minutes, shown once, hashed in the database.
  async function renderQaLinks(body) {
    const box = S2.h("div", { class: "stack", id: "qaBox" });
    body.appendChild(box);
    let d;
    try { d = await S2.api("/api/qa-links"); }
    catch (e) { box.innerHTML = `<p class="error">QA link load nahi hua: ${esc(e.message)}</p>`; return; }
    const SL = { active: "chal raha", expired: "khatam (time)", revoked: "band kiya" };
    const mins = s => s >= 3600 ? `${Math.floor(s / 3600)}h ${Math.floor(s % 3600 / 60)}m` : `${Math.floor(s / 60)}m`;
    box.innerHTML = `<h3>QA link (check karne ke liye, sirf dekhna)</h3>
      <p class="t-2">Ye kya hai? Ek chhota temporary link jisse <strong>Claude ya koi tester</strong> saare pages dekh sakta hai (Home, Results, School...), lekin
        <strong>kuch badal nahi sakta</strong> (har save/delete/button band) aur koi key, token, password ya Telegram ID nahi dikhta. 30/60/120 minute baad apne aap band.
        Link sirf ek baar dikhta hai; use <code>.qa_link.local</code> file mein paste karo (git mein nahi jati).</p>
      <form id="qaForm" class="row" style="gap:8px;flex-wrap:wrap;align-items:end">
        <label>Kitni der<select id="qaMin">${(d.options || [30, 60, 120]).map(m => `<option value="${m}"${m === 60 ? " selected" : ""}>${m} minute</option>`).join("")}</select></label>
        <button class="btn primary" type="submit">QA link banao</button></form>
      <div id="qaNew" style="min-width:0;max-width:100%;overflow-wrap:anywhere"></div>
      <div id="qaList"></div>`;
    const paint = d => {
      box.querySelector("#qaList").innerHTML = d.links.length ? `<div style="overflow-x:auto"><table class="table"><tr><th>Halat</th><th>Bacha</th><th>Use</th><th>Pehli baar</th><th></th></tr>${d.links.slice(0, 8).map(l =>
        `<tr><td>${esc(SL[l.status] || l.status)}</td><td>${l.status === "active" ? mins(l.seconds_left) : "-"}</td><td>${l.uses}</td><td>${esc(String(l.first_used_at || "-").slice(0, 16).replace("T", " "))}</td>
         <td>${l.status === "active" ? `<button class="btn" data-qr="${esc(l.id)}">Band karo</button>` : ""}</td></tr>`).join("")}</table></div>` : `<p class="t-2">Abhi koi QA link nahi.</p>`;
      box.querySelectorAll("[data-qr]").forEach(b => b.addEventListener("click", async () => {
        try { await S2.api(`/api/qa-links/${b.dataset.qr}/revoke`, { method: "POST" }); S2.toast("QA link band ✓"); paint(await S2.api("/api/qa-links")); }
        catch (e) { S2.toast(e.message); }
      }));
    };
    paint(d);
    box.querySelector("#qaForm").addEventListener("submit", async e => {
      e.preventDefault();
      try {
        const r = await S2.api("/api/qa-links", { method: "POST", body: { minutes: Number(box.querySelector("#qaMin").value) } });
        box.querySelector("#qaNew").innerHTML = `<div class="notice"><div><strong>Abhi copy karo: ye dobara nahi dikhega.</strong><br>
          Link: <span class="mono" id="qaUrl" style="overflow-wrap:anywhere">${esc(r.url)}</span> <button class="btn" type="button" id="qaCp">Copy</button><br>
          ${r.minutes} minute mein khatam. Sirf dekhna, koi badlav nahi.</div></div>`;
        box.querySelector("#qaCp").addEventListener("click", () => { navigator.clipboard && navigator.clipboard.writeText(document.getElementById("qaUrl").textContent); S2.toast("Copied ✓"); });
        try { paint(await S2.api("/api/qa-links")); } catch (x) { /* refreshes next visit */ }
      } catch (err) { S2.toast(err.message); }
    });
  }

  // Mobile P1 E: pair the owner's phone (6-digit code, 5 minutes, single use), list and revoke devices. Paper only, read scope.
  async function renderMobile(body, o) {
    let d;
    try { d = await S2.api("/api/mobile/admin/devices"); }
    catch (e) { body.innerHTML = `<p class="error">Devices load nahi hue: ${esc(e.message)}</p>`; return; }
    if (o.stale()) return;
    const rows = (d.devices || []).map(x => `<tr><td>${esc(x.name)}</td><td class="mono">${esc(x.id)}</td><td>${x.revoked ? '<span class="badge">revoked</span>' : '<span class="badge live">active</span>'}</td>
      <td class="t-hint">${esc((x.last_seen || "").replace("T", " ").slice(0, 16))} UTC</td><td>${x.revoked ? "" : `<button class="btn sm" data-revoke="${esc(x.id)}">Revoke</button>`}</td></tr>`).join("");
    body.innerHTML = `<div class="stack">
      <div class="notice">${icon("lock")}<div><strong>Mobile app jodo / Pair mobile app.</strong> Button dabao, 6 number ka code milega (5 minute, sirf ek baar).
        Phone par SINDHU app kholo aur code likho. App sirf <strong>dekh</strong> sakti hai (read only), kuch badal nahi sakti. Paper only.</div></div>
      <div><button class="btn primary" id="mPair">Pair mobile app</button> <span id="mCode" class="mono" style="font-size:22px;margin-left:12px"></span></div>
      <div class="scroll-x"><table class="tbl dense"><thead><tr><th>Device</th><th>Id</th><th>Status</th><th>Last seen</th><th></th></tr></thead>
        <tbody>${rows || '<tr><td colspan="5" class="t-hint">Abhi koi phone paired nahi.</td></tr>'}</tbody></table></div>
      <p class="t-hint">Telegram se bhi: /devices aur /revoke &lt;id&gt;. Demo mode (Play review): ${d.demo_mode ? '<span class="badge live">ON</span>' : '<span class="badge">OFF</span>'}</p></div>`;
    document.getElementById("mPair").addEventListener("click", async () => {
      try {
        const r = await S2.api("/api/mobile/admin/pair-code", { method: "POST", body: {} });
        document.getElementById("mCode").textContent = r.code + "  (valid till " + r.expires_text + ")";
      } catch (e) { S2.toast(e.message, "err"); }
    });
    body.querySelectorAll("[data-revoke]").forEach(b => b.addEventListener("click", async () => {
      const ok = await S2.confirm("Device hatana hai?", "Ye phone ab kuch nahi dekh payega. Dobara jodne ke liye naya code chahiye.", "Revoke", true);
      if (!ok) return;
      try { await S2.api("/api/mobile/admin/devices/" + encodeURIComponent(b.dataset.revoke) + "/revoke", { method: "POST", body: {} }); S2.toast("Revoked."); S2.route(); }
      catch (e) { S2.toast(e.message, "err"); }
    }));
  }

  async function renderSecurity(body, o) {
    let info;
    try { info = await S2.api("/api/settings/account"); }
    catch (e) { body.innerHTML = `<p class="error">Account info load nahi hui: ${esc(e.message)}</p>`; return; }
    if (o.stale()) return;
    const lock = info.lockout || {};
    const logins = info.logins || [], audit = info.audit || [];
    const EVENT = { password_changed: "Password badla", username_changed: "Username badla", wrong_current_password: "Galat current password",
      change_locked: "Badlav 15 min ke liye band (lockout)" };
    body.innerHTML = `<div class="stack">
      <div class="notice">${icon("lock")}<div><strong>Sign in ke do tareeqe.</strong> 1) Saved account (neeche badal sakte ho).
        2) Recovery: username <span class="mono">owner</span> + Render ka DASHBOARD_PASSWORD ${info.env_recovery_configured ? '<span class="badge live">set</span>' : '<span class="badge">set nahi</span>'}.
        Ye recovery hamesha chalta hai, lockout mein bhi. Account password bhool gaye? Recovery se login karo, phir yahan "Current password" mein DASHBOARD_PASSWORD likh kar naya password rakho.
        Laptop tool: <span class="mono">python -m tools.reset_dashboard_user --list</span>.</div></div>
      ${lock.locked ? `<div class="notice warn">${icon("triangle-alert")}<div>Bahut zyada galat current password. Badlav ${Math.max(1, Math.ceil(lock.wait_s / 60))} minute ke liye band hain. Sign in phir bhi chalta hai.</div></div>` : ""}
      <div class="field-row"><div class="field"><span class="field-label">Account username</span><span class="help">saved account ka naam</span></div>
        <div><span class="mono">${info.has_account ? esc(info.username) : "koi saved account nahi (sirf recovery login)"}</span></div></div>
      <div class="field-row"><div class="field"><span class="field-label">Pichhla login</span><span class="help">waqt aur jagah (IP ka hash, asli IP save nahi hota)</span></div>
        <div>${logins.length ? logins.map((l, i) => `<div class="${i ? "t-hint" : ""}"><span class="mono">${esc(utcPkt(l.at_utc))}</span> · IP#<span class="mono">${esc(l.ip_hash)}</span> · ${l.method === "env" ? "recovery login" : "account"}</div>`).join("") : '<span class="t-2">abhi koi record nahi</span>'}</div></div>

      <form id="unForm" class="stack-sm" style="max-width:440px" autocomplete="off" ${info.has_account ? "" : "hidden"}>
        <h4>Username badlo</h4>
        <div class="field"><label for="unNew">Naya username</label><input class="input" id="unNew" autocomplete="username" required maxlength="32" value="${esc(info.username || "")}"><span class="help">3-32 characters: letters, numbers, . _ -</span></div>
        <div class="field"><label for="unCur">Current password</label><input class="input" id="unCur" type="password" autocomplete="current-password" required></div>
        <div class="field" id="unErrF"><span class="error" id="unErr" role="alert"></span></div>
        <div><button class="btn primary" type="submit">Username save karo</button></div></form>

      <form id="pwForm" class="stack-sm" style="max-width:440px" autocomplete="on">
        <h4>${info.has_account ? "Password badlo" : "Account password rakho"}</h4>
        <input type="text" name="username" autocomplete="username" value="${esc(info.username || "owner")}" hidden>
        <div class="field"><label for="pwCur">Current password</label><input class="input" id="pwCur" type="password" autocomplete="current-password" required></div>
        <div class="field"><label for="pwNew">Naya password</label><input class="input" id="pwNew" type="password" autocomplete="new-password" minlength="${MIN_LEN}" required aria-describedby="pwMeter">
          <span class="help">kam se kam ${MIN_LEN} characters; aam passwords (password123, qwerty...) nahi chalenge. Lamba jumla sabse acha hai.</span></div>
        <div id="pwMeter" aria-live="polite">${meter(0, "")}</div>
        <div class="field"><label for="pwNew2">Naya password dobara</label><input class="input" id="pwNew2" type="password" autocomplete="new-password" required></div>
        <div class="field" id="pwErrF"><span class="error" id="pwErr" role="alert"></span></div>
        <div><button class="btn primary" type="submit">Password save karo</button></div></form>

      <p class="t-hint">Badlav ke baad baaki sab devices/sessions se logout ho jata hai (ye wala chalta rahega). 5 galat current password = 15 minute ka lockout.
        Session ${esc(info.session_idle_hours || 12)} ghante bina use ke khatam ho jata hai.</p>
      <div><h4 style="margin-bottom:6px">Security log (aakhri ${audit.length})</h4>
        ${audit.length ? `<div class="scroll-x" tabindex="0" role="region" aria-label="Security log"><table class="tbl dense"><thead><tr><th>Waqt</th><th>Kya hua</th><th>IP hash</th></tr></thead><tbody>${audit.map(a =>
          `<tr><td class="mono">${esc(utcPkt(a.at_utc))}</td><td>${esc(EVENT[a.event] || a.event)}${a.sessions_signed_out ? ` · ${esc(a.sessions_signed_out)} session logout` : ""}</td><td class="mono">${esc(a.ip_hash)}</td></tr>`).join("")}</tbody></table></div>`
          : '<p class="t-2">abhi koi badlav nahi</p>'}
        <p class="t-hint">Log mein kabhi password ya naya naam nahi likha jata, sirf kya badla.</p></div>
      <div id="totpBox"></div></div>`;

    const user = () => info.username || "owner";
    const pwNew = document.getElementById("pwNew"), pwMeter = document.getElementById("pwMeter");
    pwNew.addEventListener("input", () => { pwMeter.innerHTML = meter(strength(pwNew.value, user()), pwNew.value); });
    const fail = (fid, eid, msg) => { document.getElementById(fid).classList.add("invalid"); document.getElementById(eid).textContent = msg; };
    const clear = (fid, eid) => { document.getElementById(fid).classList.remove("invalid"); document.getElementById(eid).textContent = ""; };

    document.getElementById("pwForm").addEventListener("submit", async e => {
      e.preventDefault();
      const cur = document.getElementById("pwCur").value, nw = pwNew.value, nw2 = document.getElementById("pwNew2").value;
      if (nw.length < MIN_LEN) return fail("pwErrF", "pwErr", `Naya password kam se kam ${MIN_LEN} characters`);
      if (isCommon(nw, user())) return fail("pwErrF", "pwErr", "Ye password bahut aam hai. Koi aur chuno.");
      if (strength(nw, user()) < 2) return fail("pwErrF", "pwErr", "Password kamzor hai. Lamba karo ya letters, number, symbol milao.");
      if (nw !== nw2) return fail("pwErrF", "pwErr", "Dono naye password ek jaise nahi hain");
      try {
        const r = await S2.api("/api/settings/account/password", { method: "POST", body: { current_password: cur, new_password: nw, new_password_confirm: nw2 }, noRedirect: true });
        clear("pwErrF", "pwErr"); e.target.reset();
        S2.toast(`Saved ✓ password badal gaya${r.sessions_signed_out ? ` · ${r.sessions_signed_out} doosre session logout` : ""}`);
        S2.route();
      } catch (err) { fail("pwErrF", "pwErr", err.message); if (err.status === 429) S2.route(); }
    });
    document.getElementById("unForm").addEventListener("submit", async e => {
      e.preventDefault();
      const nu = document.getElementById("unNew").value.trim(), cur = document.getElementById("unCur").value;
      if (!/^[A-Za-z0-9._-]{3,32}$/.test(nu)) return fail("unErrF", "unErr", "Username 3-32 characters: sirf letters, numbers, . _ -");
      try {
        const r = await S2.api("/api/settings/account/username", { method: "POST", body: { current_password: cur, new_username: nu }, noRedirect: true });
        clear("unErrF", "unErr");
        S2.toast(`Saved ✓ username ab: ${r.username}${r.sessions_signed_out ? ` · ${r.sessions_signed_out} doosre session logout` : ""}`);
        S2.route();
      } catch (err) { fail("unErrF", "unErr", err.message); if (err.status === 429) S2.route(); }
    });
    if (S2.renderTotp) S2.renderTotp(document.getElementById("totpBox"));
    await renderGuestLinks(body);
    await renderQaLinks(body);
  }

  async function render(el, o) {
    const [schema, paper, tg, det] = await Promise.all([
      S2.api("/api/v2/settings-schema"), S2.api("/api/paper-trading/settings"),
      S2.api("/api/paper-trading/telegram/settings").catch(() => ({})), S2.api("/health/details").catch(() => ({})),
    ]);
    if (o.stale()) return;
    const savePaper = async (k, v) => S2.api("/api/paper-trading/settings", { method: "POST", body: { [k]: v } });
    const saveWallet = async (k, v) => S2.api("/api/wallet/settings", { method: "POST", body: { [k]: v } });
    const saveTg = async (k, v) => S2.api("/api/paper-trading/telegram/settings", { method: "POST", body: { [k]: v } });
    const current = o.q.g || "wallet";
    el.innerHTML = `<div class="ds-grid"><nav class="span-3" aria-label="Settings groups"><div class="card" style="padding:6px">${GROUPS.map(([id, lbl]) =>
      `<a class="btn ghost set-nav" href="#/settings?g=${id}" ${id === current ? 'aria-current="page"' : ""}>${esc(lbl)}</a>`).join("")}</div>
      <div class="card" style="margin-top:12px"><div class="card-h"><h3>Local vs Cloud</h3></div><div class="card-b" style="font-size:12px">
        <p class="t-2" style="margin-bottom:8px">Settings that differ (parity check). Change them on the side you want; nothing syncs by itself.</p>
        <div class="scroll-x" tabindex="0" role="region" aria-label="Local vs Cloud settings"><table class="tbl dense"><thead><tr><th>Setting</th><th>Local</th><th>Cloud</th></tr></thead><tbody>${PARITY.map(p => `<tr><td>${esc(p[0])}</td><td class="mono">${esc(p[1])}</td><td class="mono">${esc(p[2])}</td></tr>`).join("")}</tbody></table></div>
        <p class="t-hint" style="margin-top:8px">This server: config hash <span class="mono">${esc(det.config_hash || "--")}</span></p></div></div></nav>
      <section class="span-9"><div class="card"><div class="card-h"><h3 id="sgTitle"></h3></div><div class="card-b" id="sgBody"></div></div></section></div>`;
    document.getElementById("sgTitle").textContent = (GROUPS.find(g => g[0] === current) || GROUPS[0])[1];
    const body = document.getElementById("sgBody");
    const P = schema.paper || {};
    if (current === "wallet") {
      body.appendChild(S2.h("p", { class: "t-hint", style: "margin-bottom:4px" }, "MAIN_WALLET ($100 paper). Limits can be made stricter at any time; looser values ask first."));
      for (const [k, r] of Object.entries(schema.wallet || {})) body.appendChild(numberField("w_" + k, r, (schema.wallet_values || {})[k], v => saveWallet(k, v)));
      body.appendChild(S2.h("h4", { style: "margin:20px 0 4px" }, "Research books (every strategy's own paper book)"));
      for (const k of PAPER_GROUP.wallet) if (P[k]) body.appendChild(numberField(k, Object.assign({ danger_up: (schema.danger_fields || []).includes(k) }, P[k]), paper[k], v => savePaper(k, v)));
      body.appendChild(readonlyRow("Kill switch", "stops every new paper entry; open positions keep their stops", `<span class="t-2">Use the button in the top bar.</span>`));
      body.appendChild(readonlyRow("Same-coin cap, Wilson 25, Evolution 100, freshness, drawdown breaker", "fixed safety gates", `<span class="badge">fixed in code</span>`));
    } else if (current === "signals") {
      for (const [k, def] of Object.entries(ENUMS)) body.appendChild(selectField(k, def, paper[k], v => savePaper(k, v)));
      body.appendChild(readonlyRow("Public signals", "automatic Telegram signals to the public channel",
        det.config_summary && det.config_summary.telegram && det.config_summary.telegram.public_signals_allowed
          ? `<span class="badge live">ON</span> <span class="t-hint">set by SINDHU_PUBLIC_SIGNALS on Render</span>`
          : `<span class="badge">OFF</span> <span class="t-hint">only the owner can turn this on: Render env SINDHU_PUBLIC_SIGNALS=1 (OWNER_TODO)</span>`));
      body.appendChild(readonlyRow("Who may publish", "only Profitable and Challenge groups; FAILED strategies never", `<span class="mono">${esc(tg.channel_group_filter || "profitable_challenge")}</span> <span class="badge">fixed</span>`));
      if ("auto_send_enabled" in tg) body.appendChild(toggleField("tg_auto", "Auto-send signals", "send qualifying signals without asking", tg.auto_send_enabled, v => saveTg("auto_send_enabled", v),
        ["Auto-send on?", "Qualifying signals will be sent automatically (public signals still need the Render switch)."]));
      if ("min_confidence_pct_to_send" in tg) body.appendChild(numberField("tg_conf", { label: "Minimum confidence to send", help: "lower = more signals", unit: "%", min: 0, max: 100 }, tg.min_confidence_pct_to_send, v => saveTg("min_confidence_pct_to_send", v)));
      if ("rate_limit_per_hour" in tg) body.appendChild(numberField("tg_rate", { label: "Max signals per hour", help: "rate limit", unit: "per h", min: 1, max: 60, int: true, danger_up: true }, tg.rate_limit_per_hour, v => saveTg("rate_limit_per_hour", v)));
    } else if (current === "data") {
      for (const k of PAPER_GROUP.data) if (P[k]) body.appendChild(numberField(k, P[k], paper[k], v => savePaper(k, v)));
      const c = det.candles;
      body.appendChild(readonlyRow("Candle source", "where prices come from", c ? `<span class="mono">live exchange (OKX), in memory only</span>` : `<span class="mono">local database</span>`));
    } else if (current === "notify") {
      const t = (det.config_summary || {}).telegram || {};
      body.appendChild(readonlyRow("Telegram bot", "token lives in Render env only", t.bot_token_set ? `<span class="badge live">configured</span>` : `<span class="badge">not set</span>`));
      body.appendChild(readonlyRow("Owner chat (alerts, commands)", "OWNER_CHAT_ID on Render", `<span class="t-2">${tg.personal_chat_id_set || tg.personal_chat_id ? "set" : "not set: see OWNER_TODO step OWNER_CHAT_ID"}</span>`));
      if ("silent_hours_enabled" in tg) body.appendChild(toggleField("tg_silent", "Silent hours", `no messages ${tg.silent_hours_start_utc || "--"}-${tg.silent_hours_end_utc || "--"} UTC`, tg.silent_hours_enabled, v => saveTg("silent_hours_enabled", v)));
      if ("send_close_followups" in tg) body.appendChild(toggleField("tg_follow", "Close follow-ups", "send a message when a signalled trade closes", tg.send_close_followups, v => saveTg("send_close_followups", v)));
    } else if (current === "security") {
      await renderSecurity(body, o);
    } else if (current === "mobile") {
      await renderMobile(body, o);
    } else if (current === "look") {
      const seg = S2.h("div", { class: "segmented", role: "group", "aria-label": "Theme" });
      ["dark", "light"].forEach(t => {
        const b = S2.h("button", { type: "button", "aria-pressed": String(document.documentElement.getAttribute("data-theme") === t) }, t === "dark" ? "Dark (graphite)" : "Light (paper)");
        b.addEventListener("click", () => { document.getElementById("themeBtn").click(); S2.route(); }); seg.appendChild(b);
      });
      body.appendChild(S2.h("div", { class: "field-row" }, S2.h("div", { class: "field" }, S2.h("span", { class: "field-label" }, "Theme"), S2.h("span", { class: "help" }, "remembered on this device")), S2.h("div", {}, seg)));
      body.appendChild(readonlyRow("Motion", "follows your system 'reduce motion' setting", `<span class="t-2">${matchMedia("(prefers-reduced-motion: reduce)").matches ? "reduced" : "normal"}</span>`));
      body.appendChild(readonlyRow("Keyboard", "Ctrl/⌘+K opens the command palette, ? shows shortcuts", `<span class="kbd">Ctrl</span> <span class="kbd">K</span>`));
    }
  }

  S2.pages.settings = { title: "Settings", crumb: "Wallet, signals, data, security", render };
})();
