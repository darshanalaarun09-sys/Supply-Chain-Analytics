(() => {
  "use strict";

  const PALETTE = {
    navy: "#0f2744",
    blue: "#0078d4",
    blueLight: "rgba(0, 120, 212, 0.14)",
    teal: "#0e7c66",
    tealLight: "rgba(14, 124, 102, 0.14)",
    coral: "#c93b3b",
    coralLight: "rgba(201, 59, 59, 0.16)",
    amber: "#d48806",
    slate: "#64748b",
    grid: "#e7edf5",
  };

  let DATA = null;
  const charts = {};
  const state = {
    year: "",
    market: "",
    region: "",
    mode: "",
    segment: "",
  };

  // Formatters
  const fmtInt = (n) => Math.round(n).toLocaleString("en-US");
  const fmtUSD = (n, decimals = 2) =>
    n.toLocaleString("en-US", { style: "currency", currency: "USD", minimumFractionDigits: decimals, maximumFractionDigits: decimals });
  const fmtUSDShort = (n) => {
    const abs = Math.abs(n);
    const sign = n < 0 ? "-" : "";
    if (abs >= 1e6) return `${sign}$${(abs / 1e6).toFixed(2)}M`;
    if (abs >= 1e3) return `${sign}$${(abs / 1e3).toFixed(abs >= 1e5 ? 1 : 2)}K`;
    return `${sign}$${abs.toFixed(0)}`;
  };
  const fmtPct = (ratio, dec = 2) => `${(ratio * 100).toFixed(dec)}%`;
  const trunc = (s, n = 28) => (s.length > n ? s.slice(0, n - 1) + "…" : s);

  function showError(msg) {
    const el = document.getElementById("loadError");
    el.textContent = msg;
    el.classList.remove("hidden");
  }

  function makeChart(id, config) {
    const canvas = document.getElementById(id);
    if (!canvas) return;
    if (charts[id]) charts[id].destroy();
    if (typeof Chart === "undefined") {
      showError("Chart.js failed to load from CDN. Check internet connection and reload.");
      return;
    }
    config.options = config.options || {};
    config.options.responsive = true;
    config.options.maintainAspectRatio = false;
    config.options.animation = { duration: 240 };
    charts[id] = new Chart(canvas, config);
  }

  const baseGrid = { color: PALETTE.grid, drawBorder: false };

  // Filter helpers
  function match4D(yi, mi, si, ci) {
    if (state.year !== "" && yi !== Number(state.year)) return false;
    if (state.market !== "" && mi !== Number(state.market)) return false;
    if (state.mode !== "" && si !== Number(state.mode)) return false;
    if (state.segment !== "" && ci !== Number(state.segment)) return false;
    return true;
  }

  function match5D(row) {
    if (!match4D(row[0], row[1], row[3], row[4])) return false;
    if (state.region !== "" && row[2] !== Number(state.region)) return false;
    return true;
  }

  function populateSelect(id, items, labelFn, allLabel) {
    const sel = document.getElementById(id);
    const prev = sel.value;
    sel.innerHTML = "";
    const optAll = document.createElement("option");
    optAll.value = "";
    optAll.textContent = allLabel;
    sel.appendChild(optAll);
    items.forEach(({ value, label }) => {
      const o = document.createElement("option");
      o.value = String(value);
      o.textContent = label;
      sel.appendChild(o);
    });
    if ([...sel.options].some((o) => o.value === prev)) sel.value = prev;
  }

  function populateRegionCascade() {
    const selectedMarketName = state.market !== "" ? DATA.dims.markets[Number(state.market)] : "";
    const opts = [];
    DATA.dims.regions.forEach((rg, idx) => {
      if (!selectedMarketName || DATA.dims.region_to_market[rg] === selectedMarketName) {
        opts.push({ value: idx, label: rg });
      }
    });
    const prevRegion = state.region;
    populateSelect("fRegion", opts, null, selectedMarketName ? `All ${selectedMarketName} Regions (${opts.length})` : `All ${DATA.dims.regions.length} Regions`);
    if (prevRegion !== "" && !opts.some((o) => String(o.value) === prevRegion)) {
      state.region = "";
      document.getElementById("fRegion").value = "";
    }
  }

  function updateFilterBanner() {
    const active = [];
    if (state.year !== "") {
      const y = DATA.dims.years[Number(state.year)];
      active.push(`Year: ${y === 2018 ? "2018 (Jan only*)" : y}`);
    }
    if (state.market !== "") active.push(`Market: ${DATA.dims.markets[Number(state.market)]}`);
    if (state.region !== "") active.push(`Region: ${DATA.dims.regions[Number(state.region)]}`);
    if (state.mode !== "") active.push(`Mode: ${DATA.dims.modes[Number(state.mode)]}`);
    if (state.segment !== "") active.push(`Segment: ${DATA.dims.segments[Number(state.segment)]}`);

    document.getElementById("filterSummary").textContent = active.length
      ? `Active filters (${active.length}): ${active.join(" · ")}`
      : "Showing full verified dataset (unfiltered)";

    document.getElementById("regionNote").classList.toggle("hidden", state.region === "");
  }

  // Main Render
  function renderAll() {
    updateFilterBanner();

    // Aggregate Core 5D cube
    let items = 0, orders = 0, units = 0, gross = 0, net = 0, profit = 0;
    let shipped = 0, late = 0, ontime = 0, advance = 0, negProfit = 0;
    let actualSum = 0, schedSum = 0, delaySum = 0;

    const byMarket = DATA.dims.markets.map((m) => ({ label: m, gross: 0, profit: 0 }));
    const byRegion = DATA.dims.regions.map((r) => ({ label: r, profit: 0, gross: 0, shipped: 0, late: 0 }));
    const byMode = DATA.dims.modes.map((m) => ({ label: m, shipped: 0, late: 0, ontime: 0, advance: 0, actualSum: 0, schedSum: 0 }));
    const bySegment = DATA.dims.segments.map((s) => ({ label: s, gross: 0, profit: 0, orders: 0, shipped: 0, late: 0 }));

    for (const r of DATA.core) {
      if (!match5D(r)) continue;
      // [yi, mi, ri, si, ci, items, orders, units, gross, net, profit, shipped, late, ontime, advance, neg_profit, actual_sum, sched_sum, delay_sum]
      const mi = r[1], ri = r[2], si = r[3], ci = r[4];
      items += r[5]; orders += r[6]; units += r[7];
      gross += r[8]; net += r[9]; profit += r[10];
      shipped += r[11]; late += r[12]; ontime += r[13]; advance += r[14]; negProfit += r[15];
      actualSum += r[16]; schedSum += r[17]; delaySum += r[18];

      byMarket[mi].gross += r[8];
      byMarket[mi].profit += r[10];

      byRegion[ri].gross += r[8];
      byRegion[ri].profit += r[10];
      byRegion[ri].shipped += r[11];
      byRegion[ri].late += r[12];

      byMode[si].shipped += r[11];
      byMode[si].late += r[12];
      byMode[si].ontime += r[13];
      byMode[si].advance += r[14];
      byMode[si].actualSum += r[16];
      byMode[si].schedSum += r[17];

      bySegment[ci].gross += r[8];
      bySegment[ci].profit += r[10];
      bySegment[ci].orders += r[6];
      bySegment[ci].shipped += r[11];
      bySegment[ci].late += r[12];
    }

    const netMargin = net > 0 ? profit / net : 0;
    const grossMargin = gross > 0 ? profit / gross : 0;
    const lateRate = shipped > 0 ? late / shipped : 0;
    const ontimeRate = shipped > 0 ? ontime / shipped : 0;
    const advanceRate = shipped > 0 ? advance / shipped : 0;
    const combinedRate = shipped > 0 ? (ontime + advance) / shipped : 0;
    const avgDelay = shipped > 0 ? delaySum / shipped : 0;
    const avgActual = shipped > 0 ? actualSum / shipped : 0;
    const avgSched = shipped > 0 ? schedSum / shipped : 0;
    const discountTotal = gross - net;
    const negPct = items > 0 ? negProfit / items : 0;

    // Overview KPIs
    document.getElementById("kpiGrossSales").textContent = fmtUSDShort(gross);
    document.getElementById("kpiGrossAov").textContent = `Exact: ${fmtUSD(gross)} · AOV: ${orders > 0 ? fmtUSD(gross / orders) : "—"}`;
    document.getElementById("kpiNetSales").textContent = fmtUSDShort(net);
    document.getElementById("kpiDiscountSub").textContent = `Discounts: ${fmtUSDShort(discountTotal)}`;
    document.getElementById("kpiProfit").textContent = fmtUSDShort(profit);
    document.getElementById("kpiProfitOrder").textContent = `Avg/Order: ${orders > 0 ? fmtUSD(profit / orders) : "—"}`;
    document.getElementById("kpiNetMargin").textContent = fmtPct(netMargin);
    document.getElementById("kpiOrders").textContent = fmtInt(orders);
    document.getElementById("kpiItems").textContent = fmtInt(items);
    document.getElementById("kpiItemsPerOrder").textContent = `Avg items/order: ${orders > 0 ? (items / orders).toFixed(2) : "—"}`;
    document.getElementById("kpiUnits").textContent = fmtInt(units);
    document.getElementById("kpiLateRate").textContent = shipped > 0 ? fmtPct(lateRate) : "—";
    document.getElementById("kpiShippedSub").textContent = `${fmtInt(late)} / ${fmtInt(shipped)} shipped`;

    // Delivery KPIs
    document.getElementById("delLateRate").textContent = shipped > 0 ? fmtPct(lateRate) : "—";
    document.getElementById("delLateCount").textContent = `${fmtInt(late)} late items`;
    document.getElementById("delOnTimeRate").textContent = shipped > 0 ? fmtPct(ontimeRate) : "—";
    document.getElementById("delOnTimeCount").textContent = `${fmtInt(ontime)} items (sched = actual)`;
    document.getElementById("delAdvanceRate").textContent = shipped > 0 ? fmtPct(advanceRate) : "—";
    document.getElementById("delAdvanceCount").textContent = `${fmtInt(advance)} early items`;
    document.getElementById("delCombinedRate").textContent = shipped > 0 ? fmtPct(combinedRate) : "—";
    document.getElementById("delAvgDelay").textContent = shipped > 0 ? `${avgDelay >= 0 ? "+" : ""}${avgDelay.toFixed(3)} d` : "—";
    document.getElementById("delActualSched").textContent = shipped > 0 ? `${avgActual.toFixed(2)} act vs ${avgSched.toFixed(2)} sch` : "No shipped items";

    // Profitability KPIs
    document.getElementById("profGross").textContent = fmtUSDShort(gross);
    document.getElementById("profNet").textContent = fmtUSDShort(net);
    document.getElementById("profDiscRate").textContent = `Discount: ${gross > 0 ? fmtPct(discountTotal / gross) : "—"} (${fmtUSDShort(discountTotal)})`;
    document.getElementById("profMargin").textContent = fmtPct(netMargin);
    document.getElementById("profGrossMargin").textContent = `Gross margin: ${fmtPct(grossMargin)}`;
    document.getElementById("profNegPct").textContent = fmtPct(negPct);
    document.getElementById("profNegCount").textContent = `${fmtInt(negProfit)} of ${fmtInt(items)} items`;

    // Aggregate Monthly 4D Cube
    const byMonth = DATA.dims.months.map((m) => ({ label: m, gross: 0, profit: 0, shipped: 0, late: 0 }));
    for (const r of DATA.monthly) {
      // [ymi, yi, mi, si, ci, gross, net, profit, orders, shipped, late]
      if (!match4D(r[1], r[2], r[3], r[4])) continue;
      const ymi = r[0];
      byMonth[ymi].gross += r[5];
      byMonth[ymi].profit += r[7];
      byMonth[ymi].shipped += r[9];
      byMonth[ymi].late += r[10];
    }
    const activeMonths = byMonth.filter((m) => m.gross > 0 || m.shipped > 0);

    // Chart 1: Overview Monthly Sales & Profit Trend
    makeChart("chOverviewTrend", {
      type: "line",
      data: {
        labels: activeMonths.map((m) => (m.label === "2018-01" ? "2018-01*" : m.label)),
        datasets: [
          {
            label: "Gross Sales",
            data: activeMonths.map((m) => Number(m.gross.toFixed(2))),
            borderColor: PALETTE.blue,
            backgroundColor: PALETTE.blueLight,
            borderWidth: 2,
            pointRadius: 2,
            tension: 0.25,
            fill: true,
          },
          {
            label: "Total Profit",
            data: activeMonths.map((m) => Number(m.profit.toFixed(2))),
            borderColor: PALETTE.teal,
            backgroundColor: "transparent",
            borderWidth: 2,
            pointRadius: 2,
            tension: 0.25,
            yAxisID: "y1",
          },
        ],
      },
      options: {
        interaction: { mode: "index", intersect: false },
        plugins: {
          tooltip: { callbacks: { label: (ctx) => `${ctx.dataset.label}: ${fmtUSD(ctx.parsed.y)}` } },
        },
        scales: {
          x: { grid: { display: false }, ticks: { maxTicksLimit: 10, font: { size: 11 } } },
          y: { grid: baseGrid, ticks: { callback: (v) => fmtUSDShort(v) } },
          y1: { position: "right", grid: { drawOnChartArea: false }, ticks: { callback: (v) => fmtUSDShort(v) } },
        },
      },
    });

    // Chart 2: Market Sales & Profit
    const mkFiltered = byMarket.filter((m) => m.gross > 0 || m.profit !== 0);
    makeChart("chMarketSales", {
      type: "bar",
      data: {
        labels: mkFiltered.map((m) => m.label),
        datasets: [
          { label: "Gross Sales", data: mkFiltered.map((m) => Number(m.gross.toFixed(2))), backgroundColor: PALETTE.blue, borderRadius: 5 },
          { label: "Total Profit", data: mkFiltered.map((m) => Number(m.profit.toFixed(2))), backgroundColor: PALETTE.teal, borderRadius: 5 },
        ],
      },
      options: {
        plugins: { tooltip: { callbacks: { label: (c) => `${c.dataset.label}: ${fmtUSD(c.parsed.y)}` } } },
        scales: {
          x: { grid: { display: false } },
          y: { grid: baseGrid, ticks: { callback: (v) => fmtUSDShort(v) } },
        },
      },
    });

    // Chart 3: Top 12 Regions by Profit
    const topRegions = [...byRegion].filter((r) => r.gross > 0).sort((a, b) => b.profit - a.profit).slice(0, 12);
    makeChart("chRegionProfit", {
      type: "bar",
      data: {
        labels: topRegions.map((r) => r.label),
        datasets: [{ label: "Total Profit", data: topRegions.map((r) => Number(r.profit.toFixed(2))), backgroundColor: PALETTE.teal, borderRadius: 4 }],
      },
      options: {
        indexAxis: "y",
        plugins: {
          legend: { display: false },
          tooltip: { callbacks: { label: (c) => `Profit: ${fmtUSD(c.parsed.x)}` } },
        },
        scales: {
          x: { grid: baseGrid, ticks: { callback: (v) => fmtUSDShort(v) } },
          y: { grid: { display: false }, ticks: { font: { size: 11 } } },
        },
      },
    });

    // Chart 4: Overview Late Rate by Shipping Mode
    const mdActive = byMode.filter((m) => m.shipped > 0);
    makeChart("chOverviewModeLate", {
      type: "bar",
      data: {
        labels: mdActive.map((m) => m.label),
        datasets: [{
          label: "Late Delivery Rate (%)",
          data: mdActive.map((m) => Number(((m.late / m.shipped) * 100).toFixed(2))),
          backgroundColor: mdActive.map((m) => (m.late / m.shipped >= 0.75 ? PALETTE.coral : PALETTE.blue)),
          borderRadius: 6,
        }],
      },
      options: {
        plugins: {
          legend: { display: false },
          tooltip: { callbacks: { label: (c) => `Late Rate: ${c.parsed.y.toFixed(2)}%` } },
        },
        scales: {
          x: { grid: { display: false } },
          y: { grid: baseGrid, max: 100, ticks: { callback: (v) => `${v}%` } },
        },
      },
    });

    // TAB 2: Delivery Charts
    makeChart("chSchedVsActual", {
      type: "bar",
      data: {
        labels: mdActive.map((m) => m.label),
        datasets: [
          { label: "Avg Scheduled Days", data: mdActive.map((m) => Number((m.schedSum / m.shipped).toFixed(2))), backgroundColor: "#93c5fd", borderRadius: 5 },
          { label: "Avg Actual Days", data: mdActive.map((m) => Number((m.actualSum / m.shipped).toFixed(2))), backgroundColor: PALETTE.navy, borderRadius: 5 },
        ],
      },
      options: {
        plugins: { tooltip: { callbacks: { label: (c) => `${c.dataset.label}: ${c.parsed.y.toFixed(2)} days` } } },
        scales: { x: { grid: { display: false } }, y: { grid: baseGrid, beginAtZero: true } },
      },
    });

    makeChart("chModeOutcomes", {
      type: "bar",
      data: {
        labels: mdActive.map((m) => m.label),
        datasets: [
          { label: "Late Delivery", data: mdActive.map((m) => m.late), backgroundColor: PALETTE.coral, borderRadius: 2 },
          { label: "Exact On-Time", data: mdActive.map((m) => m.ontime), backgroundColor: PALETTE.blue, borderRadius: 2 },
          { label: "Advance / Early", data: mdActive.map((m) => m.advance), backgroundColor: PALETTE.teal, borderRadius: 2 },
        ],
      },
      options: {
        plugins: { tooltip: { callbacks: { label: (c) => `${c.dataset.label}: ${fmtInt(c.parsed.y)} items` } } },
        scales: {
          x: { stacked: true, grid: { display: false } },
          y: { stacked: true, grid: baseGrid, ticks: { callback: (v) => fmtInt(v) } },
        },
      },
    });

    makeChart("chMonthlyLate", {
      type: "line",
      data: {
        labels: activeMonths.map((m) => (m.label === "2018-01" ? "2018-01*" : m.label)),
        datasets: [{
          label: "Late Delivery Rate (Shipped %)",
          data: activeMonths.map((m) => (m.shipped > 0 ? Number(((m.late / m.shipped) * 100).toFixed(2)) : null)),
          borderColor: PALETTE.coral,
          backgroundColor: PALETTE.coralLight,
          borderWidth: 2,
          pointRadius: 2.5,
          tension: 0.2,
          fill: true,
        }],
      },
      options: {
        plugins: {
          legend: { display: false },
          tooltip: { callbacks: { label: (c) => `Late Rate: ${c.parsed.y.toFixed(2)}%` } },
        },
        scales: {
          x: { grid: { display: false }, ticks: { maxTicksLimit: 10, font: { size: 11 } } },
          y: { grid: baseGrid, ticks: { callback: (v) => `${v}%` }, suggestedMin: 40, suggestedMax: 70 },
        },
      },
    });

    const regLate = [...byRegion].filter((r) => r.shipped > 0).sort((a, b) => b.late / b.shipped - a.late / a.shipped);
    makeChart("chRegionLate", {
      type: "bar",
      data: {
        labels: regLate.map((r) => r.label),
        datasets: [{
          label: "Late Rate (%)",
          data: regLate.map((r) => Number(((r.late / r.shipped) * 100).toFixed(2))),
          backgroundColor: regLate.map((r) => (r.late / r.shipped >= 0.58 ? PALETTE.coral : PALETTE.blue)),
          borderRadius: 3,
        }],
      },
      options: {
        indexAxis: "y",
        plugins: {
          legend: { display: false },
          tooltip: { callbacks: { label: (c) => `Late Rate: ${c.parsed.x.toFixed(2)}%` } },
        },
        scales: {
          x: { grid: baseGrid, max: 100, ticks: { callback: (v) => `${v}%` } },
          y: { grid: { display: false }, ticks: { font: { size: 10.5 } } },
        },
      },
    });

    // TAB 3: Products 4D Cube
    const prodAgg = new Map();
    for (const r of DATA.products) {
      // [yi, mi, si, ci, pi, gross, profit, units, items]
      if (!match4D(r[0], r[1], r[2], r[3])) continue;
      const pi = r[4];
      const cur = prodAgg.get(pi) || { gross: 0, profit: 0, units: 0, items: 0 };
      cur.gross += r[5];
      cur.profit += r[6];
      cur.units += r[7];
      cur.items += r[8];
      prodAgg.set(pi, cur);
    }
    const prodList = [...prodAgg.entries()].map(([pi, v]) => ({ name: DATA.dims.products[pi], ...v }));
    const top10Sales = [...prodList].sort((a, b) => b.gross - a.gross).slice(0, 10);
    const top10Profit = [...prodList].sort((a, b) => b.profit - a.profit).slice(0, 10);
    const lossSkus = [...prodList].filter((p) => p.profit < 0).sort((a, b) => a.profit - b.profit).slice(0, 10);

    makeChart("chTopSales", {
      type: "bar",
      data: {
        labels: top10Sales.map((p) => trunc(p.name, 30)),
        datasets: [{ label: "Gross Sales", data: top10Sales.map((p) => Number(p.gross.toFixed(2))), backgroundColor: PALETTE.blue, borderRadius: 4 }],
      },
      options: {
        indexAxis: "y",
        plugins: {
          legend: { display: false },
          tooltip: { callbacks: { title: (items) => top10Sales[items[0].dataIndex].name, label: (c) => `Gross Sales: ${fmtUSD(c.parsed.x)}` } },
        },
        scales: { x: { grid: baseGrid, ticks: { callback: (v) => fmtUSDShort(v) } }, y: { grid: { display: false }, ticks: { font: { size: 11 } } } },
      },
    });

    makeChart("chTopProfit", {
      type: "bar",
      data: {
        labels: top10Profit.map((p) => trunc(p.name, 30)),
        datasets: [{ label: "Total Profit", data: top10Profit.map((p) => Number(p.profit.toFixed(2))), backgroundColor: PALETTE.teal, borderRadius: 4 }],
      },
      options: {
        indexAxis: "y",
        plugins: {
          legend: { display: false },
          tooltip: { callbacks: { title: (items) => top10Profit[items[0].dataIndex].name, label: (c) => `Profit: ${fmtUSD(c.parsed.x)}` } },
        },
        scales: { x: { grid: baseGrid, ticks: { callback: (v) => fmtUSDShort(v) } }, y: { grid: { display: false }, ticks: { font: { size: 11 } } } },
      },
    });

    makeChart("chLossProducts", {
      type: "bar",
      data: {
        labels: lossSkus.length ? lossSkus.map((p) => trunc(p.name, 30)) : ["No loss-making SKUs in filter"],
        datasets: [{
          label: "Cumulative Loss",
          data: lossSkus.length ? lossSkus.map((p) => Number(p.profit.toFixed(2))) : [0],
          backgroundColor: PALETTE.coral,
          borderRadius: 4,
        }],
      },
      options: {
        indexAxis: "y",
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              title: (its) => (lossSkus.length ? lossSkus[its[0].dataIndex].name : "None"),
              label: (c) => `Profit: ${fmtUSD(c.parsed.x)}`,
            },
          },
        },
        scales: { x: { grid: baseGrid, ticks: { callback: (v) => fmtUSDShort(v) } }, y: { grid: { display: false }, ticks: { font: { size: 11 } } } },
      },
    });

    // TAB 4: Discount & Payment Risk 4D Cube
    const discAgg = DATA.dims.discount_bands.map((b) => ({ label: b, gross: 0, net: 0, profit: 0 }));
    for (const r of DATA.discounts) {
      // [yi, mi, si, ci, di, gross, net, profit, items, neg_profit]
      if (!match4D(r[0], r[1], r[2], r[3])) continue;
      const di = r[4];
      discAgg[di].gross += r[5];
      discAgg[di].net += r[6];
      discAgg[di].profit += r[7];
    }

    makeChart("chDiscountVol", {
      type: "bar",
      data: {
        labels: discAgg.map((d) => d.label),
        datasets: [
          { label: "Gross Sales", data: discAgg.map((d) => Number(d.gross.toFixed(2))), backgroundColor: PALETTE.blue, borderRadius: 4 },
          { label: "Net Sales", data: discAgg.map((d) => Number(d.net.toFixed(2))), backgroundColor: PALETTE.navy, borderRadius: 4 },
          { label: "Total Profit", data: discAgg.map((d) => Number(d.profit.toFixed(2))), backgroundColor: PALETTE.teal, borderRadius: 4 },
        ],
      },
      options: {
        plugins: { tooltip: { callbacks: { label: (c) => `${c.dataset.label}: ${fmtUSD(c.parsed.y)}` } } },
        scales: { x: { grid: { display: false }, ticks: { font: { size: 10.5 } } }, y: { grid: baseGrid, ticks: { callback: (v) => fmtUSDShort(v) } } },
      },
    });

    makeChart("chDiscountMargin", {
      type: "bar",
      data: {
        labels: discAgg.map((d) => d.label),
        datasets: [{
          label: "Net Profit Margin (%)",
          data: discAgg.map((d) => (d.net > 0 ? Number(((d.profit / d.net) * 100).toFixed(2)) : 0)),
          backgroundColor: PALETTE.blue,
          borderRadius: 5,
        }],
      },
      options: {
        plugins: {
          legend: { display: false },
          tooltip: { callbacks: { label: (c) => `Net Margin: ${c.parsed.y.toFixed(2)}%` } },
        },
        scales: { x: { grid: { display: false }, ticks: { font: { size: 10.5 } } }, y: { grid: baseGrid, ticks: { callback: (v) => `${v}%` }, beginAtZero: true } },
      },
    });

    const stAgg = DATA.dims.order_statuses.map((s) => ({ label: s, gross: 0 }));
    const pyAgg = DATA.dims.payment_types.map((p) => ({ label: p, gross: 0, risk: 0 }));
    for (const r of DATA.payments) {
      // [yi, mi, si, ci, sti, pyi, items, gross]
      if (!match4D(r[0], r[1], r[2], r[3])) continue;
      const sti = r[4], pyi = r[5];
      const stName = DATA.dims.order_statuses[sti];
      stAgg[sti].gross += r[7];
      pyAgg[pyi].gross += r[7];
      if (stName === "CANCELED" || stName === "SUSPECTED_FRAUD") {
        pyAgg[pyi].risk += r[7];
      }
    }
    const stSorted = [...stAgg].filter((s) => s.gross > 0).sort((a, b) => b.gross - a.gross);
    makeChart("chOrderStatus", {
      type: "bar",
      data: {
        labels: stSorted.map((s) => s.label),
        datasets: [{
          label: "Gross Sales",
          data: stSorted.map((s) => Number(s.gross.toFixed(2))),
          backgroundColor: stSorted.map((s) => (s.label === "CANCELED" || s.label === "SUSPECTED_FRAUD" ? PALETTE.coral : PALETTE.blue)),
          borderRadius: 4,
        }],
      },
      options: {
        indexAxis: "y",
        plugins: { legend: { display: false }, tooltip: { callbacks: { label: (c) => `Gross Sales: ${fmtUSD(c.parsed.x)}` } } },
        scales: { x: { grid: baseGrid, ticks: { callback: (v) => fmtUSDShort(v) } }, y: { grid: { display: false }, ticks: { font: { size: 10.5 } } } },
      },
    });

    makeChart("chPaymentRisk", {
      type: "bar",
      data: {
        labels: pyAgg.map((p) => p.label),
        datasets: [
          { label: "Total Gross Sales", data: pyAgg.map((p) => Number(p.gross.toFixed(2))), backgroundColor: PALETTE.blue, borderRadius: 5 },
          { label: "Canceled + Fraud Gross", data: pyAgg.map((p) => Number(p.risk.toFixed(2))), backgroundColor: PALETTE.coral, borderRadius: 5 },
        ],
      },
      options: {
        plugins: { tooltip: { callbacks: { label: (c) => `${c.dataset.label}: ${fmtUSD(c.parsed.y)}` } } },
        scales: { x: { grid: { display: false } }, y: { grid: baseGrid, ticks: { callback: (v) => fmtUSDShort(v) } } },
      },
    });

    // TAB 5: Customer Segments
    const segActive = bySegment.filter((s) => s.gross > 0 || s.orders > 0);
    makeChart("chSegSales", {
      type: "bar",
      data: {
        labels: segActive.map((s) => s.label),
        datasets: [
          { label: "Gross Sales", data: segActive.map((s) => Number(s.gross.toFixed(2))), backgroundColor: PALETTE.blue, borderRadius: 5 },
          { label: "Total Profit", data: segActive.map((s) => Number(s.profit.toFixed(2))), backgroundColor: PALETTE.teal, borderRadius: 5 },
        ],
      },
      options: {
        plugins: { tooltip: { callbacks: { label: (c) => `${c.dataset.label}: ${fmtUSD(c.parsed.y)}` } } },
        scales: { x: { grid: { display: false } }, y: { grid: baseGrid, ticks: { callback: (v) => fmtUSDShort(v) } } },
      },
    });

    makeChart("chSegOrdersAov", {
      type: "bar",
      data: {
        labels: segActive.map((s) => s.label),
        datasets: [
          { label: "Unique Orders", data: segActive.map((s) => s.orders), backgroundColor: PALETTE.blue, borderRadius: 5, yAxisID: "y" },
          { label: "Gross AOV ($)", data: segActive.map((s) => (s.orders > 0 ? Number((s.gross / s.orders).toFixed(2)) : 0)), backgroundColor: PALETTE.amber, borderRadius: 5, yAxisID: "y1" },
        ],
      },
      options: {
        plugins: {
          tooltip: {
            callbacks: {
              label: (c) => (c.datasetIndex === 0 ? `Unique Orders: ${fmtInt(c.parsed.y)}` : `Gross AOV: ${fmtUSD(c.parsed.y)}`),
            },
          },
        },
        scales: {
          x: { grid: { display: false } },
          y: { grid: baseGrid, ticks: { callback: (v) => fmtInt(v) } },
          y1: { position: "right", grid: { drawOnChartArea: false }, ticks: { callback: (v) => `$${v}` } },
        },
      },
    });

    makeChart("chSegLate", {
      type: "bar",
      data: {
        labels: segActive.map((s) => s.label),
        datasets: [{
          label: "Late Rate (%)",
          data: segActive.map((s) => (s.shipped > 0 ? Number(((s.late / s.shipped) * 100).toFixed(2)) : 0)),
          backgroundColor: PALETTE.coral,
          borderRadius: 6,
        }],
      },
      options: {
        plugins: { legend: { display: false }, tooltip: { callbacks: { label: (c) => `Late Rate: ${c.parsed.y.toFixed(2)}%` } } },
        scales: { x: { grid: { display: false } }, y: { grid: baseGrid, max: 100, ticks: { callback: (v) => `${v}%` } } },
      },
    });
  }

  function renderStaticSections() {
    // Top 12 Categories (portfolio summary)
    const topCats = DATA.categories.slice(0, 12);
    makeChart("chCategories", {
      type: "bar",
      data: {
        labels: topCats.map((c) => trunc(c.category, 22)),
        datasets: [
          { label: "Gross Sales", data: topCats.map((c) => c.gross), backgroundColor: PALETTE.blue, borderRadius: 3 },
          { label: "Total Profit", data: topCats.map((c) => c.profit), backgroundColor: PALETTE.teal, borderRadius: 3 },
        ],
      },
      options: {
        indexAxis: "y",
        plugins: { tooltip: { callbacks: { label: (c) => `${c.dataset.label}: ${fmtUSD(c.parsed.x)}` } } },
        scales: { x: { grid: baseGrid, ticks: { callback: (v) => fmtUSDShort(v) } }, y: { grid: { display: false }, ticks: { font: { size: 10.5 } } } },
      },
    });

    // Customer Repeat Cohorts chart + table
    makeChart("chCohorts", {
      type: "bar",
      data: {
        labels: DATA.cohorts.map((c) => c.cohort),
        datasets: [
          { label: "% of Customers", data: DATA.cohorts.map((c) => c.customer_pct), backgroundColor: "#93c5fd", borderRadius: 5 },
          { label: "% of Gross Sales", data: DATA.cohorts.map((c) => c.sales_pct), backgroundColor: PALETTE.navy, borderRadius: 5 },
        ],
      },
      options: {
        plugins: { tooltip: { callbacks: { label: (c) => `${c.dataset.label}: ${c.parsed.y.toFixed(2)}%` } } },
        scales: { x: { grid: { display: false } }, y: { grid: baseGrid, max: 100, ticks: { callback: (v) => `${v}%` } } },
      },
    });

    const tbody = document.querySelector("#tblCohorts tbody");
    tbody.innerHTML = DATA.cohorts
      .map(
        (c) => `<tr>
          <td><strong>${c.cohort}</strong></td>
          <td class="num">${fmtInt(c.customers)}</td>
          <td class="num">${c.customer_pct.toFixed(2)}%</td>
          <td class="num">${fmtInt(c.orders)}</td>
          <td class="num">${fmtUSDShort(c.gross)}</td>
          <td class="num"><strong>${c.sales_pct.toFixed(2)}%</strong></td>
        </tr>`
      )
      .join("");

    // Resolve Power BI screenshots path (GitHub Pages vs. local preview from live-demo/)
    const isGitHubPages = window.location.hostname.endsWith("github.io");
    const shotBase = isGitHubPages ? "powerbi_screenshots/" : "../images/powerbi_screenshots/";
    document.querySelectorAll("#pbiGallery .gallery-item").forEach((el) => {
      const file = el.getAttribute("data-shot");
      const url = shotBase + file;
      el.href = url;
      const img = el.querySelector("img");
      img.src = url;
      img.onerror = () => {
        const alt = isGitHubPages
          ? `https://raw.githubusercontent.com/darshanalaarun09-sys/Supply-Chain-Analytics/main/images/powerbi_screenshots/${file}`
          : `powerbi_screenshots/${file}`;
        if (img.src !== alt) {
          img.src = alt;
          el.href = alt;
        }
      };
    });
  }

  function switchTab(tabId) {
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.toggle("active", b.dataset.tab === tabId));
    document.querySelectorAll(".tab-panel").forEach((p) => p.classList.toggle("active", p.id === `tab-${tabId}`));
    // Hide sticky filter bar on About tab for cleaner reading
    document.getElementById("filterBar").classList.toggle("hidden", tabId === "about");
    // Resize Chart.js canvases cleanly after becoming visible
    setTimeout(() => Object.values(charts).forEach((ch) => ch.resize()), 50);
  }

  function wireEvents() {
    document.querySelectorAll(".tab-btn").forEach((btn) => {
      btn.addEventListener("click", () => switchTab(btn.dataset.tab));
    });
    document.querySelectorAll("[data-tab-jump]").forEach((a) => {
      a.addEventListener("click", (e) => {
        e.preventDefault();
        switchTab(a.getAttribute("data-tab-jump"));
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    });

    document.getElementById("fYear").addEventListener("change", (e) => { state.year = e.target.value; renderAll(); });
    document.getElementById("fMarket").addEventListener("change", (e) => {
      state.market = e.target.value;
      populateRegionCascade();
      renderAll();
    });
    document.getElementById("fRegion").addEventListener("change", (e) => { state.region = e.target.value; renderAll(); });
    document.getElementById("fMode").addEventListener("change", (e) => { state.mode = e.target.value; renderAll(); });
    document.getElementById("fSegment").addEventListener("change", (e) => { state.segment = e.target.value; renderAll(); });

    document.getElementById("btnReset").addEventListener("click", () => {
      state.year = ""; state.market = ""; state.region = ""; state.mode = ""; state.segment = "";
      document.getElementById("fYear").value = "";
      document.getElementById("fMarket").value = "";
      populateRegionCascade();
      document.getElementById("fRegion").value = "";
      document.getElementById("fMode").value = "";
      document.getElementById("fSegment").value = "";
      renderAll();
    });
  }

  async function init() {
    try {
      const resp = await fetch("data/demo_data.json");
      if (!resp.ok) throw new Error(`HTTP ${resp.status} loading data/demo_data.json`);
      DATA = await resp.json();

      populateSelect("fYear", DATA.dims.years.map((y, i) => ({ value: i, label: y === 2018 ? "2018 (Jan only*)" : String(y) })), null, "All Years (2015–2018*)");
      populateSelect("fMarket", DATA.dims.markets.map((m, i) => ({ value: i, label: m })), null, "All Markets");
      populateRegionCascade();
      populateSelect("fMode", DATA.dims.modes.map((m, i) => ({ value: i, label: m })), null, "All Modes");
      populateSelect("fSegment", DATA.dims.segments.map((s, i) => ({ value: i, label: s })), null, "All Segments");

      wireEvents();
      renderStaticSections();
      renderAll();
    } catch (err) {
      showError(`Failed to initialize live demo: ${err.message}. Serve this folder via HTTP (e.g., GitHub Pages or python -m http.server).`);
      console.error(err);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
