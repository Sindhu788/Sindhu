/* GGM web pages (owner only, PAPER ONLY). Home: R6 edge card + P1 performance strip. Pages: scorecard (R1/R2), prereg (R4), scoreboard (R5),
   leaderboard (T5), heatmap (T9), tools = risk of ruin (T6) + position size (T7), tradereplay (T4), execution (T2/T3/T1).
   MAIN, LAB and the forward test are always separate rows. Every number is after fees. < 30 trades -> "Data kam hai". API: /api/v6/ggm/* */
(function () {
  "use strict";
  const S2 = window.S2, esc = S2.esc, icon = S2.icon, F = S2.fmt;
  const A = p => S2.api("/api/v6/ggm" + p, { timeout: 30000 });
  const z = v => (v === null || v === undefined || isNaN(v) ? v : (Math.abs(Number(v)) < 0.005 ? 0 : Number(v)));
  const pct = (v, d) => (v === null || v === undefined || isNaN(v) ? "--" : F.signedPct(z(v), d === undefined ? 2 : d));
  const usd = v => (v === null || v === undefined || isNaN(v) ? "--" : F.signedMoney(z(v)));
  const num = (v, d) => (v === null || v === undefined || isNaN(v) ? "--" : F.num(v, d === undefined ? 2 : d));
  const cls = v => (v >= 0.005 ? "up" : v <= -0.005 ? "down" : "");
  const FEW = `<span class="badge chip-warn" title="Fewer than 30 trades">Data kam hai</span>`;
  const NOTE_SEP = `<p class="t-hint">MAIN, LAB aur forward test hamesha alag; inhe kabhi jod kar ek number nahi banaya jata. Sab numbers fees ke baad. Paper trading only.</p>`;
  const tbl = (head, rows) => `<div class="tbl-wrap lw-tw"><table class="tbl dense"><thead><tr>${head.map(h => `<th class="${h[1] || ""}">${esc(h[0])}</th>`).join("")}</tr></thead><tbody>${rows.join("")}</tbody></table></div>`;

  // ------------------------------------------------------------------ Home: edge card + performance strip
  S2.ggmHome = async function (host, o) {
    if (!host) return;
    host.innerHTML = `<div class="card ggm-edge" id="ggmEdge">${S2.skeleton(2)}</div><div class="card ggm-perf" id="ggmPerf">${S2.skeleton(3)}</div>`;
    try {
      const e = await A("/edge");
      if (o && o.stale()) return;
      document.getElementById("ggmEdge").innerHTML = `<div class="card-b ggm-edge-b">
        <div><span class="k">Pass strategies</span><strong class="mono">${e.passing}/${e.total}</strong></div>
        <div><span class="k">Forward test</span><strong class="mono">day ${e.forward_day || 0}/${e.forward_days_total}</strong><span class="t-hint">${pct(e.forward_return_pct)} vs BTC ${pct(e.forward_btc_pct)}</span></div>
        <div><span class="k">LAB (fees ke baad)</span><strong class="mono ${cls(e.lab_after_fees_pct)}">${pct(e.lab_after_fees_pct, 3)}</strong></div>
        <div><span class="k">Aakhri scan</span><strong class="mono">${e.last_scan_at ? esc(S2.fmt.ago ? S2.fmt.ago(e.last_scan_at) : e.last_scan_at) : "--"}</strong><span class="t-hint">${e.last_scan_at ? esc(S2.fmt.time ? S2.fmt.time(e.last_scan_at) : "") : "engine ne abhi scan poora nahi kiya"}</span></div>
        <a class="btn sm" href="#/scorecard">${icon("list")}Scorecard</a></div>`;
    } catch (err) { document.getElementById("ggmEdge").innerHTML = `<div class="card-b t-hint">Edge card: ${esc(err.message)}</div>`; }
    try {
      const p = await A("/performance");
      if (o && o.stale()) return;
      let period = "7d";
      try { period = sessionStorage.getItem("ggmPeriod") || "7d"; } catch (e2) { /* storage blocked */ }
      const draw = () => {
        const cell = (k, pr) => {
          if (!pr) return `--`;
          if (k === "FORWARD") return `<strong class="${cls(pr.ret_pct)}">${pct(pr.ret_pct)}</strong><div class="t-hint">BTC ${pct(pr.btc_pct)} &middot; ${pr.arrow === "up" ? "&#9650;" : pr.arrow === "down" ? "&#9660;" : "="} ${pct(pr.delta)}</div>`;
          const ar = a => (a === "up" ? `<span class="up" aria-label="up">&#9650;</span>` : a === "down" ? `<span class="down" aria-label="down">&#9660;</span>` : a === "flat" ? `<span aria-label="same">=</span>` : `<span class="t-3" title="pichhle period mein data nahi">&ndash;</span>`);
          return `<strong class="${cls(pr.net_pnl)}">${usd(pr.net_pnl)}</strong> <span class="t-hint">(${pct(pr.ret_pct)})</span>
            <div class="t-hint">${pr.trades} trades &middot; PF ${num(pr.pf)} &middot; DD ${num(pr.max_dd_pct)}%</div>
            <div class="ggm-cmp t-hint">Win % <strong>${pr.win_pct === null ? "--" : num(pr.win_pct, 1) + "%"}</strong> ${ar(pr.win_arrow)} <span>(pehle ${pr.prev_win_pct === null || pr.prev_win_pct === undefined ? "--" : num(pr.prev_win_pct, 1) + "%"})</span>
              &middot; PnL ${ar(pr.arrow)} <span>(${usd(pr.delta)})</span>
              &middot; RR <strong>${num(pr.rr)}</strong> ${ar(pr.rr_arrow)} <span>(pehle ${num(pr.prev_rr)})</span></div>
            <div class="t-hint">vs BTC ${pct(pr.vs_btc_pct)} &middot; arrow = pichhle barabar period se</div>${pr.few ? FEW : ""}`;
        };
        const rows = p.rows.map(r => `<div class="ggm-row"><div class="ggm-row-h">${esc(r.label)}${r.books ? `<div class="t-hint" style="font-weight:400">Shamil: ${esc(r.books)}</div>` : ""}</div><div class="ggm-row-b">${cell(r.row, r.periods[period])}</div>` +
          (r.wallets ? `<details class="ggm-sub"><summary>Har LAB wallet</summary><ul class="ggm-wl">${r.wallets.map(w => { const x = w.periods[period] || {};
            return `<li><span class="mono">${esc(w.wallet_id)}</span><span class="${cls(x.net_pnl)}">${usd(x.net_pnl)}</span><span class="t-hint">${x.trades || 0} trades</span>${x.few ? FEW : ""}</li>`; }).join("")}</ul></details>` : "") + `</div>`);
        document.getElementById("ggmPerf").innerHTML = `<div class="card-h"><h3>Performance (fees ke baad)</h3>
          <div class="lw-range" role="group" aria-label="Period">${p.periods.map(x => `<button class="btn sm ${x.id === period ? "on" : ""}" type="button" data-pp="${x.id}" aria-pressed="${x.id === period}">${esc(x.label)}</button>`).join("")}</div></div>
          <div class="card-b ggm-rows">${rows.join("")}</div><div class="card-b">${NOTE_SEP}${p.btc_available ? "" : `<p class="t-hint">BTC data abhi nahi mila (Kraken).</p>`}</div>`;
        host.querySelectorAll("[data-pp]").forEach(b => b.addEventListener("click", () => { period = b.dataset.pp; try { sessionStorage.setItem("ggmPeriod", period); } catch (e3) { /* ignore */ } draw(); }));
      };
      draw();
    } catch (err) { document.getElementById("ggmPerf").innerHTML = `<div class="card-b t-hint">Performance: ${esc(err.message)}</div>`; }
  };

  // ------------------------------------------------------------------ R1 / R2 scorecard
  async function scorecard(el, o) {
    o.actions.innerHTML = `<a class="btn sm" href="#/prereg">${icon("file-text")}Pre-registration</a>`;
    const s = await A("/scorecard");
    if (o.stale()) return;
    const head = [["#"], ["Strategy"], ["TF"], ["Verdict"], ["Trades", "num"], ["Win %", "num"], ["Fees se pehle", "num"], ["Fees ke baad", "num"], ["Avg RR", "num"], ["PF", "num"], ["Max DD", "num"], ["Sharpe", "num"], ["vs BTC", "num"], ["DSR", "num"]];
    const row = (r, i) => { const b = r.before, a = r.after; return `<tr><td>${i + 1}</td><td class="wrap">${esc(r.name)}</td><td>${esc(r.timeframe)}</td><td>${S2.badge(r.verdict === "FAIL" ? "FAILED" : "INSUFFICIENT", r.verdict)}</td>
      <td class="num">${a.trades ?? a.rebalances ?? "--"}</td><td class="num">${num(a.win_pct, 1)}</td><td class="num ${cls(b.total_pct)}">${pct(b.total_pct)}</td><td class="num ${cls(a.total_pct)}">${pct(a.total_pct)}</td>
      <td class="num">${num(a.avg_rr)}</td><td class="num">${num(a.pf)}</td><td class="num">${num(a.max_dd_pct)}%</td><td class="num">${num(a.sharpe)}</td><td class="num">${pct(a.vs_btc_pct)}</td><td class="num">${num(a.dsr, 3)}</td></tr>`; };
    el.innerHTML = `<div class="notice warn">${icon("info")}<div><strong>Report only.</strong> ${esc(s.note)}</div></div>
      <h2 class="rs-h">Pass: ${s.passing} / ${s.total}</h2><p class="t-hint">Fees ke baad = har taraf ${esc(s.fee_rule)}. Do group alag window par hain; group ke andar hi compare karein. Bana: ${esc(s.generated_utc)} UTC.</p>
      <div class="card"><div class="card-h"><h3>Daily-allocation (S-A-vt, S43, S44)</h3><span class="t-hint">din ke hisaab se win % / RR / PF</span></div><div class="card-b flush">${tbl(head, s.daily.map(row))}</div></div>
      <div class="card"><div class="card-h"><h3>42 library strategies</h3><span class="t-hint">best &rarr; worst fees ke baad</span></div><div class="card-b flush">${tbl(head, s.library.map(row))}</div></div>
      <div class="card"><div class="card-h"><h3>Fee-killers (fees se pehle plus, baad mein minus)</h3><span class="t-hint">${s.fee_killers.length}</span></div><div class="card-b flush">${tbl([["Strategy"], ["TF"], ["Pehle", "num"], ["Baad", "num"], ["Fees (% capital)", "num"], ["Fees = munafe ka", "num"]],
        s.fee_killers.map(k => `<tr><td class="wrap">${esc(k.name)}</td><td>${esc(k.timeframe)}</td><td class="num up">${pct(k.before_pct)}</td><td class="num down">${pct(k.after_pct)}</td><td class="num">${num(k.fees_pct)}%</td><td class="num">${num(k.fees_x_gross, 1)}x</td></tr>`))}</div></div>
      <div class="card"><div class="card-h"><h3>Timeframe ke hisaab se (library)</h3></div><div class="card-b flush">${tbl([["TF"], ["Strategies", "num"], ["Plus (pehle)", "num"], ["Plus (baad)", "num"], ["Fee-killed", "num"], ["Avg fees", "num"]],
        Object.keys(s.by_timeframe).map(t => { const g = s.by_timeframe[t]; return `<tr><td>${esc(t)}</td><td class="num">${g.strategies}</td><td class="num">${g.positive_before}</td><td class="num">${g.positive_after}</td><td class="num">${g.fee_killed}</td><td class="num">${num(g.avg_fees_pct)}%</td></tr>`; }))}</div></div>`;
  }

  // ------------------------------------------------------------------ R4 pre-registration
  async function prereg(el, o) {
    const d = await A("/prereg");
    if (o.stale()) return;
    const f = (k, label, area, val) => `<label class="field">${esc(label)}${area ? `<textarea class="textarea" id="pr_${k}" rows="4">${esc(val || "")}</textarea>` : `<input class="input" id="pr_${k}" value="${esc(val || "")}">`}</label>`;
    el.innerHTML = `<div class="notice">${icon("info")}<div><strong>Pehle likho, phir data dekho.</strong> Hypothesis aur rules yahan save hote hi badal nahi sakte (commit hash + SHA-256 ke saath). Badlav = nayi pre-registration.</div></div>
      <div class="card"><div class="card-h"><h3>Nayi pre-registration</h3></div><div class="card-b lw-form">
        ${f("title", "Title (5-120)")}${f("hypothesis", "Hypothesis (kya sach hona chahiye, kyun)", true)}${f("rules", "Rules (entry, exit, size: itne saaf ki koi aur bhi same code likh de)", true)}
        ${f("universe", "Universe (coins)", false, d.defaults.universe)}${f("timeframe", "Timeframe", false, d.defaults.timeframe)}${f("data_window", "Data window", false, d.defaults.data_window)}
        ${f("costs", "Costs", false, d.defaults.costs)}${f("pass_criteria", "Pass criteria (standard bar)", true, d.standard_bar)}
        <div class="notice err" id="prErr" role="alert" hidden></div>
        <div><button class="btn primary" id="prSave" type="button">${icon("lock")}Save (hamesha ke liye)</button></div></div></div>
      <div class="card"><div class="card-h"><h3>Saved</h3><span class="t-hint">${d.items.length}</span></div><div class="card-b flush">${d.items.length ? tbl([["Id"], ["Title"], ["Status"], ["Bana"], ["Commit"], ["Hash"], [""]],
        d.items.map(p => `<tr><td class="mono">${esc(p.id)}</td><td class="wrap">${esc(p.title)}</td><td>${esc(p.status)}</td><td>${esc(S2.tz.time(p.created_at))}</td><td class="mono">${esc(String(p.code_commit).slice(0, 8))}</td>
          <td class="mono">${esc(p.content_sha256.slice(0, 12))} ${p.verified ? "&#10003;" : "&#9888;"}</td><td><a class="btn sm" href="/api/v6/ggm/prereg/${encodeURIComponent(p.id)}.md" download>${icon("download")}md</a></td></tr>`)) : `<p class="t-hint" style="padding:12px">Abhi koi nahi.</p>`}</div></div>`;
    document.getElementById("prSave").addEventListener("click", async () => {
      const body = { confirm: true };
      ["title", "hypothesis", "rules", "universe", "timeframe", "data_window", "costs", "pass_criteria"].forEach(k => { body[k] = document.getElementById("pr_" + k).value.trim(); });
      const err = document.getElementById("prErr");
      if (body.title.length < 5 || body.hypothesis.length < 20 || body.rules.length < 20) { err.hidden = false; err.textContent = "Title kam se kam 5, hypothesis aur rules kam se kam 20 characters."; return; }
      if (!(await S2.confirm("Pre-registration save karein?", "Save ke baad ye kabhi edit nahi hogi. Pakka?", "Haan, save", false))) return;
      try { await S2.api("/api/v6/ggm/prereg", { method: "POST", body }); S2.toast("Save ho gayi."); S2.route(); }
      catch (e) { err.hidden = false; err.textContent = "Save nahi hui: " + e.message; }
    });
  }

  // ------------------------------------------------------------------ R5 scoreboard
  async function scoreboard(el, o) {
    const d = await A("/scoreboard");
    if (o.stale()) return;
    const months = Object.keys(d.saved || {}).sort().reverse();
    const box = sb => `<pre class="mono report-text">${esc(sb.text)}</pre>`;
    el.innerHTML = `<p class="t-hint">Har mahine ki 1 tareekh ko apne aap banta hai aur Telegram par aata hai. Paper only; ye koi salah nahi.</p>
      <div class="card"><div class="card-h"><h3>Is mahine ab tak (${esc(d.current_month_so_far.month)})</h3><a class="btn sm" href="/api/v6/ggm/scoreboard/${esc(d.current_month_so_far.month)}.pdf" download>${icon("download")}PDF</a></div><div class="card-b">${box(d.current_month_so_far)}</div></div>
      ${months.map(m => `<div class="card"><div class="card-h"><h3>${esc(m)}</h3><a class="btn sm" href="/api/v6/ggm/scoreboard/${esc(m)}.pdf" download>${icon("download")}PDF</a></div><div class="card-b">${box(d.saved[m])}</div></div>`).join("") || `<p class="t-hint">Abhi koi mahina poora nahi hua.</p>`}`;
  }

  // ------------------------------------------------------------------ T5 leaderboard
  async function leaderboard(el, o) {
    const d = await A("/leaderboard");
    if (o.stale()) return;
    let win = "30d";
    const draw = () => {
      const rows = d.windows[win] || [];
      el.innerHTML = `<div class="notice warn">${icon("info")}<div>${esc(d.note)}</div></div>
        <div class="lw-range" role="group">${["7d", "30d", "90d"].map(w => `<button class="btn sm ${w === win ? "on" : ""}" data-w="${w}" type="button">${w}</button>`).join("")}</div>
        <div class="card"><div class="card-b flush">${rows.length ? tbl([["#"], ["Source"], ["Strategy"], ["Trades", "num"], ["Win %", "num"], ["Net P&L", "num"], ["RR", "num"], ["PF", "num"], ["Max DD", "num"], [""]],
          rows.map((r, i) => `<tr><td>${i + 1}</td><td>${esc(r.source)}</td><td class="wrap">${esc(d.names[r.strategy_id] || r.strategy_id)}</td><td class="num">${r.trades}</td><td class="num">${num(r.win_pct, 1)}</td>
            <td class="num ${cls(r.net_pnl)}">${usd(r.net_pnl)}</td><td class="num">${num(r.rr)}</td><td class="num">${num(r.pf)}</td><td class="num">${num(r.max_dd_pct)}%</td><td>${r.few ? FEW : ""}</td></tr>`)) : `<p class="t-hint" style="padding:12px">Is window mein koi band paper trade nahi.</p>`}</div></div>${NOTE_SEP}`;
      el.querySelectorAll("[data-w]").forEach(b => b.addEventListener("click", () => { win = b.dataset.w; draw(); }));
    };
    draw();
  }

  // ------------------------------------------------------------------ T9 heatmap
  async function heatmap(el, o) {
    const d = await A("/heatmap");
    if (o.stale()) return;
    const months = Array.from(new Set(d.rows.flatMap(r => Object.keys(r.months || {})))).sort();
    const shade = v => { if (v === null || v === undefined) return ""; const a = Math.min(1, Math.abs(v) / 5); return v >= 0 ? `ggm-hm-up" style="--a:${a.toFixed(2)}` : `ggm-hm-dn" style="--a:${a.toFixed(2)}`; };
    el.innerHTML = `<p class="t-hint">Har mahine ka return (fees ke baad). Rang jitna gehra, utna bada. ${esc(d.few_hi)} jahan &#9888; hai.</p>
      <div class="card"><div class="card-b flush">${months.length ? tbl([["Wallet"]].concat(months.map(m => [m, "num"])).concat([["Streaks"]]),
        d.rows.map(r => `<tr><th scope="row">${esc(r.label)}</th>${months.map(m => { const c = (r.months || {})[m]; return c ? `<td class="num ggm-hm ${shade(c.ret_pct)}">${pct(c.ret_pct)}${c.few ? " &#9888;" : ""}</td>` : `<td class="num t-hint">&middot;</td>`; }).join("")}
          <td>${r.streaks ? `jeet ${r.streaks.longest_win} / haar ${r.streaks.longest_loss} (abhi ${r.streaks.current > 0 ? "+" : ""}${r.streaks.current})` : "--"}</td></tr>`)) : `<p class="t-hint" style="padding:12px">Abhi koi mahina nahi.</p>`}</div></div>${NOTE_SEP}`;
  }

  // ------------------------------------------------------------------ T6 + T7 tools
  async function tools(el) {
    const v = id => encodeURIComponent(document.getElementById(id).value.trim());
    el.innerHTML = `<div class="ds-grid">
      <div class="card span-6"><div class="card-h"><h3>Position size calculator (spot)</h3></div><div class="card-b lw-form">
        <label class="field">Account (USD)<input class="input" id="psA" type="number" inputmode="decimal" value="100"></label>
        <label class="field">Risk % (default 1, max 2)<input class="input" id="psR" type="number" inputmode="decimal" value="1" min="0.1" max="2" step="0.1"></label>
        <label class="field">Entry price<input class="input" id="psE" type="number" inputmode="decimal" value="100"></label>
        <label class="field">Stop price<input class="input" id="psS" type="number" inputmode="decimal" value="95"></label>
        <button class="btn primary" id="psGo" type="button">Hisaab karo</button><div id="psOut" aria-live="polite"></div>
        <p class="t-hint">Sirf spot, koi leverage nahi. Ye paper planning hai, salah nahi.</p></div></div>
      <div class="card span-6"><div class="card-h"><h3>Risk of ruin (Monte Carlo)</h3></div><div class="card-b lw-form">
        <label class="field">Win %<input class="input" id="rrW" type="number" value="40"></label>
        <label class="field">Average jeet (R)<input class="input" id="rrAW" type="number" value="2" step="0.1"></label>
        <label class="field">Average haar (R)<input class="input" id="rrAL" type="number" value="1" step="0.1"></label>
        <label class="field">Risk per trade %<input class="input" id="rrR" type="number" value="1" step="0.1"></label>
        <label class="field">Trades<input class="input" id="rrN" type="number" value="200"></label>
        <label class="field">Ya strategy id (kam se kam 10 paper trades; stop 2 % maana jata hai)<input class="input" id="rrS" placeholder="optional"></label>
        <button class="btn primary" id="rrGo" type="button">Simulate</button><div id="rrOut" aria-live="polite"></div></div></div></div>`;
    document.getElementById("psGo").addEventListener("click", async () => {
      const q = `?account=${v("psA")}&risk_pct=${v("psR")}&entry=${v("psE")}&stop=${v("psS")}`;
      try { const r = await A("/position-size" + q); document.getElementById("psOut").innerHTML = `<p><strong>${num(r.qty, 6)}</strong> coins = ${F.money(r.notional)}; stop par nuksan ${F.money(r.risk_usd)} (${num(r.stop_distance_pct)}% door); aane-jaane ka kharcha ~${F.money(r.round_trip_costs)}${r.capped_by_account ? ". <strong>Account se zyada nahi khareed sakte, isliye size kam kiya.</strong>" : ""}</p>`; }
      catch (e) { document.getElementById("psOut").innerHTML = `<p class="down">${esc(e.message)}</p>`; }
    });
    document.getElementById("rrGo").addEventListener("click", async () => {
      const sid = v("rrS");
      const q = `?win_pct=${v("rrW")}&avg_win_r=${v("rrAW")}&avg_loss_r=${v("rrAL")}&risk_pct=${v("rrR")}&n_trades=${v("rrN")}` + (sid ? `&strategy_id=${sid}` : "");
      const out = document.getElementById("rrOut"); out.innerHTML = S2.skeleton(2);
      try { const r = await A("/ruin" + q); out.innerHTML = `<p><strong>${num(r.p_dd50_pct, 1)}%</strong> raaston mein 50 % drawdown aaya (${r.paths} raaste, ${r.n_trades} trades, risk ${num(r.risk_pct)}%).</p>
          <p class="t-hint">Median aakhri equity x${num(r.median_final_x, 3)}; bura 5 % x${num(r.p5_final_x, 3)}; median max DD ${num(r.median_max_dd_pct)}%. ${esc(r.source)}. ${esc(r.note)}</p>`; }
      catch (e) { out.innerHTML = `<p class="down">${esc(e.message)}</p>`; }
    });
  }

  // ------------------------------------------------------------------ T4 trade replay
  async function tradereplay(el, o) {
    const id = o.q.id || "";
    o.actions.innerHTML = `<form id="trF" class="lw-pick-bar"><input class="input" id="trId" placeholder="trade id (jaise LW-... ya LP-...)" value="${esc(id)}"><button class="btn sm" type="submit">Kholo</button></form>`;
    document.getElementById("trF").addEventListener("submit", e => { e.preventDefault(); location.hash = "#/tradereplay?id=" + encodeURIComponent(document.getElementById("trId").value.trim()); });
    if (!id) { el.innerHTML = `<p class="t-hint">Trade id daalo, ya LAB wallet ke "Band trades" se "Replay" dabao.</p>`; return; }
    const r = await A("/replay/" + encodeURIComponent(id));
    if (o.stale()) return;
    const W = 720, H = 300, P = 40, c = r.candles || [];
    let chart = `<p class="t-hint">Candles nahi mile (exchange se data nahi aaya). Trade ki details neeche hain.</p>`;
    if (c.length > 1) {
      const lo = Math.min.apply(null, c.map(x => x.l).concat([r.stop_loss || Infinity, r.entry_price])), hi = Math.max.apply(null, c.map(x => x.h).concat([r.take_profit || -Infinity, r.entry_price]));
      const X = i => P + (W - 2 * P) * i / (c.length - 1), Y = v => H - P - (H - 2 * P) * (v - lo) / ((hi - lo) || 1);
      const ti = t => { const d = S2.tz.toDate(t); let best = 0; c.forEach((x, i) => { if (Math.abs(S2.tz.toDate(x.t) - d) < Math.abs(S2.tz.toDate(c[best].t) - d)) best = i; }); return best; };
      const line = (v, k, lbl) => (v ? `<line x1="${P}" x2="${W - P}" y1="${Y(v)}" y2="${Y(v)}" class="ggm-${k}"/><text x="${W - P + 2}" y="${Y(v) + 3}" class="lbl">${lbl}</text>` : "");
      const ei = ti(r.opened_at), xi = r.closed_at ? ti(r.closed_at) : null;
      chart = `<svg viewBox="0 0 ${W} ${H}" class="wi-chart" role="img" aria-label="Trade replay">${c.map((x, i) => `<line x1="${X(i)}" x2="${X(i)}" y1="${Y(x.h)}" y2="${Y(x.l)}" class="${x.c >= x.o ? "ggm-cu" : "ggm-cd"}"/>`).join("")}
        ${line(r.stop_loss, "stop", "SL")}${line(r.take_profit, "tp", "TP")}${line(r.entry_price, "entry", "E")}
        <circle cx="${X(ei)}" cy="${Y(r.entry_price)}" r="5" class="ggm-in"/>${xi !== null && r.exit_price ? `<circle cx="${X(xi)}" cy="${Y(r.exit_price)}" r="5" class="ggm-out"/>` : ""}</svg>`;
    }
    el.innerHTML = `<div class="card"><div class="card-h"><h3>${esc(r.symbol)} &middot; ${esc(r.side)} &middot; ${esc(r.timeframe)}</h3><span class="t-hint">${esc(r.source)} ${esc(r.wallet_id || "")}</span></div><div class="card-b">${chart}
      <dl class="kv"><dt>Entry</dt><dd>${F.price(r.entry_price)} &middot; ${esc(S2.tz.time(r.opened_at))}</dd><dt>Exit</dt><dd>${F.price(r.exit_price)} &middot; ${esc(S2.tz.time(r.closed_at))}</dd>
      <dt>Stop / target</dt><dd>${F.price(r.stop_loss)} / ${F.price(r.take_profit)}</dd><dt>P&amp;L (fees ke baad)</dt><dd class="${cls(r.pnl)}">${usd(r.pnl)}</dd>
      <dt>Kyun khola</dt><dd>${esc(r.entry_reason || "--")}</dd><dt>Kyun band</dt><dd>${esc(r.exit_reason || "--")}</dd><dt>Strategy</dt><dd class="mono">${esc(r.strategy_id || "--")}</dd></dl>
      <p class="t-hint">${esc(r.note)}</p></div></div>`;
  }

  // ------------------------------------------------------------------ T2 / T3 / T1
  async function execution(el, o) {
    const [q, s, pv] = await Promise.all([A("/execution"), A("/shadow-real"), A("/paper-vs-live")]);
    if (o.stale()) return;
    el.innerHTML = `<div class="card"><div class="card-h"><h3>Execution quality (model vs paper fill)</h3>${q.alert ? `<span class="badge chip-bad">Alert</span>` : `<span class="badge chip-ok">OK</span>`}</div><div class="card-b">
        <p class="t-hint">Aakhri 20 fills ka average farq: ${num(q.avg_deviation_pp_last20, 4)} percentage points (had: ${q.tolerance_pp}). ${esc(q.note)}</p></div>
        <div class="card-b flush">${q.rows.length ? tbl([["Wallet"], ["Coin"], ["Band"], ["Slippage (asal / model)", "num"], ["Fee (asal / model)", "num"]], q.rows.slice(0, 50).map(r => `<tr><td class="mono">${esc(r.wallet_id)}</td><td>${esc(r.symbol)}</td><td>${esc(S2.tz.time(r.closed_at))}</td><td class="num">${num(r.slippage_obs_pct, 3)}% / ${r.slippage_model_pct}%</td><td class="num">${num(r.fee_obs_pct, 3)}% / ${r.fee_model_pct}%</td></tr>`)) : `<p class="t-hint" style="padding:12px">Abhi koi fill nahi.</p>`}</div></div>
      <div class="card"><div class="card-h"><h3>Shadow: agar asli hota</h3><span class="t-hint">paper ${usd(s.paper_total)} &rarr; asli andaza ${usd(s.if_real_total)}</span></div><div class="card-b"><p class="t-hint">${esc(s.note)} ${esc(s.assumption)}</p></div>
        <div class="card-b flush">${s.rows.length ? tbl([["Wallet"], ["Coin"], ["Band"], ["Paper P&L", "num"], ["Asli cost/side", "num"], ["Asli andaza", "num"], [""]], s.rows.slice(0, 50).map(r => `<tr><td class="mono">${esc(r.wallet_id)}</td><td>${esc(r.symbol)}</td><td>${esc(S2.tz.time(r.closed_at))}</td><td class="num ${cls(r.paper_pnl)}">${usd(r.paper_pnl)}</td><td class="num">${num(r.real_cost_per_side_pct, 3)}%</td><td class="num ${cls(r.if_real_pnl)}">${usd(r.if_real_pnl)}</td><td><a class="btn sm" href="#/tradereplay?id=${encodeURIComponent(r.id)}">Replay</a></td></tr>`)) : `<p class="t-hint" style="padding:12px">Abhi koi band trade nahi.</p>`}</div></div>
      <div class="card"><div class="card-h"><h3>Paper vs live</h3><span class="badge">${pv.enabled ? "on" : "off"}</span></div><div class="card-b"><p><strong>${esc(pv.status)}</strong> (${esc(pv.mode)})</p><p class="t-hint">${esc(pv.note)}</p></div></div>`;
  }

  // ------------------------------------------------------------------ W8 alerts & errors + W9 restore drill
  async function alerts(el, o) {
    o.actions.innerHTML = `<button class="btn sm" id="alRef" type="button">${icon("refresh-cw")}Refresh</button>`;
    document.getElementById("alRef").onclick = () => S2.route();
    const [d, bk] = await Promise.all([A("/alerts"), A("/backup").catch(() => null)]);
    if (o.stale()) return;
    let kind = "all";
    const LV = { bad: "chip-bad", warn: "chip-warn", ok: "chip-ok", info: "chip-unknown" };
    const draw = () => {
      const items = d.items.filter(e => kind === "all" || e.kind === kind);
      el.innerHTML = `<p class="t-hint">Saare alerts, errors, data ki gadbad, catch-up, decay aur circuit breaker ek jagah. Paper only.</p>
        <div class="lw-range" role="group" aria-label="Filter">${["all"].concat(Object.keys(d.counts)).map(k => `<button class="btn sm ${k === kind ? "on" : ""}" type="button" data-k="${esc(k)}">${esc(k)}${k === "all" ? "" : ` (${d.counts[k]})`}</button>`).join("")}</div>
        <div class="card"><div class="card-b flush">${items.length ? tbl([["Kab"], ["Kya"], ["Status"], ["Matlab"]], items.map(e => `<tr><td>${esc(S2.tz.time(e.at))}</td>
          <td class="wrap"><strong>${esc(e.title)}</strong>${e.detail && e.detail !== e.title ? `<div class="t-hint">${esc(e.detail.slice(0, 300))}</div>` : ""}</td>
          <td><span class="badge chip ${LV[e.level] || ""}">${esc(e.status)}</span></td><td class="wrap t-hint">${esc(e.explain_hi)}</td></tr>`)) : `<p class="t-hint" style="padding:12px">Koi alert nahi.</p>`}</div></div>
        <div class="card"><div class="card-h"><h3>Backup + restore drill</h3></div><div class="card-b">
          <p class="t-hint">${bk ? esc(bk.schedule) + ". " + esc(bk.drill_method) : "Backup status nahi mila."}</p>
          <p>Aakhri backup: <span class="mono">${esc(bk && bk.last_backup ? (bk.last_backup.id || "") + " " + S2.tz.time(bk.last_backup.created_at || bk.last_backup.at) : "--")}</span>
            &middot; aakhri drill: <span class="mono">${esc(bk && bk.last_drill ? (bk.last_drill.ok ? "OK" : "PROBLEM") + " " + S2.tz.time(bk.last_drill.at) : "--")}</span></p>
          <button class="btn sm" id="alDrill" type="button">${icon("database")}Restore drill abhi chalao</button> <span id="alDrillOut" aria-live="polite"></span></div></div>`;
      el.querySelectorAll("[data-k]").forEach(b => b.addEventListener("click", () => { kind = b.dataset.k; draw(); }));
      document.getElementById("alDrill").addEventListener("click", async () => {
        if (!(await S2.confirm("Restore drill chalayein?", "Aakhri backup ek alag (scratch) database mein load hoga aur gina jayega. Live data ko kuch nahi hota.", "Haan, chalao", false))) return;
        const out = document.getElementById("alDrillOut"); out.textContent = "chal raha hai...";
        try { const r = await S2.api("/api/v6/ggm/restore-drill", { method: "POST", body: { confirm: true }, timeout: 120000 }); out.textContent = (r.result.ok ? "OK: " : "PROBLEM: ") + r.result.tables + " tables check hue."; }
        catch (e) { out.textContent = "Nahi hua: " + e.message; }
      });
    };
    draw();
  }

  S2.pages.alerts = { title: "Alerts & Errors", crumb: "Sab alerts, errors, catch-ups ek jagah", render: alerts };
  S2.pages.scorecard = { title: "Scorecard", crumb: "Research: har strategy, fees se pehle aur baad", render: scorecard };
  S2.pages.prereg = { title: "Pre-registration", crumb: "Research: pehle rules, phir data", render: prereg };
  S2.pages.scoreboard = { title: "Edge scoreboard", crumb: "Research: har mahine ka 1 page", render: scoreboard };
  S2.pages.leaderboard = { title: "Leaderboard", crumb: "Paper trades 7 / 30 / 90 din, salah nahi", render: leaderboard };
  S2.pages.heatmap = { title: "Monthly heatmap", crumb: "Har wallet ka mahina-war nateeja", render: heatmap };
  S2.pages.tools = { title: "Risk tools", crumb: "Position size + risk of ruin (paper planning)", render: tools };
  S2.pages.tradereplay = { title: "Trade replay", crumb: "Paper trade chart par", render: tradereplay };
  S2.pages.execution = { title: "Execution quality", crumb: "Model vs fill, shadow asli costs", render: execution };
})();
