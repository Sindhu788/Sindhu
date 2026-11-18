/* P13 Portfolio Lab (owner only, PAPER ONLY, record only): S-A-vt shadow tracker + P12/P13 verdicts. Never places an order. */
(function () {
  "use strict";
  const S2 = window.S2, esc = S2.esc, icon = S2.icon;
  const pct = (v, d) => v === null || v === undefined || isNaN(v) ? "--" : (v * 100).toFixed(d === undefined ? 1 : d) + " %";
  const num = (v, d) => v === null || v === undefined || isNaN(v) ? "--" : Number(v).toFixed(d === undefined ? 2 : d);
  const help = (t, body) => `<details class="sc-explain"><summary>${esc(t)}</summary><p class="t-2">${body}</p></details>`;
  const NAMES = { SAVT: "S-A-vt (vol-target trend)", SA: "S-A (plain trend)", BTCBH: "BTC buy-and-hold" };

  async function lab(el, o) {
    const d = await S2.api("/api/p13/lab", { timeout: 30000 });
    if (o.stale()) return;
    const keys = Object.keys(d.tracker || {});
    const days = keys.length ? Math.max.apply(null, keys.map(k => d.tracker[k].length)) : 0;
    const accRows = ["SAVT", "SA", "BTCBH"].map(s => [100, 1000].map(c => {
      const h = (d.tracker[s + ":" + c] || []), last = h[h.length - 1];
      if (!last) return `<tr><td>${esc(NAMES[s])}</td><td class="num">$${c}</td><td colspan="5" class="t-hint">abhi record nahi hua</td></tr>`;
      const q = last.qty || {}, t = last.target || {};
      return `<tr><td>${esc(NAMES[s])}</td><td class="num">$${c}</td><td class="num">$${num(last.equity)}</td><td class="num">${pct(last.equity / c - 1)}</td>
        <td>BTC ${num(q.BTC, 5)} · ETH ${num(q.ETH, 4)}</td><td class="num">${num((t.BTC || 0) * 100, 0)}% / ${num((t.ETH || 0) * 100, 0)}%</td><td class="num">$${num(last.fees)}</td></tr>`;
    }).join("")).join("");
    const v12 = d.p12_lockbox || {}, vv = d.p12_verdicts || {}, bb = d.p12_baselines || {};
    const vrows = Object.keys(v12).map(k => { const m = v12[k] || {}; return `<tr><td>${esc(k)}</td><td><strong>${esc(vv[k] || "")}</strong></td><td class="num">${pct(m.cagr)}</td><td class="num">${pct(m.maxdd)}</td><td class="num">${num(m.sharpe)}</td></tr>`; }).join("");
    const btc = (bb.BTC_buy_hold || {});
    const p = d.p13 || null;
    const robust = p && p.criteria ? p.criteria.map(c => `<li>${c.pass ? "✅" : "❌"} <strong>${esc(c.name)}</strong> <span class="t-hint">${esc(c.detail || "")}</span></li>`).join("") : "";
    el.innerHTML = `
      <details class="sc-explain" open><summary>Ye page kya hai?</summary><p class="t-2">Yahan S-A-vt strategy ka <strong>nakli-paise (paper) tracker</strong> hai. Roz 00:00 UTC ke baad system BTC aur ETH ka band candle dekh kar likhta hai ki strategy kya karti. Koi order nahi lagta, koi wallet nahi chhoota. Hum 90 din tak BTC buy-and-hold se muqabla dekhenge. Neeche purane tests ka verdict hai: FAIL ka matlab bharosa nahi.</p></details>
      <div class="card"><div class="card-h"><h3>Shadow tracker</h3><span class="t-hint">${days} din record · fixed config ${esc(d.frozen.hash)}</span></div><div class="card-b">
        ${days ? "" : `<p class="t-2">Pehla record agle UTC din ke shuru mein banega.</p>`}
        <div style="overflow-x:auto"><table class="tbl dense"><thead><tr><th>Strategy</th><th class="num">Account</th><th class="num">Equity</th><th class="num">Return</th><th>Holdings</th><th class="num">Target BTC/ETH</th><th class="num">Fees+slip</th></tr></thead><tbody>${accRows}</tbody></table></div>
        ${help("Ye numbers kya hain?", "Equity = account ki kul keemat. Target = strategy kitna BTC/ETH rakhna chahti hai (baaki cash). Min order $5, lot size aur 5% rebalance band maane gaye hain, taaki chhote account ka asli haal dikhe.")}
      </div></div>
      <div class="card"><div class="card-h"><h3>Equity: $1,000 account</h3></div><div class="card-b"><div id="labEq"></div><div id="labDd" style="margin-top:8px"></div></div></div>
      <div class="card"><div class="card-h"><h3>P12 lockbox verdict (2020 se 2023-10)</h3><span class="t-hint">BTC buy-and-hold: CAGR ${pct(btc.cagr)}, max DD ${pct(btc.maxdd)}</span></div><div class="card-b">
        <div style="overflow-x:auto"><table class="tbl dense"><thead><tr><th>Strategy</th><th>Verdict</th><th class="num">CAGR</th><th class="num">Max DD</th><th class="num">Sharpe</th></tr></thead><tbody>${vrows}</tbody></table></div>
        ${help("Verdict ka matlab", "PASS sirf pehle se likhe niyam poore karne par. 9 baar kholne mein ek lucky PASS mumkin hai, isliye P13 mein naye data par dobara jaanch hui.")}</div></div>
      ${p ? `<div class="card"><div class="card-h"><h3>P13 deep validation: ${esc(p.verdict || "")}</h3></div><div class="card-b"><ul style="list-style:none;padding:0;margin:0;display:grid;gap:6px;font-size:13px">${robust}</ul>
        <p class="t-2" style="margin-top:8px">${esc(p.note || "")}</p></div></div>` : `<div class="card"><div class="card-b"><p class="t-2">P13 ka nateeja abhi nahi aaya.</p></div></div>`}
      <div class="card"><div class="card-h"><h3>Mission reality check (hypothetical)</h3></div><div class="card-b"><p class="t-2">${esc((p && p.mission_text) || "$3 roz ke liye $100 par 3% roz chahiye (nahi ho sakta), $1,000 par 0.3% roz, $10,000 par 0.03% roz. Paper edge ko pehle forward testing se guzarna hoga.")}</p></div></div>`;
    const sel = d.tracker["SAVT:1000"] || [], x = sel.map(r => r.day);
    const ser = [["SAVT:1000", "S-A-vt", "accent"], ["SA:1000", "S-A", "text-3"], ["BTCBH:1000", "BTC buy-and-hold", "loss"]].map(a => ({ label: a[1], values: (d.tracker[a[0]] || []).map(r => r.equity), color: a[2] }));
    if (x.length) {
      await S2.chart(document.getElementById("labEq"), { x, series: ser, yFmt: v => "$" + Math.round(v), emptyText: "Abhi data kam hai" });
      const dd = (arr) => { let m = 0; return arr.map(v => { m = Math.max(m, v); return (v / m - 1) * 100; }); };
      await S2.chart(document.getElementById("labDd"), { x, height: 120, series: ser.map(s => ({ label: s.label, values: dd(s.values), color: s.color })), yFmt: v => Number(v).toFixed(1) + "%", emptyText: "Abhi data kam hai" });
    } else {
      document.getElementById("labEq").innerHTML = `<p class="t-hint">Chart pehle record ke baad dikhega.</p>`;
    }
  }

  S2.pages.lab = { title: "Portfolio Lab", crumb: "S-A-vt shadow tracker, sirf record", render: lab };
})();
