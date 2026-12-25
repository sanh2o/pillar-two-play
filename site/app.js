/* PillarTwoPlay Observatory — Zero-CDN D3 v7 Interactive Dashboard */
/* Independent computational economics and mechanism-design research. Synthetic MNE populations calibrated strictly to public OECD aggregate statistics. Not tax or legal advice. */

(function () {
  "use strict";

  const COLORS = {
    teal: "#1A6B6D",
    terracotta: "#C0553A",
    amber: "#B58129",
    sage: "#4B7957",
    indigo: "#445B7E",
    ink: "#1F272D",
    ink2: "#4C5760",
    muted: "#6C767E",
    border: "#D3CEC2",
    surface: "#F2EFE8",
  };

  const GROUP_COLORS = {
    DEVELOPED_HUB: COLORS.indigo,
    CONDUIT_HAVEN: COLORS.terracotta,
    DEVELOPING_MARKET: COLORS.sage,
  };

  const SBIE_SCHED = {
    2024: { pay: 0.098, ast: 0.078 },
    2026: { pay: 0.094, ast: 0.074 },
    2029: { pay: 0.082, ast: 0.062 },
    2033: { pay: 0.050, ast: 0.050 },
  };

  let DATA = null;
  const tooltip = document.getElementById("tooltip");

  function showTip(evt, html) {
    tooltip.innerHTML = html;
    tooltip.classList.add("show");
    const pad = 14;
    const x = Math.min(window.innerWidth - 305, Math.max(8, evt.clientX + pad));
    const y = Math.min(window.innerHeight - 120, Math.max(8, evt.clientY + pad));
    tooltip.style.left = x + "px";
    tooltip.style.top = y + "px";
  }

  function hideTip() {
    tooltip.classList.remove("show");
  }

  function fmtB(v) {
    return "$" + Number(v).toLocaleString("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + "B";
  }

  function fmtPct(v, digits = 1) {
    return Number(v).toFixed(digits) + "%";
  }

  function badgeClass(verdict) {
    if (verdict === "SUPPORTED") return "badge-sage";
    if (verdict === "FALSIFIED") return "badge-terra";
    return "badge-amber";
  }

  function wireTabs() {
    const btns = document.querySelectorAll(".tab-btn");
    const panels = document.querySelectorAll(".tab-panel");
    btns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = btn.getAttribute("data-tab");
        btns.forEach((b) => {
          const active = b === btn;
          b.classList.toggle("active", active);
          b.setAttribute("aria-selected", active ? "true" : "false");
        });
        panels.forEach((p) => p.classList.toggle("active", p.id === target));
        if (DATA) {
          if (target === "tab-headline") renderHeadline();
          if (target === "tab-cliffs") renderCliffChart();
          if (target === "tab-arms") renderArms();
          if (target === "tab-pareto") renderPareto();
          if (target === "tab-methods") renderMethods();
        }
      });
    });
  }

  function renderHeadline() {
    const b = DATA.baselines;
    const g = DATA.core_grid;
    const c24 = g["central_lam0.25_fy2024"].metrics;
    const l24 = g["low_lam0.25_fy2024"].metrics;
    const pre = b.pre_globe_2024.metrics;
    const st = b.static_globe_2024.metrics;

    const kpis = [
      { cls: "indigo", label: "Pre-GloBE Tax Base (2023)", val: fmtB(pre.net_tax_rev_b), sub: "55 jurisdictions · OECD CbCR Table I" },
      { cls: "teal", label: "Static GloBE 2024 Gain", val: "+" + fmtB(st.net_gain_vs_pre_globe_b), sub: "No behavioral / sovereign reaction" },
      { cls: "sage", label: "Central Nash Net Rev (withdrawn)", val: fmtB(c24.net_tax_rev_b), sub: fmtPct(c24.retention_vs_static_pct) + " vs. static · QRTC " + fmtB(c24.qrtc_outlay_b) },
      { cls: "amber", label: "Low-κ QRTC Outlay (withdrawn)", val: fmtB(l24.qrtc_outlay_b), sub: "High-mobility stress regime (λ = 0.25)" },
      { cls: "terracotta", label: "Preregistered Verdicts", val: `H1:open · H2:${DATA.hypotheses.H2.verdict[0]} · H3:${DATA.hypotheses.H3.verdict[0]}`, sub: "After the correction of 25 Dec 2026" },
    ];
    document.getElementById("headline-kpis").innerHTML = kpis.map((k) =>
      `<div class="kpi-card ${k.cls}"><div class="kpi-label">${k.label}</div><div class="kpi-value">${k.val}</div><div class="kpi-sub">${k.sub}</div></div>`
    ).join("");

    // Stacked bar comparison via D3
    const rows = [
      { label: "Pre-GloBE", cit: pre.local_cit_b, tu: 0, qr: 0, sub: 0, net: pre.net_tax_rev_b },
      { label: "Static 2024", cit: st.local_cit_b, tu: st.total_topup_b, qr: 0, sub: 0, net: st.net_tax_rev_b },
      { label: "Corp BR", cit: b.corp_br_central_2024.metrics.local_cit_b, tu: b.corp_br_central_2024.metrics.total_topup_b, qr: b.corp_br_central_2024.metrics.qrtc_outlay_b, sub: 0, net: b.corp_br_central_2024.metrics.net_tax_rev_b },
      { label: "Nash Low κ", cit: l24.local_cit_b, tu: l24.total_topup_b, qr: l24.qrtc_outlay_b, sub: l24.subsidy_outlay_b, net: l24.net_tax_rev_b },
      { label: "Nash Cent. κ", cit: c24.local_cit_b, tu: c24.total_topup_b, qr: c24.qrtc_outlay_b, sub: c24.subsidy_outlay_b, net: c24.net_tax_rev_b },
      { label: "Nash High κ", cit: g["high_lam0.25_fy2024"].metrics.local_cit_b, tu: g["high_lam0.25_fy2024"].metrics.total_topup_b, qr: 0, sub: 0, net: g["high_lam0.25_fy2024"].metrics.net_tax_rev_b },
    ];
    const wrap = document.getElementById("chart-eq-compare");
    wrap.innerHTML = "";
    const w = 540, h = 270, m = { top: 20, right: 20, bottom: 48, left: 56 };
    const svg = d3.select(wrap).append("svg").attr("viewBox", `0 0 ${w} ${h}`);
    const x = d3.scaleBand().domain(rows.map((d) => d.label)).range([m.left, w - m.right]).padding(0.28);
    const y = d3.scaleLinear().domain([-180, 2150]).range([h - m.bottom, m.top]);

    svg.append("g").attr("transform", `translate(0,${h - m.bottom})`).call(d3.axisBottom(x))
      .selectAll("text").style("font-family", "ui-monospace,monospace").style("font-size", "10px");
    svg.append("g").attr("transform", `translate(${m.left},0)`).call(d3.axisLeft(y).ticks(5).tickFormat((d) => "$" + d))
      .selectAll("text").style("font-family", "ui-monospace,monospace").style("font-size", "10px");
    svg.append("line").attr("x1", m.left).attr("x2", w - m.right).attr("y1", y(0)).attr("y2", y(0)).attr("stroke", COLORS.ink2).attr("stroke-width", 1);

    rows.forEach((d) => {
      const gx = x(d.label);
      const bw = x.bandwidth();
      svg.append("rect").attr("x", gx).attr("y", y(d.cit)).attr("width", bw).attr("height", y(0) - y(d.cit)).attr("fill", COLORS.indigo)
        .on("mousemove", (e) => showTip(e, `<strong>${d.label}</strong><br>Local CIT: ${fmtB(d.cit)}<br>Top-Up: ${fmtB(d.tu)}<br>QRTC: -${fmtB(d.qr)}<br>Net: ${fmtB(d.net)}`))
        .on("mouseleave", hideTip);
      if (d.tu > 0) {
        svg.append("rect").attr("x", gx).attr("y", y(d.cit + d.tu)).attr("width", bw).attr("height", y(d.cit) - y(d.cit + d.tu)).attr("fill", COLORS.teal)
          .on("mousemove", (e) => showTip(e, `<strong>${d.label}</strong><br>Top-Up (QDMTT/IIR/UTPR): ${fmtB(d.tu)}<br>Net: ${fmtB(d.net)}`))
          .on("mouseleave", hideTip);
      }
      if (d.qr + d.sub > 0) {
        svg.append("rect").attr("x", gx).attr("y", y(0)).attr("width", bw).attr("height", y(-(d.qr + d.sub)) - y(0)).attr("fill", COLORS.terracotta)
          .on("mousemove", (e) => showTip(e, `<strong>${d.label}</strong><br>QRTC: -${fmtB(d.qr)}<br>Subsidy: -${fmtB(d.sub)}`))
          .on("mouseleave", hideTip);
      }
      svg.append("circle").attr("cx", gx + bw / 2).attr("cy", y(d.net)).attr("r", 3.5).attr("fill", COLORS.ink);
    });

    // Legend
    const leg = [["Local CIT", COLORS.indigo], ["Top-Up", COLORS.teal], ["QRTC/Sub Outlay", COLORS.terracotta]];
    leg.forEach((item, idx) => {
      svg.append("rect").attr("x", m.left + idx * 125).attr("y", 4).attr("width", 10).attr("height", 10).attr("fill", item[1]);
      svg.append("text").attr("x", m.left + idx * 125 + 14).attr("y", 13).text(item[0]).style("font-size", "10px").style("fill", COLORS.ink2);
    });

    // Group table
    const preG = b.pre_globe_2024.groups;
    const eqG = g["central_lam0.25_fy2024"].groups;
    const totP0 = Object.values(preG).reduce((a, v) => a + v.profit_total_b, 0);
    const totP1 = Object.values(eqG).reduce((a, v) => a + v.profit_total_b, 0);
    const tbody = document.querySelector("#tbl-groups tbody");
    tbody.innerHTML = ["DEVELOPED_HUB", "CONDUIT_HAVEN", "DEVELOPING_MARKET"].map((grp) => {
      const r0 = preG[grp].net_tax_rev_b;
      const r1 = eqG[grp].net_tax_rev_b;
      const dr = (r1 - r0) / r0 * 100;
      const ps0 = preG[grp].profit_total_b / totP0 * 100;
      const ps1 = eqG[grp].profit_total_b / totP1 * 100;
      return `<tr>
        <td><code>${grp}</code></td>
        <td class="num">${fmtB(r0)}</td>
        <td class="num">${fmtB(r1)}</td>
        <td class="num">${dr >= 0 ? "+" : ""}${dr.toFixed(1)}%</td>
        <td class="num">${ps0.toFixed(1)}% → ${ps1.toFixed(1)}%</td>
        <td class="num">${eqG[grp].delta_payroll_b >= 0 ? "+" : ""}${eqG[grp].delta_payroll_b.toFixed(1)}</td>
        <td class="num">${eqG[grp].delta_assets_b >= 0 ? "+" : ""}${eqG[grp].delta_assets_b.toFixed(1)}</td>
      </tr>`;
    }).join("");

    document.getElementById("headline-callout").innerHTML =
      `<strong>Core Takeaway:</strong> Under central adjustment friction, universal QDMTT adoption (55/55 jurisdictions) converts cross-border top-up tax into domestic collections while suppressing QRTC outlays to <strong>${fmtB(c24.qrtc_outlay_b)}</strong>. High corporate mobility (<code>low κ</code>) re-opens <strong>${fmtB(l24.qrtc_outlay_b)}</strong> of Art. 3.2.4 QRTC leakage — closed cleanly by the symmetric-credit reform in Tab 4.`;
  }

  function updateLab() {
    const p = Number(document.getElementById("sl-profit").value);
    const pay = Number(document.getElementById("sl-pay").value);
    const ast = Number(document.getElementById("sl-ast").value);
    const tr = Number(document.getElementById("sl-tax").value) / 100;
    const cr = Number(document.getElementById("sl-credit").value);
    const yr = Number(document.getElementById("sel-year").value);
    const sbRate = SBIE_SCHED[yr] || SBIE_SCHED[2024];

    document.getElementById("val-profit").textContent = "$" + (p / 1e6).toFixed(2) + "M";
    document.getElementById("val-pay").textContent = "$" + (pay / 1e6).toFixed(1) + "M";
    document.getElementById("val-ast").textContent = "$" + (ast / 1e6).toFixed(1) + "M";
    document.getElementById("val-tax").textContent = (tr * 100).toFixed(1) + "%";
    document.getElementById("val-credit").textContent = "$" + Math.round(cr / 1e3) + "k";

    const sbie = pay * sbRate.pay + ast * sbRate.ast;
    const ct0 = p * tr;
    const epBase = Math.max(0, p - sbie);
    const tuBase = Math.max(0, 0.15 - ct0 / p) * epBase;

    // QRTC (Art. 3.2.4): added to GI denominator
    const giQ = p + cr;
    const epQ = Math.max(0, giQ - sbie);
    const tuQ = Math.max(0, 0.15 - ct0 / giQ) * epQ;
    const netRetQ = cr - (tuQ - tuBase);

    // Non-refundable credit (Art. 4.1.3): reduces Covered Taxes numerator
    const ctN = Math.max(0, ct0 - cr);
    const tuN = Math.max(0, 0.15 - ctN / p) * epBase;
    const netRetN = cr - (tuN - tuBase);

    const ratio = netRetN > 1 ? (netRetQ / netRetN).toFixed(2) + "×" : (cr > 0 ? "∞ (full clawback)" : "1.0×");
    document.getElementById("lab-kpis").innerHTML = [
      { cls: "indigo", label: "SBIE Carve-Out (" + yr + ")", val: "$" + (sbie / 1e6).toFixed(2) + "M", sub: `Excess Profit: $${(epBase / 1e6).toFixed(2)}M` },
      { cls: "teal", label: "QRTC Net Benefit (Art. 3.2.4)", val: "$" + Math.round(netRetQ / 1e3) + "k", sub: `Retained: ${cr > 0 ? (netRetQ / cr * 100).toFixed(1) : "100.0"}%` },
      { cls: "terracotta", label: "Non-Refundable Benefit (Art. 4.1.3)", val: "$" + Math.round(netRetN / 1e3) + "k", sub: `Retained: ${cr > 0 ? (netRetN / cr * 100).toFixed(1) : "100.0"}%` },
      { cls: "amber", label: "QRTC Advantage Ratio", val: ratio, sub: "Net retention QRTC vs. Non-Ref." },
    ].map((k) => `<div class="kpi-card ${k.cls}"><div class="kpi-label">${k.label}</div><div class="kpi-value">${k.val}</div><div class="kpi-sub">${k.sub}</div></div>`).join("");
  }

  function renderCliffChart() {
    const wrap = document.getElementById("chart-cliff");
    wrap.innerHTML = "";
    const pts = [];
    for (let g = 600000; g <= 1800000; g += 20000) {
      const hard = g < 1000000 ? 0 : 0.15 * g;
      const smooth = 0.15 * g * Math.min(1, g / 2000000);
      pts.push({ g: g / 1e6, hard: hard / 1e3, smooth: smooth / 1e3 });
    }
    const w = 520, h = 250, m = { top: 18, right: 20, bottom: 42, left: 54 };
    const svg = d3.select(wrap).append("svg").attr("viewBox", `0 0 ${w} ${h}`);
    const x = d3.scaleLinear().domain([0.6, 1.8]).range([m.left, w - m.right]);
    const y = d3.scaleLinear().domain([0, 290]).range([h - m.bottom, m.top]);

    svg.append("g").attr("transform", `translate(0,${h - m.bottom})`).call(d3.axisBottom(x).ticks(6).tickFormat((d) => "$" + d.toFixed(1) + "M"))
      .selectAll("text").style("font-family", "ui-monospace,monospace").style("font-size", "10px");
    svg.append("g").attr("transform", `translate(${m.left},0)`).call(d3.axisLeft(y).ticks(5).tickFormat((d) => "$" + d + "k"))
      .selectAll("text").style("font-family", "ui-monospace,monospace").style("font-size", "10px");

    const lineH = d3.line().x((d) => x(d.g)).y((d) => y(d.hard));
    const lineS = d3.line().x((d) => x(d.g)).y((d) => y(d.smooth));
    svg.append("path").datum(pts).attr("fill", "none").attr("stroke", COLORS.terracotta).attr("stroke-width", 2.4).attr("d", lineH);
    svg.append("path").datum(pts).attr("fill", "none").attr("stroke", COLORS.teal).attr("stroke-width", 2.2).attr("stroke-dasharray", "5,3").attr("d", lineS);
    svg.append("line").attr("x1", x(1.0)).attr("x2", x(1.0)).attr("y1", m.top).attr("y2", h - m.bottom).attr("stroke", COLORS.muted).attr("stroke-dasharray", "3,3");
    svg.append("text").attr("x", x(1.02)).attr("y", m.top + 14).text("€1M cliff: +$150k jump").style("font-size", "10px").style("fill", COLORS.terracotta);
    svg.append("text").attr("x", m.left + 8).attr("y", h - 8).text("Enacted Hard Cliff (terracotta) vs. Smooth Taper (teal dashed)").style("font-size", "10px").style("fill", COLORS.ink2);

    const tbody = document.querySelector("#tbl-cliffs tbody");
    const list = DATA.cliffs && DATA.cliffs.length ? DATA.cliffs : [
      { id: "C1", title: "De Minimis €1M profit cliff", citation: "Art. 5.5", metric: ">100% EMTR" },
      { id: "C2", title: "De Minimis €10M revenue cliff", citation: "Art. 5.5", metric: ">100% EMTR" },
      { id: "C3", title: "CbCR Safe Harbour exit hysteresis", citation: "Dec 2023 AG", metric: "Once out, always out" },
      { id: "C4", title: "QRTC vs. Non-Refundable credit asymmetry", citation: "Art. 3.2.4 vs 4.1.3", metric: "up to 6.7× leverage" },
      { id: "C5", title: "5-year DTL recapture cliff", citation: "Art. 4.4.4", metric: "prior-year restatement" },
      { id: "C6", title: "Excess negative tax expense carryforward", citation: "Feb 2023 AG", metric: "Art. 4.1.5 spike" },
      { id: "C7", title: "UTPR Safe Harbour 20% UPE threshold", citation: "Jul 2023 AG", metric: "binary step" },
      { id: "C8", title: "Horizontal inequity across topologies", citation: "Art. 2 / Art. 5.1", metric: ">5 pp ETR delta" },
    ];
    tbody.innerHTML = list.map((c) => `<tr>
      <td><code>${c.id}</code></td>
      <td>${c.title}</td>
      <td><span class="citation-tag">${c.citation}</span></td>
      <td class="num">${c.metric}</td>
    </tr>`).join("");
  }

  function renderArms() {
    const reg = document.getElementById("sel-regime").value;
    const fy = document.getElementById("sel-fy").value;
    const rows = [["0.0", 0.0], ["0.25", 0.25], ["0.5", 0.5]].map(([lamKey, lam]) => {
      const k = `${reg}_lam${lamKey}_fy${fy}`;
      const m = DATA.core_grid[k].metrics;
      return { lam: `λ = ${lam.toFixed(2)}`, net: m.net_tax_rev_b, qrtc: m.qrtc_outlay_b, sub: m.subsidy_outlay_b, tu: m.total_topup_b };
    });
    const wrap = document.getElementById("chart-arms");
    wrap.innerHTML = "";
    const w = 500, h = 250, m = { top: 20, right: 16, bottom: 38, left: 54 };
    const svg = d3.select(wrap).append("svg").attr("viewBox", `0 0 ${w} ${h}`);
    const x = d3.scaleBand().domain(rows.map((d) => d.lam)).range([m.left, w - m.right]).padding(0.32);
    const y = d3.scaleLinear().domain([0, d3.max(rows, (d) => Math.max(d.qrtc + d.sub, 150)) * 1.25]).range([h - m.bottom, m.top]);

    svg.append("g").attr("transform", `translate(0,${h - m.bottom})`).call(d3.axisBottom(x))
      .selectAll("text").style("font-family", "ui-monospace,monospace").style("font-size", "11px");
    svg.append("g").attr("transform", `translate(${m.left},0)`).call(d3.axisLeft(y).ticks(5).tickFormat((d) => "$" + d + "B"))
      .selectAll("text").style("font-family", "ui-monospace,monospace").style("font-size", "10px");

    rows.forEach((d) => {
      const gx = x(d.lam), bw = x.bandwidth();
      svg.append("rect").attr("x", gx).attr("y", y(d.qrtc)).attr("width", bw).attr("height", y(0) - y(d.qrtc)).attr("fill", COLORS.terracotta)
        .on("mousemove", (e) => showTip(e, `<strong>${reg} κ · ${d.lam} · ${fy}</strong><br>QRTC Outlay: ${fmtB(d.qrtc)}<br>Subsidy Outlay: ${fmtB(d.sub)}<br>Net Tax Rev: ${fmtB(d.net)}`))
        .on("mouseleave", hideTip);
      if (d.sub > 0) {
        svg.append("rect").attr("x", gx).attr("y", y(d.qrtc + d.sub)).attr("width", bw).attr("height", y(d.qrtc) - y(d.qrtc + d.sub)).attr("fill", COLORS.amber);
      }
      svg.append("text").attr("x", gx + bw / 2).attr("y", y(d.qrtc + d.sub) - 5).attr("text-anchor", "middle")
        .style("font-family", "ui-monospace,monospace").style("font-size", "10px").style("fill", COLORS.ink)
        .text(fmtB(d.qrtc + d.sub));
    });
    svg.append("text").attr("x", m.left).attr("y", 13).text("QRTC (terracotta) + Cash Subsidy (amber) Outlays").style("font-size", "10px").style("fill", COLORS.ink2);

    // 55-jurisdiction CIT baseline vs Nash scatter
    const cw = document.getElementById("chart-countries");
    cw.innerHTML = "";
    const w2 = 500, h2 = 250, m2 = { top: 18, right: 16, bottom: 42, left: 48 };
    const s2 = d3.select(cw).append("svg").attr("viewBox", `0 0 ${w2} ${h2}`);
    const x2 = d3.scaleLinear().domain([0, 36]).range([m2.left, w2 - m2.right]);
    const y2 = d3.scaleLinear().domain([0, 36]).range([h2 - m2.bottom, m2.top]);
    s2.append("g").attr("transform", `translate(0,${h2 - m2.bottom})`).call(d3.axisBottom(x2).ticks(6).tickFormat((d) => d + "%"))
      .selectAll("text").style("font-family", "ui-monospace,monospace").style("font-size", "10px");
    s2.append("g").attr("transform", `translate(${m2.left},0)`).call(d3.axisLeft(y2).ticks(6).tickFormat((d) => d + "%"))
      .selectAll("text").style("font-family", "ui-monospace,monospace").style("font-size", "10px");
    s2.append("line").attr("x1", x2(0)).attr("y1", y2(0)).attr("x2", x2(36)).attr("y2", y2(36)).attr("stroke", COLORS.muted).attr("stroke-dasharray", "3,3");
    s2.append("line").attr("x1", x2(0)).attr("y1", y2(15)).attr("x2", x2(36)).attr("y2", y2(15)).attr("stroke", COLORS.teal).attr("stroke-dasharray", "4,2");

    DATA.countries.forEach((c) => {
      s2.append("circle")
        .attr("cx", x2(c.cit_base * 100)).attr("cy", y2(c.cit_eq * 100))
        .attr("r", Math.max(3.5, Math.min(11, Math.sqrt(Math.max(1, c.eq_net_rev_b)) * 0.48)))
        .attr("fill", GROUP_COLORS[c.group] || COLORS.indigo).attr("fill-opacity", 0.78).attr("stroke", COLORS.surface).attr("stroke-width", 0.8)
        .on("mousemove", (e) => showTip(e, `<strong>${c.iso3}</strong> (${c.group})<br>CIT: ${(c.cit_base*100).toFixed(1)}% → ${(c.cit_eq*100).toFixed(1)}%<br>QDMTT Eq: ${c.qdmtt_eq ? "ON" : "OFF"}<br>Net Rev: ${fmtB(c.eq_net_rev_b)}`))
        .on("mouseleave", hideTip);
    });
    s2.append("text").attr("x", w2 / 2).attr("y", h2 - 6).attr("text-anchor", "middle").text("Baseline Statutory CIT (%) → Nash CIT (%)").style("font-size", "10px").style("fill", COLORS.ink2);
  }

  function renderPareto() {
    const h3 = DATA.hypotheses.H3;
    const named = Object.values(DATA.g4_named_central);
    const lowMap = DATA.g4_named_low_kappa;
    const bestSimple = named.filter((r) => r.spec.n_clauses <= 6 && r.cliffs.zero_cliffs)
      .sort((a, b) => b.metrics.nash_rev_retained_pct - a.metrics.nash_rev_retained_pct)[0];

    document.getElementById("pareto-kpis").innerHTML = [
      { cls: h3.verdict === "SUPPORTED" ? "sage" : "terracotta", label: "Preregistered H3 Verdict", val: h3.verdict, sub: `${h3.qualifying_mechanisms.length} qualifying ≤6-clause mechanisms` },
      { cls: "teal", label: "Best Simple Cliff-Free", val: bestSimple ? fmtPct(bestSimple.metrics.nash_rev_retained_pct) : "—", sub: bestSimple ? `${bestSimple.spec.label} (${bestSimple.spec.n_clauses} clauses)` : "" },
      { cls: "indigo", label: "M6 Candidates Swept", val: String(DATA.g4_sweep_count), sub: `${DATA.g4_pareto_frontier.length} non-dominated on full 250k` },
      { cls: "amber", label: "Enacted GloBE Low-κ QRTC", val: fmtB(lowMap.M1_Enacted_GloBE_2024.metrics.qrtc_outlay_b), sub: `Sym. Credit: ${fmtB(lowMap.M2_Symmetric_Credit_GloBE.metrics.qrtc_outlay_b)}` },
    ].map((k) => `<div class="kpi-card ${k.cls}"><div class="kpi-label">${k.label}</div><div class="kpi-value">${k.val}</div><div class="kpi-sub">${k.sub}</div></div>`).join("");

    const pts = named.map((r) => ({
      name: r.spec.label,
      clauses: r.spec.n_clauses,
      ret: r.metrics.nash_rev_retained_pct,
      zero: r.cliffs.zero_cliffs,
      em: r.metrics.em_share_pct,
      rev: r.metrics.net_tax_rev_b,
      r_min: r.spec.r_min,
      kind: "named",
    })).concat(DATA.g4_pareto_frontier.map((p) => ({
      name: p.name,
      clauses: p.n_clauses,
      ret: p.nash_rev_retained_pct,
      zero: p.zero_cliffs,
      em: p.em_share_pct,
      rev: p.net_tax_rev_b,
      r_min: p.r_min,
      kind: "frontier",
    })));

    const wrap = document.getElementById("chart-pareto");
    wrap.innerHTML = "";
    const w = 780, h = 300, m = { top: 24, right: 24, bottom: 44, left: 60 };
    const svg = d3.select(wrap).append("svg").attr("viewBox", `0 0 ${w} ${h}`);
    const x = d3.scaleLinear().domain([2, 20]).range([m.left, w - m.right]);
    const yMin = Math.min(82, d3.min(pts, (d) => d.ret) - 3);
    const yMax = Math.max(106, d3.max(pts, (d) => d.ret) + 3);
    const y = d3.scaleLinear().domain([yMin, yMax]).range([h - m.bottom, m.top]);

    // H3 target box (<=6 clauses, >=95% retained)
    svg.append("rect").attr("x", x(2)).attr("y", y(yMax)).attr("width", x(6) - x(2)).attr("height", y(95) - y(yMax))
      .attr("fill", "#DCE8DE").attr("fill-opacity", 0.55).attr("stroke", COLORS.sage).attr("stroke-dasharray", "4,3");
    svg.append("text").attr("x", x(2.25)).attr("y", y(yMax) + 14).text("H3 Target Box (≤6 clauses, ≥95% rev)").style("font-size", "10px").style("fill", "#2D5236");

    svg.append("g").attr("transform", `translate(0,${h - m.bottom})`).call(d3.axisBottom(x).ticks(9))
      .selectAll("text").style("font-family", "ui-monospace,monospace").style("font-size", "10px");
    svg.append("g").attr("transform", `translate(${m.left},0)`).call(d3.axisLeft(y).ticks(6).tickFormat((d) => d + "%"))
      .selectAll("text").style("font-family", "ui-monospace,monospace").style("font-size", "10px");

    pts.forEach((d) => {
      svg.append("circle")
        .attr("cx", x(d.clauses)).attr("cy", y(d.ret))
        .attr("r", d.kind === "named" ? 7.5 : 5)
        .attr("fill", d.zero ? COLORS.teal : COLORS.terracotta)
        .attr("fill-opacity", d.kind === "named" ? 0.92 : 0.65)
        .attr("stroke", COLORS.ink).attr("stroke-width", d.kind === "named" ? 1.2 : 0.7)
        .on("mousemove", (e) => showTip(e, `<strong>${d.name}</strong><br>Clauses: ${d.clauses}<br>Floor r*: ${(d.r_min*100).toFixed(2)}%<br>Retained: ${fmtPct(d.ret, 2)} (${fmtB(d.rev)})<br>Zero Cliffs: ${d.zero ? "YES" : "NO"}<br>EM Share: ${fmtPct(d.em, 2)}`))
        .on("mouseleave", hideTip);
    });
    svg.append("text").attr("x", w / 2).attr("y", h - 8).attr("text-anchor", "middle").text("Number of Primary Statutory Clauses (lower is simpler)").style("font-size", "11px").style("fill", COLORS.ink2);

    const tbody = document.querySelector("#tbl-pareto tbody");
    tbody.innerHTML = named.map((r) => {
      const s = r.spec;
      const lm = lowMap[s.name].metrics;
      return `<tr>
        <td><code>${s.name}</code></td>
        <td class="num">${s.n_clauses}</td>
        <td class="num">${(s.r_min * 100).toFixed(2)}%</td>
        <td class="num">${r.cliffs.n_hard_cliffs_gt100pct}</td>
        <td class="num">${fmtB(r.metrics.net_tax_rev_b)}</td>
        <td class="num"><strong>${fmtPct(r.metrics.nash_rev_retained_pct, 2)}</strong></td>
        <td class="num">${fmtPct(r.metrics.em_share_pct, 2)}</td>
        <td class="num">${fmtB(lm.qrtc_outlay_b)}</td>
        <td class="num"><code>${r.eps_nash_pct.toFixed(4)}%</code></td>
      </tr>`;
    }).join("");
  }

  function renderMethods() {
    const h = DATA.hypotheses;
    const hRows = [
      { id: "H1", v: "NOT SETTLED", ev: `As published (falsified): central erosion ${h.H1.central_erosion_pct.toFixed(1)}% (low: ${h.H1.low_erosion_pct.toFixed(1)}%, high: ${h.H1.high_erosion_pct.toFixed(1)}%); central QRTC ${fmtB(h.H1.central_qrtc_outlay_b)}`, cr: h.H1.criterion },
      { id: "H2", v: h.H2.verdict, ev: `Haven share ${h.H2.haven_profit_share_pre_pct.toFixed(2)}% → ${h.H2.haven_profit_share_eq_pct.toFixed(2)}%; Dev ${h.H2.developed_hub_rev_gain_pct.toFixed(2)}% vs EM ${h.H2.developing_market_rev_gain_pct.toFixed(2)}%`, cr: h.H2.criterion },
      { id: "H3", v: h.H3.verdict, ev: h.H3.qualifying_mechanisms.length ? h.H3.qualifying_mechanisms.join(", ") : "None qualified", cr: h.H3.criterion },
    ];
    document.querySelector("#tbl-hyp tbody").innerHTML = hRows.map((r) => `<tr>
      <td><strong>${r.id}</strong></td>
      <td><span class="badge ${badgeClass(r.v)}">${r.v}</span></td>
      <td>${r.ev}</td>
      <td>${r.cr}</td>
    </tr>`).join("");

    document.querySelector("#tbl-solvers tbody").innerHTML = Object.entries(DATA.three_solver_crosscheck).map(([name, sr]) => `<tr>
      <td><code>${name}</code></td>
      <td class="num"><code>${sr.eps_nash_pct.toFixed(5)}%</code></td>
      <td><code>${sr.worst_jur_iso3}</code></td>
      <td class="num">${fmtB(sr.metrics.net_tax_rev_b)}</td>
      <td class="num">${fmtB(sr.metrics.qrtc_outlay_b)}</td>
    </tr>`).join("");

    const cal = DATA.calibration;
    document.getElementById("methods-precision").textContent =
      `Calibration L1 error: ${cal.max_l1_error_pct.toFixed(6)}% · Decimal spot-check (50 MNEs): ${cal.decimal_spotcheck_max_rel_err.toExponential(2)} · G4/G3 parity: ${cal.parity_vs_g3_max_rel_err.toExponential(2)} · prereg-v1 SHA-256: ${DATA.prereg_sha256.slice(0, 16)}…`;

    // Sobol whisker chart
    const sb = DATA.sobol_bands;
    const metrics = [
      { key: "net_tax_rev_b", label: "Net Tax Rev ($B)", unit: "$B" },
      { key: "retention_vs_static_pct", label: "Retention vs Static (%)", unit: "%" },
      { key: "haven_profit_share_pct", label: "Haven Profit Share (%)", unit: "%" },
    ];
    const wrap = document.getElementById("chart-sobol");
    wrap.innerHTML = "";
    const w = 480, h2 = 200, m = { top: 20, right: 20, bottom: 26, left: 150 };
    const svg = d3.select(wrap).append("svg").attr("viewBox", `0 0 ${w} ${h2}`);
    metrics.forEach((mt, idx) => {
      const b = sb[mt.key];
      const yMid = m.top + 30 + idx * 52;
      const domMin = b.p5 * 0.99;
      const domMax = Math.max(b.p95 * 1.01, b.p5 + 1);
      const sx = d3.scaleLinear().domain([domMin, domMax]).range([m.left, w - m.right]);
      svg.append("text").attr("x", 8).attr("y", yMid + 4).text(mt.label).style("font-size", "11px").style("fill", COLORS.ink);
      svg.append("line").attr("x1", sx(b.p5)).attr("x2", sx(b.p95)).attr("y1", yMid).attr("y2", yMid).attr("stroke", COLORS.indigo).attr("stroke-width", 2);
      svg.append("rect").attr("x", sx(b.p25)).attr("y", yMid - 8).attr("width", Math.max(2, sx(b.p75) - sx(b.p25))).attr("height", 16).attr("fill", COLORS.teal).attr("fill-opacity", 0.55);
      svg.append("line").attr("x1", sx(b.p50)).attr("x2", sx(b.p50)).attr("y1", yMid - 11).attr("y2", yMid + 11).attr("stroke", COLORS.ink).attr("stroke-width", 2.4);
      svg.append("text").attr("x", sx(b.p50)).attr("y", yMid - 14).attr("text-anchor", "middle").style("font-family", "ui-monospace,monospace").style("font-size", "9.5px").text(`p50=${b.p50}`);
      svg.append("text").attr("x", sx(b.p5)).attr("y", yMid + 21).attr("text-anchor", "start").style("font-family", "ui-monospace,monospace").style("font-size", "9px").style("fill", COLORS.muted).text(`p5=${b.p5}`);
      svg.append("text").attr("x", sx(b.p95)).attr("y", yMid + 21).attr("text-anchor", "end").style("font-family", "ui-monospace,monospace").style("font-size", "9px").style("fill", COLORS.muted).text(`p95=${b.p95}`);
    });
  }

  async function init() {
    wireTabs();
    ["sl-profit", "sl-pay", "sl-ast", "sl-tax", "sl-credit", "sel-year"].forEach((id) => {
      document.getElementById(id).addEventListener("input", updateLab);
      document.getElementById(id).addEventListener("change", updateLab);
    });
    ["sel-regime", "sel-fy"].forEach((id) => {
      document.getElementById(id).addEventListener("change", () => DATA && renderArms());
    });
    updateLab();

    const resp = await fetch("data/observatory_bundle.json");
    if (!resp.ok) {
      document.getElementById("headline-callout").textContent = "Failed to load observatory_bundle.json (HTTP " + resp.status + ").";
      return;
    }
    DATA = await resp.json();
    renderHeadline();
  }

  document.addEventListener("DOMContentLoaded", init);
})();
