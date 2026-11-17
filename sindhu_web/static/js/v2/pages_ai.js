/* GRAND2 AI pages (owner only, PAPER ONLY, opinion only): chart image analysis, scoreboard, AI daily report.
   No key set -> a calm "AI key not set" state. Nothing here places a trade or changes a setting. */
(function () {
  "use strict";
  const S2 = window.S2, esc = S2.esc, icon = S2.icon;
  const explain = t => `<details class="sc-explain" open><summary>Ye page kya hai?</summary><p class="t-2">${t}</p></details>`;

  async function aichart(el, o) {
    const [st, sb, rep, meta] = await Promise.all([S2.api("/api/g2/ai/status"), S2.api("/api/g2/ai/scoreboard", { timeout: 60000 }).catch(() => null),
      S2.api("/api/g2/ai/report").catch(() => null), S2.api("/api/school/meta").catch(() => ({ coins: ["BTCUSDT", "ETHUSDT"], timeframes: ["1h", "4h", "1d"] }))]);
    if (o.stale()) return;
    el.innerHTML = `${explain("Apne chart ka screenshot upload karo, coin aur timeframe chuno. AI Long/Short/Wait ki <strong>raay</strong> deta hai (entry, stop, target, wajah) aur saath mein SINDHU ke apne School detectors ki raay dikhata hai: agree ya disagree. Ye sirf opinion hai, paper only, koi trade nahi lagta. Screenshot ke andar likha koi bhi text sirf data maana jata hai, hukm nahi.")}
      ${st.configured ? "" : `<div class="notice">${icon("info")}<div><strong>AI key set nahi hai.</strong> ${esc(st.note)}</div></div>`}
      <div class="card"><div class="card-h"><h3>Chart image</h3><span class="t-hint">${st.configured ? esc(st.provider) + " · aaj " + st.calls_today + " / " + st.daily_cap : "off"}</span></div><div class="card-b">
        <div class="row" style="gap:8px;flex-wrap:wrap;align-items:end">
          <label>Coin<select class="inp" id="aiCoin">${(meta.coins || []).map(c => `<option>${esc(c)}</option>`).join("")}</select></label>
          <label>Timeframe<select class="inp" id="aiTf">${(meta.timeframes || ["1h", "4h", "1d"]).map(c => `<option${c === "4h" ? " selected" : ""}>${esc(c)}</option>`).join("")}</select></label>
          <label>Screenshot (PNG/JPEG, 4 MB tak)<input type="file" id="aiFile" accept="image/png,image/jpeg"></label>
          <button class="btn primary" type="button" id="aiGo"${st.configured ? "" : " disabled"}>Analyse karo</button></div>
        <div id="aiOut" style="margin-top:12px"></div></div></div>
      <div class="card"><div class="card-h"><h3>AI ka daily report</h3><span class="t-hint">${rep ? esc(rep.source) : ""}</span></div><div class="card-b"><p style="white-space:pre-wrap">${rep ? esc(rep.text) : "--"}</p></div></div>
      <div class="card"><div class="card-h"><h3>Scoreboard</h3></div><div class="card-b">${sb ? `<p><strong>${esc(sb.verdict)}</strong></p>
        <p class="t-2">Analyses ${sb.analyses} · resolved ${sb.resolved} · target pehle ${sb.hits} · hit rate ${sb.hit_rate === null ? "--" : sb.hit_rate + " %"} · random coin-flip ${sb.random_hit_rate === null ? "--" : sb.random_hit_rate + " %"} · School se agree ${sb.agree_with_school}</p>` : "--"}</div></div>`;
    const go = document.getElementById("aiGo");
    if (!go) return;
    go.addEventListener("click", async () => {
      const f = document.getElementById("aiFile").files[0], out = document.getElementById("aiOut");
      if (!f) { out.innerHTML = `<p class="error">Pehle screenshot chuno.</p>`; return; }
      if (f.size > 4 * 1024 * 1024) { out.innerHTML = `<p class="error">File 4 MB se badi hai.</p>`; return; }
      out.innerHTML = `<span class="sk h-160"></span>`;
      const b64 = await new Promise((res, rej) => { const r = new FileReader(); r.onload = () => res(String(r.result).split(",")[1] || ""); r.onerror = rej; r.readAsDataURL(f); });
      try {
        const d = await S2.api("/api/g2/ai/analyze", { method: "POST", timeout: 90000, body: { coin: document.getElementById("aiCoin").value, tf: document.getElementById("aiTf").value, image_b64: b64 } });
        if (!d.ok) { out.innerHTML = `<div class="notice"><div>${esc(d.note || d.state)}</div></div>`; return; }
        out.innerHTML = `<div class="ds-grid"><div class="card span-6"><div class="card-h"><h3>AI ki raay: ${esc(d.ai.direction)}</h3></div><div class="card-b"><dl class="kv"><dt>Entry</dt><dd>${esc(d.ai.entry ?? "--")}</dd><dt>Stop</dt><dd>${esc(d.ai.stop ?? "--")}</dd><dt>Target</dt><dd>${esc(d.ai.target ?? "--")}</dd></dl>
          ${(d.ai.reasons || []).map(x => `<p class="t-2">• ${esc(x)}</p>`).join("")}</div></div>
          <div class="card span-6"><div class="card-h"><h3>SINDHU School: ${esc(d.school.direction)}</h3><span class="badge ${d.agree ? "live" : "chip-warn"}">${d.agree ? "agree" : "disagree"}</span></div><div class="card-b"><p class="t-2">School ka regime detector isi coin/timeframe par (closed candles).</p></div></div></div>
          <p class="t-hint">${esc(d.label)}</p>`;
      } catch (e) { out.innerHTML = `<p class="error">${esc(e.message)}</p>`; }
    });
  }
  S2.pages.aichart = { title: "AI chart opinion", crumb: "Screenshot upload, sirf raay", render: aichart };

  // Home card: today's AI/template report (cached, no AI call from Home)
  S2.homeAiReport = async function (host) {
    try { const r = await S2.api("/api/g2/ai/report"); host.innerHTML = `<div class="card-h"><h3>Aaj ka report</h3><span class="t-hint">${esc(r.source)}</span></div><div class="card-b"><p style="white-space:pre-wrap">${esc(r.text)}</p></div>`; }
    catch (e) { host.innerHTML = ""; }
  };
})();
