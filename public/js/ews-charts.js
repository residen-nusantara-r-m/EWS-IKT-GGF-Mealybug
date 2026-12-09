/* Chart.js Rendering Module for EWS MealyBug IKT (Warm Daylight Palette) */
let pgTrendChart = null;
let mbDeltaChart = null;
let top10Chart = null;
let statusDonutChart = null;
let locationTraceChart = null;

const PG_COLORS = {
  "PG 1": "#059669",
  "PG 2": "#0284c7",
  "PG 3": "#d97706",
  "PG 4": "#7c3aed",
};

const STATUS_COLORS = {
  Minor: "#10b981",
  Mayor: "#f59e0b",
  Critical: "#dc2626",
};

function fmtPct(val, digits = 2) {
  return Number(val || 0).toLocaleString("id-ID", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  }) + "%";
}

function renderAllCharts(summary) {
  renderPGTrendChart(summary.trend);
  renderDeltaChart(summary.trend);
  renderTop10Chart(summary.top10);
  renderStatusDonut(summary.kpis, summary.pg_summary);
}

function renderPGTrendChart(trend) {
  const ctx = document.getElementById("chart-pg-trend");
  if (!ctx) return;
  if (pgTrendChart) pgTrendChart.destroy();

  const datasets = Object.keys(PG_COLORS).map((pg) => ({
    label: pg,
    data: trend.pg_series[pg] || [],
    borderColor: PG_COLORS[pg],
    backgroundColor: PG_COLORS[pg] + "22",
    borderWidth: 3,
    pointRadius: 4,
    pointHoverRadius: 6,
    tension: 0.25,
    spanGaps: true,
  }));

  pgTrendChart = new Chart(ctx, {
    type: "line",
    data: { labels: trend.labels, datasets },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: "index", intersect: false },
      plugins: {
        legend: { position: "bottom", labels: { usePointStyle: true, padding: 16, font: { weight: "700", size: 12 }, color: "#173326" } },
        tooltip: {
          callbacks: {
            label: (c) => c.raw === null ? `${c.dataset.label}: —` : `${c.dataset.label}: ${fmtPct(c.raw)}`,
          },
        },
      },
      scales: {
        x: { grid: { display: false }, ticks: { color: "#486355", font: { weight: "600" } } },
        y: {
          min: 0,
          suggestedMax: 4,
          grid: { color: "#ebe6d8" },
          ticks: { color: "#486355", callback: (v) => v + "%" },
        },
      },
    },
  });
}

function renderDeltaChart(trend) {
  const ctx = document.getElementById("chart-mb-delta");
  if (!ctx) return;
  if (mbDeltaChart) mbDeltaChart.destroy();

  const deltas = trend.delta_pp || [];
  const bgColors = deltas.map((d) => (d > 0.005 ? "#ef4444cc" : d < -0.005 ? "#10b981cc" : "#94a3b8aa"));
  const borderColors = deltas.map((d) => (d > 0.005 ? "#b91c1c" : d < -0.005 ? "#047857" : "#64748b"));

  mbDeltaChart = new Chart(ctx, {
    type: "bar",
    data: {
      labels: trend.labels,
      datasets: [
        {
          label: "Perubahan % MB vs Bulan Sebelumnya (pp)",
          data: deltas,
          backgroundColor: bgColors,
          borderColor: borderColors,
          borderWidth: 1.5,
          borderRadius: 6,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: (c) => {
              const v = Number(c.raw || 0);
              const tag = v > 0 ? "Naik +" : v < 0 ? "Turun " : "Stabil ";
              return `${tag}${v.toLocaleString("id-ID", { minimumFractionDigits: 2, maximumFractionDigits: 2 })} pp`;
            },
          },
        },
      },
      scales: {
        x: { grid: { display: false }, ticks: { color: "#486355", font: { weight: "600" } } },
        y: {
          grid: { color: "#ebe6d8" },
          ticks: {
            color: "#486355",
            callback: (v) => (v > 0 ? "+" + v : v) + " pp",
          },
        },
      },
    },
  });
}

function renderTop10Chart(top10) {
  const ctx = document.getElementById("chart-top10");
  if (!ctx) return;
  if (top10Chart) top10Chart.destroy();

  const annotations = {
    mayorLine: {
      type: "line", scaleID: "x", value: 2.5,
      borderColor: "#d97706", borderWidth: 1.8, borderDash: [4, 4],
    },
    critLine: {
      type: "line", scaleID: "x", value: 5,
      borderColor: "#dc2626", borderWidth: 2, borderDash: [6, 4],
    },
  };

  top10Chart = new Chart(ctx, {
    type: "bar",
    data: {
      labels: top10.map((r) => r.label),
      datasets: [
        {
          label: "% MB Puncak",
          data: top10.map((r) => r.peak_pct),
          backgroundColor: top10.map((r) => STATUS_COLORS[r.status] || "#059669"),
          borderRadius: 6,
        },
      ],
    },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        annotation: { annotations },
        tooltip: {
          callbacks: {
            label: (c) => `Puncak % MB: ${fmtPct(c.parsed.x)}`,
          },
        },
      },
      scales: {
        x: { min: 0, suggestedMax: 8, grid: { color: "#ebe6d8" }, ticks: { color: "#486355", callback: (v) => v + "%" } },
        y: { grid: { display: false }, ticks: { color: "#173326", font: { weight: "700", size: 11 } } },
      },
    },
  });
}

function renderStatusDonut(kpis, pgSummary) {
  const ctx = document.getElementById("chart-status-donut");
  if (ctx) {
    if (statusDonutChart) statusDonutChart.destroy();
    statusDonutChart = new Chart(ctx, {
      type: "doughnut",
      data: {
        labels: ["Minor (< 2,5%)", "Mayor (2,5–<5%)", "Critical (≥ 5%)"],
        datasets: [
          {
            data: [kpis.minor_locations || 0, kpis.mayor_locations || 0, kpis.critical_locations || 0],
            backgroundColor: ["#10b981", "#f59e0b", "#dc2626"],
            borderColor: "#fffdf8",
            borderWidth: 3,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: "62%",
        plugins: {
          legend: { position: "bottom", labels: { boxWidth: 10, padding: 10, font: { size: 11, weight: "700" } } },
        },
      },
    });
  }

  const host = document.getElementById("pg-summary-cards");
  if (host) {
    host.innerHTML = (pgSummary || []).map((row) => `
      <div style="display:flex;align-items:center;justify-content:space-between;padding:10px 14px;border-radius:12px;background:#faf7ee;border:1px solid #e4decb;">
        <div>
          <strong style="font-size:0.9rem;color:#173326;">${row.pg}</strong>
          <div style="font-size:0.75rem;color:#6c7f73;">${row.observations.toLocaleString("id-ID")} pengamatan · ${row.locations} lokasi · rata-rata ${fmtPct(row.avg_pct)}</div>
        </div>
        <span class="badge ${row.critical_locations > 0 ? "badge-critical" : "badge-minor"}">
          ${row.critical_locations} Critical
        </span>
      </div>
    `).join("");
  }
}

function renderLocationTraceChart(traceItem) {
  const ctx = document.getElementById("chart-location-trace");
  if (!ctx) return;
  if (locationTraceChart) locationTraceChart.destroy();

  const hist = traceItem.timeline || [];
  const labels = [...hist.map((h) => `${h.date} (${h.age})`), "Proyeksi +2 Mgg", "Proyeksi +4 Mgg"];
  const actualData = [...hist.map((h) => h.rate_pct), null, null];
  const lastVal = hist.length ? hist[hist.length - 1].rate_pct : traceItem.latest_rate * 100;
  const projData = new Array(Math.max(0, hist.length - 1)).fill(null);
  if (hist.length > 0) projData.push(lastVal);
  projData.push(Number((traceItem.proj_2w_rate * 100).toFixed(2)));
  projData.push(Number((traceItem.proj_4w_rate * 100).toFixed(2)));

  locationTraceChart = new Chart(ctx, {
    type: "line",
    data: {
      labels,
      datasets: [
        {
          label: "Histori Aktual (% MB)",
          data: actualData,
          borderColor: "#059669",
          backgroundColor: "#05966922",
          borderWidth: 3,
          pointRadius: 4,
          tension: 0.25,
        },
        {
          label: "Proyeksi Trace Kedepan (% MB)",
          data: projData,
          borderColor: "#dc2626",
          borderDash: [6, 4],
          borderWidth: 3,
          pointRadius: 5,
          tension: 0.25,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { position: "bottom", labels: { usePointStyle: true, font: { weight: "700" } } },
        annotation: {
          annotations: {
            critLine: { type: "line", scaleID: "y", value: 5, borderColor: "#dc2626", borderWidth: 1.5, borderDash: [4, 4] },
          },
        },
      },
      scales: {
        x: { grid: { display: false }, ticks: { maxRotation: 25, font: { size: 10 } } },
        y: { min: 0, suggestedMax: 6, grid: { color: "#ebe6d8" }, ticks: { callback: (v) => v + "%" } },
      },
    },
  });
}
