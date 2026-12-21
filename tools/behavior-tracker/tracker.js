(function () {
  const T = window.TRACKER;
  const rows = T.rows.slice();
  const B = [
    { k: "FD", name: "Followed Directions", good: true },
    { k: "RW", name: "Refused Work" },
    { k: "OL", name: "Offensive / Violent Language" },
    { k: "PA", name: "Physical Aggression" },
    { k: "LC", name: "Left Classroom" },
    { k: "OD", name: "Otherwise Disruptive" },
  ];
  const CHAL = [1, 2, 3, 4, 5];
  const PERIODS = [1, 2, 3, 4, 5, 6, 7, 8];
  const DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"];
  const INTERVENTIONS = {
    MV: { week: "2026-09-28", label: "Door check-in and choice of task order" },
    NE: { week: "2026-09-21", label: "Break pass" },
  };
  const C_CHAL = "#c4613a", C_FD = "#5f7d4e";
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const fmt = (v, d = 1) => (v == null || isNaN(v) ? "–" : v.toFixed(d));
  const md = (iso) => { const [y, m, d] = iso.split("-").map(Number); return `${m}/${d}`; };
  const addDays = (iso, n) => { const d = new Date(iso + "T00:00:00Z"); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
  const mean = (a) => { const v = a.filter((x) => x != null && !isNaN(x)); return v.length ? v.reduce((s, x) => s + x, 0) / v.length : null; };

  // ---------- state ----------
  let weeks = [];
  const state = { student: "All Students", from: null, to: null, week: null };
  function refreshWeeks() {
    const ws = [...new Set(rows.map((r) => r.w))].sort();
    const first = ws[0], last = ws[ws.length - 1];
    weeks = []; for (let w = first; w <= last; w = addDays(w, 7)) weeks.push(w);
  }

  // ---------- calculations (same rules as the workbook) ----------
  const days = (r) => (r.a ? 0 : 1) + (r.d === "Week total" ? 4 : 0);
  const val = (r, i) => (r.a ? 0 : r.c[i] || 0);
  const forStudent = (rs) => (state.student === "All Students" ? rs : rs.filter((r) => r.s === state.student));
  function weekly(rs, w) {
    // average per class period: average each period across its days, then average the periods reporting
    const wr = rs.filter((r) => r.w === w);
    const per = PERIODS.map((p) => {
      const pr = wr.filter((r) => r.p === p), dc = pr.reduce((s, r) => s + days(r), 0);
      return dc ? B.map((_, i) => pr.reduce((s, r) => s + val(r, i), 0) / dc) : null;
    }).filter(Boolean);
    const abs = wr.filter((r) => r.a).length;
    if (!per.length) return { w, has: false, abs, periods: 0 };
    const v = B.map((_, i) => per.reduce((s, x) => s + x[i], 0) / per.length);
    return { w, has: true, v, chal: CHAL.reduce((s, i) => s + v[i], 0), abs, periods: per.length };
  }
  function byPeriod(rs) {
    return PERIODS.map((p) => {
      const pr = rs.filter((r) => r.p === p), dc = pr.reduce((s, r) => s + days(r), 0);
      if (!dc) return { p, has: false };
      const v = B.map((_, i) => pr.reduce((s, r) => s + val(r, i), 0) / dc);
      return { p, has: true, v, chal: CHAL.reduce((s, i) => s + v[i], 0), n: dc };
    });
  }
  function byDay(rs) {
    return DAYS.map((d) => {
      const dr = rs.filter((r) => r.d === d && !r.a);
      if (!dr.length) return { d, has: false };
      return { d, has: true, chal: dr.reduce((s, r) => s + CHAL.reduce((t, i) => t + val(r, i), 0), 0) / dr.length, n: dr.length };
    });
  }
  function cell(rs, p, w) {
    const pr = rs.filter((r) => r.p === p && r.w === w), dc = pr.reduce((s, r) => s + days(r), 0);
    return dc ? pr.reduce((s, r) => s + CHAL.reduce((t, i) => t + val(r, i), 0), 0) / dc : null;
  }

  // ---------- tooltip ----------
  const tip = $("tip");
  function showTip(e, html) { tip.innerHTML = html; tip.classList.add("on"); moveTip(e); }
  function moveTip(e) {
    const x = e.clientX + 14, y = e.clientY + 14, w = tip.offsetWidth, h = tip.offsetHeight;
    tip.style.left = Math.min(x, window.innerWidth - w - 8) + "px";
    tip.style.top = (y + h > window.innerHeight ? e.clientY - h - 10 : y) + "px";
  }
  function hideTip() { tip.classList.remove("on"); }
  function bindTips(root) {
    root.querySelectorAll("[data-tip]").forEach((el) => {
      el.addEventListener("mouseenter", (e) => showTip(e, el.dataset.tip));
      el.addEventListener("click", (e) => { e.stopPropagation(); showTip(e, el.dataset.tip); });
      el.addEventListener("mousemove", moveTip);
      el.addEventListener("mouseleave", hideTip);
    });
  }

  // ---------- svg helpers ----------
  function niceMax(m) { if (m <= 0) return 1; const p = Math.pow(10, Math.floor(Math.log10(m))); const n = m / p; return (n <= 1 ? 1 : n <= 2 ? 2 : n <= 2.5 ? 2.5 : n <= 5 ? 5 : 10) * p; }
  function barPath(x, y, w, h, r = 4) { // rounded top, square base
    if (h <= 0) return ""; r = Math.min(r, w / 2, h);
    return `M${x},${y + h}V${y + r}Q${x},${y} ${x + r},${y}H${x + w - r}Q${x + w},${y} ${x + w},${y + r}V${y + h}Z`;
  }
  function axisY(W, H, m, max, ticks = 4) {
    let s = "";
    for (let i = 0; i <= ticks; i++) {
      const v = (max / ticks) * i, y = m.t + H - (v / max) * H;
      s += `<line x1="${m.l}" x2="${m.l + W}" y1="${y}" y2="${y}" stroke="#ebe1d3" stroke-width="1"/>`;
      s += `<text x="${m.l - 8}" y="${y + 4}" text-anchor="end">${+v.toFixed(2)}</text>`;
    }
    return s;
  }

  // simple bar chart: items [{label, value, tip}]
  function barChart(el, items, color, opts = {}) {
    const VW = Math.max(300, Math.min(opts.w || 560, el.clientWidth || 560)), VH = opts.h || 240, m = { t: 14, r: 10, b: 30, l: 36 };
    const W = VW - m.l - m.r, H = VH - m.t - m.b;
    const max = niceMax(Math.max(0.0001, ...items.map((d) => d.value || 0)));
    const bw = W / items.length, gap = Math.max(2, bw * 0.28);
    let s = `<svg viewBox="0 0 ${VW} ${VH}" role="img" aria-label="${esc(opts.label || "")}">` + axisY(W, H, m, max);
    items.forEach((d, i) => {
      const x = m.l + i * bw + gap / 2, w = bw - gap;
      if (d.value != null) {
        const h = (d.value / max) * H;
        s += `<path d="${barPath(x, m.t + H - h, w, h)}" fill="${color}"/>`;
        if (opts.labels) s += `<text x="${x + w / 2}" y="${m.t + H - h - 5}" text-anchor="middle" style="fill:#3b322c;font-weight:700">${fmt(d.value, opts.dec ?? 1)}</text>`;
      }
      s += `<text x="${x + w / 2}" y="${VH - 10}" text-anchor="middle">${esc(d.label)}</text>`;
      s += `<rect class="hit" x="${m.l + i * bw}" y="${m.t}" width="${bw}" height="${H + 20}" data-tip="${esc(d.tip)}"/>`;
    });
    s += `<line x1="${m.l}" x2="${m.l + W}" y1="${m.t + H}" y2="${m.t + H}" stroke="#cfc3b3"/></svg>`;
    el.innerHTML = s; bindTips(el);
  }

  // ---------- renderers ----------
  function rangeWeeks() { return weeks.filter((w) => w >= state.from && w <= state.to); }
  function syncUrl() {
    const q = new URLSearchParams();
    if (state.student !== "All Students") q.set("student", state.student);
    if (state.from !== weeks[0]) q.set("from", state.from);
    if (state.to !== weeks[weeks.length - 1]) q.set("to", state.to);
    history.replaceState(null, "", location.pathname + (q.toString() ? "?" + q : ""));
  }
  function render() {
    try { syncUrl(); } catch (e) {}
    const rs = forStudent(rows).filter((r) => r.w >= state.from && r.w <= state.to);
    const rw = rangeWeeks();
    const W = rw.map((w) => weekly(forStudent(rows), w));
    const withData = W.filter((x) => x.has);
    $("showing").textContent = `${state.student}, ${md(state.from)} – ${md(addDays(state.to, 4))}`;

    // KPIs
    const avgChal = mean(withData.map((x) => x.chal)), avgFD = mean(withData.map((x) => x.v[0]));
    const k = Math.min(3, Math.floor(withData.length / 2));
    const early = k ? mean(withData.slice(0, k).map((x) => x.chal)) : null, late = k ? mean(withData.slice(-k).map((x) => x.chal)) : null;
    const chg = early ? ((late - early) / early) * 100 : null;
    const absences = rs.filter((r) => r.a).length, notes = rs.filter((r) => r.n).length;
    const chgHtml = chg == null ? "–" : Math.abs(chg) < 0.5 ? "0%" : `<span class="${chg < 0 ? "good" : "bad"}">${chg < 0 ? "▼" : "▲"} ${Math.abs(chg).toFixed(0)}%</span>`;
    $("kpis").innerHTML = `
      <div class="kpi k1"><div class="lbl">Challenging Behaviors</div><div class="val">${fmt(avgChal)}</div><div class="sub">per class period, weekly average</div></div>
      <div class="kpi k3"><div class="lbl">Change over Range</div><div class="val">${chgHtml}</div><div class="sub">${k ? `first ${k} vs last ${k} weeks` : "not enough weeks"}</div></div>
      <div class="kpi k2"><div class="lbl">Followed Directions</div><div class="val">${fmt(avgFD)}</div><div class="sub">per class period, weekly average</div></div>
      <div class="kpi k4"><div class="lbl">Absences Recorded</div><div class="val">${absences}</div><div class="sub">class periods missed</div></div>
      <div class="kpi k5"><div class="lbl">Notes Logged</div><div class="val">${notes}</div><div class="sub">context from teachers</div></div>`;

    // intervention
    const iv = INTERVENTIONS[state.student];
    if (iv && iv.week > state.from && iv.week <= state.to) {
      const before = mean(withData.filter((x) => x.w < iv.week).map((x) => x.chal)), after = mean(withData.filter((x) => x.w >= iv.week).map((x) => x.chal));
      const pct = before ? ((after - before) / before) * 100 : null;
      $("intervention").innerHTML = `<div class="intv"><div><strong>Support Started Week of ${md(iv.week)}</strong><div class="muted">${esc(iv.label)}</div></div>
        <div class="ba"><div><b>${fmt(before)}</b><span>Before</span></div><div><b>${fmt(after)}</b><span>After</span></div><div><b class="${pct == null ? "muted" : pct <= 0 ? "good" : "bad"}">${pct == null ? "–" : (pct <= 0 ? "▼ " : "▲ ") + Math.abs(pct).toFixed(0) + "%"}</b><span>Change</span></div></div></div>`;
    } else $("intervention").innerHTML = "";

    trendChart(W, iv);
    weeklyTable(W);
    multiples(W, iv);
    const bp = byPeriod(rs).filter((x) => x.has);
    barChart($("by-period"), bp.map((x) => ({ label: "P" + x.p, value: x.chal, tip: `<b>Period ${x.p}</b><br>${fmt(x.chal, 2)} challenging per day<br>${x.n} days reported` })), C_CHAL, { label: "Challenging behaviors by class period", labels: true });
    const bd = byDay(rs);
    barChart($("by-day"), bd.map((x) => ({ label: x.d, value: x.has ? x.chal : null, tip: x.has ? `<b>${x.d}</b><br>${fmt(x.chal, 2)} challenging per class period<br>${x.n} class periods reported` : `<b>${x.d}</b><br>No data` })), C_CHAL, { label: "Challenging behaviors by day of week", labels: true });
    heatmap(rs, rw);
    periodTable(bp);
    dayTable(bd);
    heatTable(rs, rw);
    weekDetail();
    notesLog(rs);
  }

  function trendChart(W, iv) {
    const el = $("trend"), VW = Math.max(320, Math.min(960, el.clientWidth || 960)), VH = VW < 600 ? 260 : 300, m = { t: 20, r: 16, b: 34, l: 40 };
    const w = VW - m.l - m.r, H = VH - m.t - m.b, n = W.length;
    const max = niceMax(Math.max(0.0001, ...W.filter((x) => x.has).flatMap((x) => [x.chal, x.v[0]])));
    const bw = w / n, gap = Math.max(4, bw * 0.35), y = (v) => m.t + H - (v / max) * H, cx = (i) => m.l + i * bw + bw / 2;
    const step = bw < 36 ? 2 : 1; // skip every other date label when the bars are narrow
    let s = `<svg viewBox="0 0 ${VW} ${VH}" role="img" aria-label="Weekly trend">` + axisY(w, H, m, max);
    W.forEach((x, i) => {
      if (x.has) s += `<path d="${barPath(m.l + i * bw + gap / 2, y(x.chal), bw - gap, m.t + H - y(x.chal))}" fill="${C_CHAL}"/>`;
      if (i % step === 0) s += `<text x="${cx(i)}" y="${VH - 12}" text-anchor="middle">${md(x.w)}</text>`;
    });
    // FD line, broken at gaps
    let d = "", pen = false;
    W.forEach((x, i) => { if (x.has) { d += (pen ? "L" : "M") + cx(i) + "," + y(x.v[0]); pen = true; } else pen = false; });
    s += `<path d="${d}" fill="none" stroke="${C_FD}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>`;
    W.forEach((x, i) => { if (x.has) s += `<circle cx="${cx(i)}" cy="${y(x.v[0])}" r="4.5" fill="${C_FD}" stroke="#fffdf8" stroke-width="2"/>`; });
    if (iv) {
      const i = W.findIndex((x) => x.w === iv.week);
      if (i > 0) { const xx = m.l + i * bw; s += `<line x1="${xx}" x2="${xx}" y1="${m.t - 6}" y2="${m.t + H}" stroke="#27524a" stroke-width="2" stroke-dasharray="5 4"/><text x="${xx + 6}" y="${m.t + 4}" style="fill:#27524a;font-weight:800">Support starts</text>`; }
    }
    W.forEach((x, i) => {
      const t = x.has ? `<b>Week of ${md(x.w)}</b><br>Challenging: ${fmt(x.chal, 2)}<br>Followed directions: ${fmt(x.v[0], 2)}<br>${x.periods} period${x.periods === 1 ? "" : "s"} reporting${x.abs ? `<br>${x.abs} absence${x.abs === 1 ? "" : "s"}` : ""}` : `<b>Week of ${md(x.w)}</b><br>No data${x.abs ? ` (${x.abs} absences)` : ""}`;
      s += `<rect class="hit" x="${m.l + i * bw}" y="${m.t}" width="${bw}" height="${H + 24}" data-tip="${esc(t)}"/>`;
    });
    s += `<line x1="${m.l}" x2="${m.l + w}" y1="${m.t + H}" y2="${m.t + H}" stroke="#cfc3b3"/></svg>`;
    el.innerHTML = s; bindTips(el);
    $("trend-legend").innerHTML = `<span><i style="background:${C_CHAL}"></i>Challenging Behaviors</span><span><i class="line" style="background:${C_FD}"></i>Followed Directions</span>${iv ? '<span><i class="dash"></i>Support Started</span>' : ""}<span class="muted" style="font-weight:600">Average per Class Period</span>`;
  }

  function weeklyTable(W) {
    let h = `<table class="tbl"><thead><tr><th scope="col">Week of</th>${B.map((b) => `<th scope="col">${b.name}</th>`).join("")}<th scope="col">Total Challenging</th><th scope="col">Absences</th><th scope="col">Periods</th></tr></thead><tbody>`;
    W.forEach((x) => { h += `<tr><td>${md(x.w)}</td>${B.map((_, i) => `<td>${x.has ? fmt(x.v[i], 2) : ""}</td>`).join("")}<td><b>${x.has ? fmt(x.chal, 2) : ""}</b></td><td>${x.abs}</td><td>${x.periods}</td></tr>`; });
    const D = W.filter((x) => x.has);
    h += `</tbody><tfoot><tr><td>Average</td>${B.map((_, i) => `<td>${fmt(mean(D.map((x) => x.v[i])), 2)}</td>`).join("")}<td>${fmt(mean(D.map((x) => x.chal)), 2)}</td><td></td><td></td></tr></tfoot></table>`;
    $("weekly-table").innerHTML = h;
  }

  function multiples(W, iv) {
    const max = niceMax(Math.max(0.0001, ...W.filter((x) => x.has).flatMap((x) => x.v.slice(1))));
    $("multiples").innerHTML = B.map((b, bi) => {
      const VW = 260, VH = 96, m = { t: 6, r: 4, b: 6, l: 4 }, w = VW - m.l - m.r, H = VH - m.t - m.b, n = W.length, bw = w / n, gap = Math.max(2, bw * 0.3);
      const mx = b.good ? niceMax(Math.max(0.0001, ...W.filter((x) => x.has).map((x) => x.v[0]))) : max;
      const color = b.good ? C_FD : C_CHAL;
      const D = W.filter((x) => x.has), avg = mean(D.map((x) => x.v[bi]));
      const k = Math.min(3, Math.floor(D.length / 2));
      const e = k ? mean(D.slice(0, k).map((x) => x.v[bi])) : null, l = k ? mean(D.slice(-k).map((x) => x.v[bi])) : null;
      let trend = "";
      if (e != null && (e > 0.05 || l > 0.05)) { const up = l > e + 0.05, down = l < e - 0.05; const good = b.good ? up : down; trend = up || down ? `<span class="${good ? "good" : "bad"}" style="color:${good ? "#3e6e3f" : "#a2405a"};font-weight:800">${up ? "▲" : "▼"} ${fmt(Math.abs(l - e), 2)}</span>` : `<span class="muted">steady</span>`; }
      let s = `<svg viewBox="0 0 ${VW} ${VH}" role="img" aria-label="${b.name} by week"><line x1="${m.l}" x2="${m.l + w}" y1="${m.t + H}" y2="${m.t + H}" stroke="#cfc3b3"/>`;
      W.forEach((x, i) => { if (x.has) { const h = (x.v[bi] / mx) * H; s += `<path d="${barPath(m.l + i * bw + gap / 2, m.t + H - h, bw - gap, h, 3)}" fill="${color}"/>`; } });
      if (iv) { const i = W.findIndex((x) => x.w === iv.week); if (i > 0) s += `<line x1="${m.l + i * bw}" x2="${m.l + i * bw}" y1="${m.t}" y2="${m.t + H}" stroke="#27524a" stroke-width="1.5" stroke-dasharray="4 3"/>`; }
      W.forEach((x, i) => { s += `<rect class="hit" x="${m.l + i * bw}" y="0" width="${bw}" height="${VH}" data-tip="${esc(`<b>${b.name}</b><br>Week of ${md(x.w)}: ${x.has ? fmt(x.v[bi], 2) : "no data"}`)}"/>`; });
      return `<div class="mult"><h3>${b.name}</h3><div class="m-sub">Avg ${fmt(avg, 2)} per period ${trend ? "· " + trend : ""}</div>${s}</svg></div>`;
    }).join("");
    bindTips($("multiples"));
  }

  const RAMP = ["#fbf0e6", "#f5dcc8", "#eec2a4", "#e3a27f", "#dc8f6b", "#b85a37", "#9a4a2c", "#7c3a22"];
  function heatmap(rs, rw) {
    const ps = PERIODS.filter((p) => rs.some((r) => r.p === p));
    const vals = ps.map((p) => rw.map((w) => cell(rs, p, w)));
    const max = Math.max(0.0001, ...vals.flat().filter((v) => v != null));
    const cw = 64, ch = 34, l = 56, t = 6, VW = l + rw.length * cw + 4, VH = t + ps.length * ch + 26;
    let s = `<svg viewBox="0 0 ${VW} ${VH}" style="min-width:${Math.min(VW, 640)}px" role="img" aria-label="Challenging behaviors per day by class period and week">`;
    ps.forEach((p, pi) => {
      s += `<text x="${l - 10}" y="${t + pi * ch + ch / 2 + 4}" text-anchor="end" style="font-weight:700">P${p}</text>`;
      rw.forEach((w, wi) => {
        const v = vals[pi][wi], x = l + wi * cw, y = t + pi * ch;
        const ri = v == null ? -1 : Math.min(RAMP.length - 1, Math.floor((v / max) * (RAMP.length - 1) + 0.5)), fill = v == null ? "#fbf8f2" : RAMP[ri];
        s += `<rect x="${x + 1}" y="${y + 1}" width="${cw - 2}" height="${ch - 2}" rx="6" fill="${fill}" ${v == null ? 'stroke="#ebe1d3"' : ""} data-tip="${esc(`<b>Period ${p}, week of ${md(w)}</b><br>${v == null ? "No data" : fmt(v, 2) + " challenging per day"}`)}"/>`;
        if (v != null) s += `<text x="${x + cw / 2}" y="${y + ch / 2 + 4}" text-anchor="middle" style="pointer-events:none;font-weight:700;fill:${ri >= 5 ? "#fff" : "#3b322c"}">${fmt(v)}</text>`;
      });
    });
    rw.forEach((w, wi) => { s += `<text x="${l + wi * cw + cw / 2}" y="${VH - 6}" text-anchor="middle">${md(w)}</text>`; });
    $("heatmap").innerHTML = s + "</svg>"; bindTips($("heatmap"));
    $("heat-key").innerHTML = `<span>Fewer</span><span class="ramp" style="background:linear-gradient(90deg,${RAMP.join(",")})"></span><span>More challenging behaviors per day</span>`;
  }

  function periodTable(bp) {
    let h = `<table class="tbl"><thead><tr><th scope="col">Period</th>${B.map((b) => `<th scope="col">${b.name}</th>`).join("")}<th scope="col">Total Challenging</th><th scope="col">Days</th></tr></thead><tbody>`;
    bp.forEach((x) => { h += `<tr><td>${x.p}</td>${B.map((_, i) => `<td>${fmt(x.v[i], 2)}</td>`).join("")}<td><b>${fmt(x.chal, 2)}</b></td><td>${x.n}</td></tr>`; });
    $("period-table").innerHTML = h + "</tbody></table>";
  }

  function dayTable(bd) {
    let h = `<table class="tbl"><thead><tr><th scope="col">Day</th><th scope="col">Challenging per Class Period</th><th scope="col">Class Periods Reported</th></tr></thead><tbody>`;
    bd.forEach((x) => { h += `<tr><td>${x.d}</td><td>${x.has ? fmt(x.chal, 2) : ""}</td><td>${x.has ? x.n : 0}</td></tr>`; });
    $("day-table").innerHTML = h + "</tbody></table>";
  }

  function heatTable(rs, rw) {
    const ps = PERIODS.filter((p) => rs.some((r) => r.p === p));
    let h = `<table class="tbl"><thead><tr><th scope="col">Period</th>${rw.map((w) => `<th scope="col">${md(w)}</th>`).join("")}</tr></thead><tbody>`;
    ps.forEach((p) => { h += `<tr><td>${p}</td>${rw.map((w) => { const v = cell(rs, p, w); return `<td>${v == null ? "" : fmt(v, 2)}</td>`; }).join("")}</tr>`; });
    $("heat-table").innerHTML = h + "</tbody></table>";
  }

  function weekDetail() {
    const wr = forStudent(rows).filter((r) => r.w === state.week);
    const tot = B.map((_, i) => wr.reduce((s, r) => s + val(r, i), 0));
    barChart($("week-behavior"), B.map((b, i) => ({ label: b.k, value: tot[i], tip: `<b>${b.name}</b><br>${tot[i]} total this week` })), C_CHAL, { label: "Totals by behavior", labels: true, h: 230, dec: 0 });
    // color FD bar green
    const first = $("week-behavior").querySelector("path"); if (first) first.setAttribute("fill", C_FD);
    let h = `<table class="tbl"><thead><tr><th scope="col">Day</th>${B.map((b) => `<th scope="col" title="${b.name}">${b.k}</th>`).join("")}</tr></thead><tbody>`;
    DAYS.forEach((d) => { const dr = wr.filter((r) => r.d === d); h += `<tr><td>${d}</td>${B.map((_, i) => `<td>${dr.length ? dr.reduce((s, r) => s + val(r, i), 0) : '<span class="muted">–</span>'}</td>`).join("")}</tr>`; });
    const wt = wr.filter((r) => r.d === "Week total");
    if (wt.length) h += `<tr><td>Week Total Rows</td>${B.map((_, i) => `<td>${wt.reduce((s, r) => s + val(r, i), 0)}</td>`).join("")}</tr>`;
    h += `</tbody><tfoot><tr><td>Total</td>${tot.map((v) => `<td>${v}</td>`).join("")}</tr></tfoot></table>`;
    $("week-days").innerHTML = h;
  }

  function notesLog(rs) {
    const ns = rs.filter((r) => r.n).sort((a, b) => (a.w + DAYS.indexOf(a.d)).localeCompare(b.w + DAYS.indexOf(b.d)));
    if (!ns.length) { $("notes").innerHTML = '<p class="muted">No notes for this selection.</p>'; return; }
    const SHOW = 6;
    $("notes").innerHTML = '<div class="notes-list">' + ns.map((r) => `<div class="note-card"><div class="meta"><b>${esc(r.s)} · Period ${r.p}</b>${esc(r.d)}, week of ${md(r.w)}</div><div>${esc(r.n)}<div class="chips">${r.a ? "<span>Absent</span>" : B.map((b, i) => `<span class="${!b.good && (r.c[i] || 0) >= 3 ? "hot" : ""}">${b.k} ${r.c[i] ?? 0}</span>`).join("")}</div></div></div>`).map((h, i) => (i === SHOW ? '</div><details class="table-toggle more-notes"><summary>Show All ' + ns.length + ' Notes</summary><div class="notes-list">' : "") + h).join("") + (ns.length > SHOW ? "</div></details>" : "</div>");
  }

  function rawTable() {
    const rs = rows.slice().sort((a, b) => (a.w + a.s + a.p).localeCompare(b.w + b.s + b.p));
    let h = `<table class="tbl"><thead><tr><th scope="col">Week of</th><th scope="col">Day</th><th scope="col">Student</th><th scope="col">Period</th>${B.map((b) => `<th scope="col" title="${b.name}">${b.k}</th>`).join("")}<th scope="col">Absent</th><th scope="col" style="text-align:left">Notes</th></tr></thead><tbody>`;
    rs.forEach((r) => { h += `<tr><td>${md(r.w)}</td><td>${esc(r.d)}</td><td>${esc(r.s)}</td><td>${r.p}</td>${r.c.map((v) => `<td>${v ?? ""}</td>`).join("")}<td>${r.a ? "A" : ""}</td><td class="note">${esc(r.n)}</td></tr>`; });
    $("raw-table").innerHTML = h + "</tbody></table>";
  }

  // ---------- controls ----------
  function fillSelects() {
    const students = ["All Students", ...[...new Set(rows.map((r) => r.s))]];
    $("f-student").innerHTML = students.map((s) => `<option${s === state.student ? " selected" : ""}>${esc(s)}</option>`).join("");
    const opt = (sel) => weeks.map((w) => `<option value="${w}"${w === sel ? " selected" : ""}>Week of ${md(w)}</option>`).join("");
    $("f-from").innerHTML = opt(state.from); $("f-to").innerHTML = opt(state.to); $("f-week").innerHTML = opt(state.week);
    document.querySelector('#entry-form [name="w"]').innerHTML = [...weeks, addDays(weeks[weeks.length - 1], 7)].map((w) => `<option value="${w}">${md(w)}</option>`).join("");
  }
  function init() {
    refreshWeeks();
    state.from = weeks[0]; state.to = weeks[weeks.length - 1]; state.week = weeks[weeks.length - 1];
    const q = new URLSearchParams(location.search);
    if (q.get("student") && rows.some((r) => r.s === q.get("student"))) state.student = q.get("student");
    if (weeks.includes(q.get("from"))) state.from = q.get("from");
    if (weeks.includes(q.get("to")) && q.get("to") >= state.from) state.to = q.get("to");
    fillSelects();
    $("f-student").onchange = (e) => { state.student = e.target.value; render(); };
    $("f-from").onchange = (e) => { state.from = e.target.value; if (state.to < state.from) { state.to = state.from; fillSelects(); } render(); };
    $("f-to").onchange = (e) => { state.to = e.target.value; if (state.from > state.to) { state.from = state.to; fillSelects(); } render(); };
    $("f-week").onchange = (e) => { state.week = e.target.value; weekDetail(); };
    $("print-btn").onclick = () => window.print();
    document.addEventListener("click", hideTip);
    window.addEventListener("scroll", hideTip, { passive: true });
    let rz, lastW = window.innerWidth;
    window.addEventListener("resize", () => { clearTimeout(rz); rz = setTimeout(() => { if (Math.abs(window.innerWidth - lastW) > 40) { lastW = window.innerWidth; render(); } }, 200); });
    $("entry-form").onsubmit = (e) => {
      e.preventDefault(); const f = new FormData(e.target), a = f.get("a") === "on";
      rows.push({ w: f.get("w"), d: f.get("d"), s: String(f.get("s")).trim().toUpperCase(), p: Number(f.get("p")), c: [0, 1, 2, 3, 4, 5].map((i) => (a ? null : Number(f.get("c" + i)) || 0)), a, n: String(f.get("n") || "") });
      const keepTo = state.to === weeks[weeks.length - 1];
      refreshWeeks(); if (keepTo) state.to = weeks[weeks.length - 1];
      fillSelects(); rawTable(); render();
      e.target.querySelector('[name="n"]').value = "";
      const added = rows[rows.length - 1];
      $("entry-status").textContent = `Entry added for ${added.s}, period ${added.p}, week of ${md(added.w)}.`;
    };
    $("defs").innerHTML = T.defs.map(([k, d]) => {
      const code = k.split(" – ")[0], b = B.find((x) => x.k === code);
      const text = d.trim().replace(/within 2 prompts/, "within two prompts").replace(/([^.])$/, "$1.");
      return `<div class="def"><h3><span class="code">${esc(code)}</span>${esc(b ? b.name : k)}</h3><p>${esc(text)}</p></div>`;
    }).join("");
    document.getElementById("year").textContent = new Date().getFullYear();
    rawTable(); render();
  }
  init();
})();
