/* SINDHU School pages (Prompt 8, owner only): home / class ladder, exams, teacher mode, report cards, mistakes. Paper trading only. Old UI style.
   Every page has a Hinglish "Ye page kya hai?" box and "?" tips on the terms. The chart page lives in pages_school_chart.js. */
(function () {
  "use strict";
  const S2 = window.S2, esc = S2.esc, icon = S2.icon;
  const num = (v, d) => (v === null || v === undefined || Number.isNaN(Number(v)) ? "--" : Number(v).toFixed(d === undefined ? 2 : d));
  const tip = t => ` <button class="tip" type="button" data-tip="${esc(t)}" aria-label="Ye kya hai?">?</button>`;
  const TABS = [["school", "School"], ["school_chart", "Chart"], ["school_exams", "Exams"], ["school_teacher", "Teacher"], ["school_cards", "Report cards"], ["school_mistakes", "Mistakes"]];
  const VCLS = { PASS: "live", FAIL: "chip-bad", INCONCLUSIVE: "chip-warn", PARTIAL: "chip-warn" };
  const SCLS = { LEARNING: "", EXAM_PASSED: "live", PRACTICE: "chip-warn", JOB: "live", FAILED: "chip-bad", SHADOW: "chip-warn" };
  let TERMS = null;

  S2.schoolTabs = function (active) {
    return TABS.map(t => `<a class="btn sm ${t[0] === active ? "primary" : ""}" href="#/${t[0]}">${t[1]}</a>`).join(" ");
  };
  async function terms() {
    if (!TERMS) { try { TERMS = (await S2.api("/api/school/meta", { timeout: 30000 })).explain.terms || {}; } catch (e) { TERMS = {}; } }
    return TERMS;
  }
  const badge = (v, map) => `<span class="badge ${(map || VCLS)[v] || ""}">${esc(v || "--")}</span>`;
  const head = (active, text) => `<div class="sc-tabs">${S2.schoolTabs(active)}</div><details class="sc-explain"><summary>Ye page kya hai?</summary><p class="t-2">${esc(text)}</p></details>`;
  const fail = (el, e) => { el.innerHTML = `<div class="notice warn">${icon("triangle-alert")}<div>Page load nahi hua: ${esc(e && e.message || e)}. Dobara try karo.</div></div>`; };
  function table(cols, rows, empty) {
    if (!rows || !rows.length) return `<p class="t-hint">${empty}</p>`;
    return `<div class="sc-tw"><table class="tbl"><thead><tr>${cols.map(c => `<th>${c[1]}</th>`).join("")}</tr></thead><tbody>${rows.map(r => `<tr>${cols.map(c => `<td class="${c[2] || ""}">${c[3] ? c[3](r[c[0]], r) : esc(r[c[0]] === null || r[c[0]] === undefined ? "--" : r[c[0]])}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
  }
  const dot = (cls, t) => `<span class="badge ${cls}">${esc(t)}</span>`;

  // ------------------------------------------------------------------ School home
  async function home(el) {
    el.innerHTML = `<p class="t-hint">Load ho raha hai...</p>`;
    let d, T;
    try { [d, T] = await Promise.all([S2.api("/api/school/overview", { timeout: 40000 }), terms()]); } catch (e) { return fail(el, e); }
    const L = d.today_lesson && d.today_lesson.lesson || {};
    el.innerHTML = head("school", d.explain) + `
      <div class="sc-ladder">${d.ladder.map(x => `<div class="card sc-step"><div class="card-b"><div class="stat"><span class="k">${esc(x.status)}</span><span class="v">${x.count}</span><span class="d">${esc(x.help)}</span></div></div></div>`).join("")}</div>
      <div class="notice">${icon("info")}<div>Kaise chalta hai: <strong>concept seekho</strong> (Chart) &rarr; <strong>exam do</strong> (frozen rules, lockbox sirf ek baar) &rarr; pass hua to <strong>SHADOW practice</strong> &rarr; owner ki manzoori se <strong>LAB wallet</strong>. MAIN wallet School se kabhi nahi chhuta. Sab paper trading.</div></div>
      <div class="card"><div class="card-h"><h3>Aaj ka lesson: ${esc(d.today_lesson.concept)}</h3></div><div class="card-b">
        <p><strong>Kya hai:</strong> ${esc(L.what || "")}</p><p><strong>Kaise pehchanta hai:</strong> ${esc(L.how || "")}</p>
        <p><strong>Aam galti:</strong> ${esc(L.mistakes || "")}</p><p><strong>Kyun fail ho sakta hai:</strong> ${esc(L.why_fail || "")}</p></div></div>
      <div class="card"><div class="card-h"><h3>Sab concepts (class ladder)</h3>${tip("Har row ek concept + timeframe hai. Status sirf exam ke result se banta hai; bina exam ke sab LEARNING.")}</div><div class="card-b">
        ${table([["unit", "Concept@TF", "mono"], ["class_no", "Class"], ["status", "Status", "", v => badge(v, SCLS)], ["lockbox", "Lockbox exam", "", (v, r) => v ? badge(v.verdict) : '<span class="t-hint">baaki</span>'], ["licence", "Licence", "", v => Object.keys(v || {}).join(", ") || "--"]], d.units, "Abhi koi concept nahi.")}
        <p class="t-hint">${esc(d.next_exam)}</p></div></div>
      <p class="t-hint">${d.exams_done} / ${d.total_units} units ka lockbox exam ho chuka. Licences: ${d.licences}.</p>`;
  }

  // ------------------------------------------------------------------ Exams
  function metrics(m) {
    if (!m) return "<p class='t-hint'>Koi trade nahi.</p>";
    return `<div class="ds-grid">${[["Trades", m.trades, 0], ["Win %", m.win_pct, 1], ["Profit factor", m.profit_factor, 2], ["Avg R", m.avg_r !== undefined ? m.avg_r : m.expectancy_r, 3], ["Max drawdown (R)", m.max_drawdown_r, 1]].map(x =>
      `<div class="card span-3"><div class="stat"><span class="k">${x[0]}</span><span class="v">${num(x[1], x[2])}</span></div></div>`).join("")}</div>`;
  }
  function kv(o) {
    if (!o || typeof o !== "object") return "<p class='t-hint'>--</p>";
    return `<div class="sc-tw"><table class="tbl"><tbody>${Object.keys(o).map(k => `<tr><td>${esc(k)}</td><td class="mono">${typeof o[k] === "object" && o[k] !== null ? esc(JSON.stringify(o[k])) : esc(typeof o[k] === "number" ? num(o[k], 3) : o[k])}</td></tr>`).join("")}</tbody></table></div>`;
  }
  async function exams(el) {
    el.innerHTML = `<p class="t-hint">Load ho raha hai...</p>`;
    let d;
    try { d = await S2.api("/api/school/exams", { timeout: 40000 }); } catch (e) { return fail(el, e); }
    el.innerHTML = head("school_exams", d.explain) + `
      <div class="notice">${icon("info")}<div>Design exam = seekhne ka period (isse sirf dekha jaata hai). <strong>Lockbox</strong> = chhupa hua period, har frozen concept ke liye sirf EK baar khulta hai. Verdict kam se kam 50 trade par; warna INCONCLUSIVE. Random entry se behtar hona zaroori. ${tip("Random entry: same coin, same side, same stop aur target par 400 random entries. Concept ka average R in random ke 95% se upar ho tabhi PASS.")}</div></div>
      <div class="card"><div class="card-h"><h3>Exam list</h3></div><div class="card-b">${table([["unit", "Unit", "mono"], ["stage", "Stage"], ["attempt", "Attempt"], ["verdict", "Verdict", "", v => badge(v)], ["trades", "Trades", "mono"], ["profit_factor", "PF", "mono", v => num(v)], ["expectancy_r", "Exp R", "mono", v => num(v, 3)], ["random_percentile", "Random pctl", "mono", v => num(v, 1)], ["id", "", "", v => `<button class="btn sm" type="button" data-ex="${esc(v)}">Detail</button>`]], d.exams, "Abhi koi exam result import nahi hua. Exam laptop par chalta hai (python -m school.exam), phir result yahan dikhta hai.")}</div></div>
      <div id="scExDetail"></div>`;
    el.querySelectorAll("[data-ex]").forEach(b => b.addEventListener("click", async () => {
      const box = document.getElementById("scExDetail");
      box.innerHTML = `<p class="t-hint">Load ho raha hai...</p>`;
      try {
        const r = await S2.api("/api/school/exams/" + encodeURIComponent(b.dataset.ex), { timeout: 30000 });
        box.innerHTML = `<div class="card"><div class="card-h"><h3>${esc(r.unit)} - ${esc(r.stage)} ${badge(r.verdict)}</h3></div><div class="card-b">
          <p>${esc(r.why || "")}</p>${r.partial ? '<div class="notice warn">PARTIAL: time cap par ruka, result adhura.</div>' : ""}
          <h4>Metrics</h4>${metrics(r.metrics)}
          <h4>Random entry ke saamne</h4>${kv(r.random)}
          <h4>Buy and hold ke saamne</h4>${kv(r.benchmarks)}
          <h4>Market condition ke hisaab se (licence sirf pass hui condition ko)</h4>${table([["cond", "Condition"], ["trades", "Trades", "mono"], ["profit_factor", "PF", "mono", v => num(v)], ["expectancy_r", "Exp R", "mono", v => num(v, 3)], ["random_percentile", "Random pctl", "mono", v => num(v, 1)], ["waits", "Wait", "mono"], ["waits_correct_pct", "Wait sahi %", "mono", v => num(v, 1)], ["verdict", "Verdict", "", v => badge(v)]], Object.keys(r.conditions || {}).map(k => Object.assign({ cond: k }, r.conditions[k])), "Koi condition data nahi.")}
          <h4>Jawab (Long / Short / Wait)</h4>${kv(Object.assign({}, r.answers || {}, { wait_n: (r.waits || {}).n, wait_sahi_pct: (r.waits || {}).correct_pct }))}
          <p class="t-hint">Frozen: unit ${esc(r.unit_hash || "--")}, period ${esc(r.period || "--")}, lockbox khula ${esc(r.opened_at || "--")}.</p></div></div>`;
        box.scrollIntoView({ behavior: "smooth", block: "start" });
      } catch (e) { box.innerHTML = `<div class="notice warn">Detail nahi mila: ${esc(e.message)}</div>`; }
    }));
  }

  // ------------------------------------------------------------------ Teacher mode
  function mini(t) {
    const cs = t.candles.slice(-120), W = 640, H = 300, P = 28, a = t.ann;
    const hi = Math.max.apply(null, cs.map(c => c[2])), lo = Math.min.apply(null, cs.map(c => c[3]));
    const pr = [hi, lo, a.p0, a.p1].filter(v => v !== null && v !== undefined);
    const y1 = Math.max.apply(null, pr), y0 = Math.min.apply(null, pr), dy = (y1 - y0) || 1, step = (W - 2 * P) / cs.length;
    const Y = v => H - P - (H - 2 * P) * (v - y0) / dy, X = i => P + step * (i + 0.5);
    const idx = tm => { let k = 0; for (let i = 0; i < cs.length; i++) if (cs[i][0] <= tm) k = i; return k; };
    const body = cs.map((c, i) => { const up = c[4] >= c[1]; return `<line x1="${X(i).toFixed(1)}" x2="${X(i).toFixed(1)}" y1="${Y(c[2]).toFixed(1)}" y2="${Y(c[3]).toFixed(1)}" class="${up ? "up" : "dn"}"/><rect x="${(X(i) - step * 0.35).toFixed(1)}" width="${(step * 0.7).toFixed(1)}" y="${Y(Math.max(c[1], c[4])).toFixed(1)}" height="${Math.max(1, Math.abs(Y(c[1]) - Y(c[4]))).toFixed(1)}" class="${up ? "up" : "dn"}"/>`; }).join("");
    const x0 = X(Math.max(0, idx(a.t0))) - step / 2, x1 = a.t1 ? X(idx(a.t1)) : W - P;
    let shape;
    if (a.type === "sr" || a.type === "sweep" || a.type === "regime") shape = `<line x1="${x0.toFixed(1)}" x2="${(W - P).toFixed(1)}" y1="${Y(a.p0).toFixed(1)}" y2="${Y(a.p0).toFixed(1)}" class="ann"/>`;
    else shape = `<rect x="${x0.toFixed(1)}" y="${Y(Math.max(a.p0, a.p1)).toFixed(1)}" width="${Math.max(6, x1 - x0).toFixed(1)}" height="${Math.max(2, Math.abs(Y(a.p0) - Y(a.p1))).toFixed(1)}" class="ann box"/>`;
    return `<svg viewBox="0 0 ${W} ${H}" class="sc-mini" role="img" aria-label="Chart ka example">${body}${shape}<text x="${P}" y="14" class="lbl">${num(y1, 4)}</text><text x="${P}" y="${H - 6}" class="lbl">${num(y0, 4)}</text></svg>`;
  }
  async function teacher(el) {
    const batch = new Date().toISOString().replace(/[-:T]/g, "").slice(0, 12);
    let i = 0, right = 0, wrong = 0, skipped = 0;
    el.innerHTML = head("school_teacher", "Teacher mode: aap SINDHU ke banaye line/box ko Sahi ya Galat mark karte ho (10 charts ek batch mein). Ye sirf concept ko review ke liye flag karta hai; parameters khud nahi badalte. Result ka outcome yahan jaan-boojh kar chhupa hai.") + `<div id="scT"></div><div id="scSum"></div>`;
    const box = document.getElementById("scT");
    async function summary() {
      try {
        const s = await S2.api("/api/school/teacher/summary", { timeout: 20000 });
        const rows = Object.keys(s.agreement).map(k => Object.assign({ concept: k }, s.agreement[k]));
        document.getElementById("scSum").innerHTML = `<div class="card"><div class="card-h"><h3>Aapki agreement (concept ke hisaab se)</h3></div><div class="card-b">${table([["concept", "Concept"], ["right", "Sahi"], ["wrong", "Galat"], ["agreement_pct", "Agreement %", "mono", v => num(v, 1)], ["flag", "Review?", "", v => v ? dot("chip-bad", "review") : "--"]], rows, "Abhi koi mark nahi.")}<p class="t-hint">${esc(s.rule)}</p></div></div>`;
      } catch (e) { /* summary is optional */ }
    }
    async function next() {
      if (i >= 10) { box.innerHTML = `<div class="card"><div class="card-b"><h3>Batch poora (10 / 10)</h3><p>Sahi ${right}, Galat ${wrong}, skip ${skipped}.</p><button class="btn primary" type="button" id="scAgain">Naya batch</button></div></div>`; document.getElementById("scAgain").addEventListener("click", () => teacher(el)); summary(); return; }
      box.innerHTML = `<p class="t-hint">Chart ${i + 1} / 10 load ho raha hai...</p>`;
      let t;
      try { t = await S2.api("/api/school/teacher/task?batch=" + batch + "&i=" + i, { timeout: 60000 }); } catch (e) { return fail(box, e); }
      if (!t.ok) { skipped++; i++; return next(); }
      box.innerHTML = `<div class="card"><div class="card-h"><h3>Chart ${i + 1} / 10: ${esc(t.coin)} ${esc(t.tf)} - ${esc(t.concept)}</h3>${tip("Highlight kiya hua line/box SINDHU ka detect kiya hua " + t.concept + " hai. Sahi = ye ek theek example hai.")}</div><div class="card-b">${mini(t)}
        <p class="t-hint">${esc(t.explain)} (${esc(t.ann.side)}, strength ${num(t.ann.strength, 2)})</p>
        <div class="sc-row"><button class="btn primary" type="button" data-m="right">${icon("check")} Right</button><button class="btn" type="button" data-m="wrong">${icon("x")} Wrong</button><button class="btn" type="button" data-m="skip">Skip</button></div></div></div>`;
      box.querySelectorAll("[data-m]").forEach(b => b.addEventListener("click", async () => {
        const m = b.dataset.m;
        if (m === "skip") skipped++;
        else {
          try { await S2.api("/api/school/teacher/mark", { method: "POST", body: { concept: t.concept, coin: t.coin, tf: t.tf, ann_id: t.ann.id, window_end: String(t.end), mark: m } }); m === "right" ? right++ : wrong++; } catch (e) { S2.toast("Mark save nahi hua: " + e.message, "err"); return; }
        }
        i++; next();
      }));
    }
    summary(); next();
  }

  // ------------------------------------------------------------------ Report cards
  async function cards(el) {
    el.innerHTML = `<p class="t-hint">Load ho raha hai...</p>`;
    let d;
    try { d = await S2.api("/api/school/cards", { timeout: 40000 }); } catch (e) { return fail(el, e); }
    el.innerHTML = head("school_cards", d.explain) + `<div class="sc-cards">${d.cards.map(c => {
      const lb = c.lockbox, lic = Object.keys(c.licence || {});
      return `<div class="card sc-rc"><div class="card-h"><h3>${esc(c.unit)}</h3>${badge(c.status, SCLS)}${c.lab_only ? ' <span class="badge chip-warn">LAB experiment</span>' : ""}</div><div class="card-b">
        <div class="t-hint">Class ${c.class_no} &middot; ${esc(c.status_help || "")}</div>
        <p><strong>Design:</strong> ${c.design ? badge(c.design.verdict) + " " + esc(c.design.why || "") : "baaki"}</p>
        <p><strong>Lockbox:</strong> ${lb ? badge(lb.verdict) + " " + esc(lb.why || "") : "abhi nahi khula"}</p>
        ${lb && lb.metrics ? `<div class="t-hint">${lb.metrics.trades} trades &middot; PF ${num(lb.metrics.profit_factor)} &middot; win ${num(lb.metrics.win_pct, 1)}%</div>` : ""}
        <p><strong>Licence:</strong> ${lic.length ? lic.map(x => dot("live", x)).join(" ") : "koi nahi"}</p>
        <p><strong>Teacher:</strong> ${c.teacher && c.teacher.n ? num(c.teacher.agreement_pct, 0) + "% agree (" + c.teacher.n + " marks)" + (c.teacher.flag ? " " + dot("chip-bad", "review") : "") : "marks nahi"}</p>
        ${(c.mistakes || []).length ? `<p><strong>Top galtiyan:</strong> ${c.mistakes.map(m => esc(m.tag) + " (" + m.losing_trades + ")").join(", ")}</p>` : ""}
        ${c.practice ? `<p><strong>Practice:</strong> ${esc(c.practice.mode)} ${c.practice.wallet_id ? "(wallet " + esc(c.practice.wallet_id) + ")" : ""}</p>` : ""}
        ${lb && lb.verdict === "PASS" ? `<div class="sc-row"><button class="btn sm" type="button" data-pr="shadow" data-u="${esc(c.unit)}">SHADOW practice shuru karo</button>${c.lab_only ? "" : ""}<button class="btn sm" type="button" data-pr="lab" data-u="${esc(c.unit)}">LAB wallet par lagao</button></div>` : '<p class="t-hint">Practice/job tabhi jab lockbox PASS ho.</p>'}
      </div></div>`;
    }).join("")}</div>`;
    el.querySelectorAll("[data-pr]").forEach(b => b.addEventListener("click", async () => {
      const mode = b.dataset.pr, unit = b.dataset.u;
      let wid = "";
      if (mode === "lab") { wid = window.prompt("LAB wallet ka id (Wallets page par dikhta hai). MAIN nahi chalega:") || ""; if (!wid) return; }
      if (!window.confirm((mode === "lab" ? "LAB wallet par lagana: " : "SHADOW practice: ") + unit + ". Sirf paper trading. Pakka?")) return;
      try { await S2.api("/api/school/practice", { method: "POST", body: { unit: unit, mode: mode, wallet_id: wid, confirm: true } }); S2.toast("Save ho gaya."); cards(el); } catch (e) { S2.toast("Nahi hua: " + e.message, "err"); }
    }));
  }

  // ------------------------------------------------------------------ Mistakes
  async function mistakes(el) {
    el.innerHTML = `<p class="t-hint">Load ho raha hai...</p>`;
    let d;
    try { d = await S2.api("/api/school/mistakes", { timeout: 40000 }); } catch (e) { return fail(el, e); }
    const units = Object.keys(d.units || {});
    el.innerHTML = head("school_mistakes", d.explain) + `<div class="notice">${icon("info")}<div>${esc(d.rule)}</div></div>
      <div class="card"><div class="card-h"><h3>Is hafte ki top 3 galtiyan</h3></div><div class="card-b">${table([["unit", "Unit", "mono"], ["tag", "Galti ka tag"], ["losing_trades", "Haari trades", "mono"], ["share_of_losers_pct", "Haari trades mein %", "mono", v => num(v, 1)], ["suggested_rule", "Sujhav (apply nahi hua)"]], d.top3_overall, "Abhi mistakes ka data nahi (exam ke baad banta hai).")}</div></div>
      ${units.map(u => `<div class="card"><div class="card-h"><h3>${esc(u)}</h3></div><div class="card-b">${table([["tag", "Tag"], ["losing_trades", "Haari trades", "mono"], ["share_of_losers_pct", "Haari trades mein %", "mono", v => num(v, 1)], ["suggested_rule", "Sujhav"], ["what_if_design", "What-if (design): rule lagne par", "mono", v => v ? v.trades + " trades, PF " + num(v.profit_factor) + ", exp " + num(v.expectancy_r, 3) : "--"]], d.units[u].all || d.units[u].top3 || [], "Koi tag nahi.")}</div></div>`).join("")}`;
  }

  const wrap = fn => (el, o) => { Promise.resolve(fn(el, o)).catch(e => fail(el, e)); };
  S2.pages.school = { title: "School", crumb: "SINDHU ka school (paper only)", render: wrap(home) };
  S2.pages.school_exams = { title: "School Exams", crumb: "Exam results", render: wrap(exams) };
  S2.pages.school_teacher = { title: "Teacher", crumb: "Right / Wrong marks", render: wrap(teacher) };
  S2.pages.school_cards = { title: "Report cards", crumb: "Concept report cards", render: wrap(cards) };
  S2.pages.school_mistakes = { title: "Mistakes", crumb: "Top galtiyan + sujhav", render: wrap(mistakes) };
})();
