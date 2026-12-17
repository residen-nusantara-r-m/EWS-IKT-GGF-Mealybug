/* Dashboard Orchestration & Backend API Synchronization */
let currentTracePage = 0;
let currentLogPage = 0;
let cachedTraceItems = [];
let activeModalTrace = null;
let debounceTimer = null;

function currentFilterParams() {
  return new URLSearchParams({
    pg: document.getElementById("filter-pg")?.value || "ALL",
    region: document.getElementById("filter-region")?.value || "ALL",
    age: document.getElementById("filter-age")?.value || "10 MG",
    month: document.getElementById("filter-month")?.value || "ALL",
    ews_status: document.getElementById("filter-status")?.value || "ALL",
    observer: document.getElementById("filter-observer")?.value || "",
    week: document.getElementById("filter-week")?.value || "ALL",
    year: document.getElementById("filter-year")?.value || "ALL",
    division: document.getElementById("filter-division")?.value || "ALL",
    block: document.getElementById("filter-block")?.value || "ALL",
    clone: document.getElementById("filter-clone")?.value || "ALL",
    source_type: document.getElementById("filter-source")?.value || "ALL",
  });
}

function fillSelectOptions(selectId, values, defaultLabel) {
  const el = document.getElementById(selectId);
  if (!el) return;
  const old = el.value;
  el.innerHTML = `<option value="ALL">${defaultLabel}</option>` +
    values.map((v) => `<option value="${escHtml(v)}">${escHtml(v === "KOSONG" ? "Belum tercatat" : v)}</option>`).join("");
  if (values.includes(old)) el.value = old;
}

async function loadFilterOptions() {
  const pg = document.getElementById("filter-pg")?.value || "ALL";
  const res = await fetch(`/api/filters/options?pg=${encodeURIComponent(pg)}`);
  const data = await res.json();
  if (!data.ok) return;

  const sortedRegions = (data.regions || []).slice().sort((a, b) => a.localeCompare(b, "id", { numeric: true, sensitivity: "base" }));
  fillSelectOptions("filter-region", sortedRegions, "Semua Wilayah");
  fillSelectOptions("filter-month", data.months, "Semua Bulan");
  fillSelectOptions("filter-week", data.weeks, "Semua Week");
  fillSelectOptions("filter-year", data.years, "Semua Tahun");
  fillSelectOptions("filter-division", data.divisions, "Semua Divisi");
  fillSelectOptions("filter-block", data.blocks, "Semua Lokasi");
  fillSelectOptions("filter-clone", data.clones, "Semua Clone");

  const dl = document.getElementById("observer-list");
  if (dl) {
    dl.innerHTML = data.observers.map((o) => `<option value="${escHtml(o)}">`).join("") + `<option value="#N/A">`;
  }
}

async function handlePGChange() {
  await loadFilterOptions();
  await refreshDashboard();
}

function debouncedRefresh() {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(refreshDashboard, 280);
}

async function refreshDashboard() {
  const params = currentFilterParams();
  const res = await fetch(`/api/dashboard/summary?${params.toString()}`);
  const data = await res.json();
  if (!data.ok) return;

  const k = data.kpis;
  cachedTraceItems = data.trace_preview || [];

  document.getElementById("kpi-total-lokasi").textContent = k.total_locations.toLocaleString("id-ID");
  document.getElementById("kpi-total-tandan").textContent = `${k.total_samples.toLocaleString("id-ID")} sampel tandan`;
  document.getElementById("kpi-avg-rate").textContent = fmtPct(k.avg_rate_pct);

  const deltaSign = k.latest_delta_pp > 0 ? "+" : "";
  const deltaBadgeClass = k.latest_delta_pp > 0.01 ? "badge-up" : k.latest_delta_pp < -0.01 ? "badge-down" : "badge-flat";
  document.getElementById("kpi-delta-trend").innerHTML = `
    <span class="badge ${deltaBadgeClass}">${escHtml(k.trend_direction)} (${deltaSign}${k.latest_delta_pp.toFixed(2)} pp)</span>
    <span>${k.total_mb.toLocaleString("id-ID")} MB (R)</span>
  `;

  const deltaPill = document.getElementById("delta-pill");
  if (deltaPill) {
    deltaPill.className = `badge ${deltaBadgeClass}`;
    deltaPill.textContent = `${k.trend_direction}: ${deltaSign}${k.latest_delta_pp.toFixed(2)} pp`;
  }

  document.getElementById("kpi-critical-count").textContent = k.critical_locations.toLocaleString("id-ID");
  document.getElementById("kpi-critical-obs").textContent = `${k.critical_observations.toLocaleString("id-ID")} pengamatan ≥ 5%`;
  document.getElementById("kpi-obs-count").textContent = k.total_observations.toLocaleString("id-ID");
  document.getElementById("kpi-escalating-count").textContent = `${k.escalating_locations} lokasi berpotensi naik (Trace)`;
  document.getElementById("active-filter-summary").textContent = `${k.total_observations.toLocaleString("id-ID")} pengamatan · ${k.total_locations.toLocaleString("id-ID")} lokasi`;

  // Alert Banner
  const banner = document.getElementById("urgent-alert-banner");
  const alertTitle = document.getElementById("alert-title");
  const alertHotspots = document.getElementById("alert-hotspots");
  if (k.critical_locations > 0) {
    banner.className = "alert alert-error";
    alertTitle.textContent = `Perhatian: ${k.critical_locations} Lokasi Critical (≥ 5%) terdeteksi pada filter aktif`;
    const top3 = (data.top10 || []).slice(0, 3).map((t) => `${t.label} (${t.peak_pct.toFixed(2)}%)`).join("  •  ");
    alertHotspots.textContent = `Puncak tertinggi: ${top3}`;
  } else {
    banner.className = "alert alert-success";
    alertTitle.textContent = "Tidak ada lokasi Critical (≥ 5%) pada filter aktif";
    alertHotspots.textContent = `Rata-rata % MB saat ini ${fmtPct(k.avg_rate_pct)}. Tetap pantau tren di grafik & peta.`;
  }

  window.__lastMapMarkers = data.map_markers || [];
  renderLocationMatrix();
  renderAllCharts(data);
  renderTop10ChartFromCache();
  updateLiveMapData(data.map_markers, data.pg_zones);
  await loadTracePage(0);
  await loadLogPage(0);
}

async function loadTracePage(page) {
  currentTracePage = page;
  const params = currentFilterParams();
  params.set("page", page);
  params.set("page_size", "12");
  params.set("block_search", document.getElementById("trace-search")?.value || "");
  params.set("order", document.getElementById("trace-order")?.value || "risk");

  const res = await fetch(`/api/locations/trace?${params.toString()}`);
  const data = await res.json();
  if (!data.ok) return;

  const grid = document.getElementById("trace-cards-grid");
  if (!data.items.length) {
    grid.innerHTML = `<p style="color:var(--ink-muted);">Tidak ada lokasi yang cocok dengan filter aktif.</p>`;
  } else {
    cachedTraceItems = data.items;
    grid.innerHTML = data.items.map((it) => `
      <article class="trace-card">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
          <span style="font-size:0.75rem;font-weight:800;color:var(--emerald-700);">${escHtml(it.pg)} · ${escHtml(it.region)}</span>
          <span class="badge badge-${it.peak_status.toLowerCase()}">${escHtml(it.peak_status)}</span>
        </div>
        <div>
          <h3 style="margin:0;font-size:1.05rem;font-weight:800;">Lokasi ${escHtml(it.block)}</h3>
          <div style="font-size:0.76rem;color:var(--ink-muted);">${it.count} pengamatan · Terakhir ${escHtml(it.latest_date)} (${escHtml(it.latest_age)})</div>
        </div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;background:#f7f4eb;padding:10px;border-radius:10px;font-size:0.8rem;">
          <div><span style="color:var(--ink-muted);display:block;font-size:0.7rem;">Terakhir</span><strong>${(it.latest_rate * 100).toFixed(2)}%</strong></div>
          <div><span style="color:var(--ink-muted);display:block;font-size:0.7rem;">Proyeksi +4 Mgg</span><strong style="color:${it.proj_4w_status === "Critical" ? "#dc2626" : "#059669"};">${(it.proj_4w_rate * 100).toFixed(2)}%</strong></div>
        </div>
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
          <span class="badge badge-${it.direction_code}">${escHtml(it.direction)}</span>
          <div style="display:flex;gap:6px;">
            <a href="${escHtml(it.gmaps_url)}" target="_blank" rel="noopener noreferrer" class="btn btn-soft btn-sm">Maps ↗</a>
            <button type="button" class="btn btn-primary btn-sm" onclick="openTraceModalByBlock('${escHtml(it.pg)}','${escHtml(it.block)}')">Trace Detail</button>
          </div>
        </div>
      </article>
    `).join("");
  }

  const start = data.page * data.page_size + 1;
  const end = Math.min(data.total, start + data.items.length - 1);
  document.getElementById("trace-page-info").textContent = data.total ? `${start}–${end} dari ${data.total} lokasi` : "0 lokasi";
  document.getElementById("trace-prev").disabled = data.page <= 0;
  document.getElementById("trace-next").disabled = (data.page + 1) * data.page_size >= data.total;
}

function changeTracePage(delta) {
  loadTracePage(Math.max(0, currentTracePage + delta));
}

async function loadLogPage(page) {
  currentLogPage = page;
  const params = currentFilterParams();
  params.set("page", page);
  params.set("page_size", "30");
  params.set("q", document.getElementById("log-search")?.value || "");
  params.set("order", document.getElementById("log-order")?.value || "recent");

  const res = await fetch(`/api/observations?${params.toString()}`);
  const data = await res.json();
  if (!data.ok) return;

  const tbody = document.getElementById("log-tbody");
  if (!data.rows.length) {
    tbody.innerHTML = `<tr><td colspan="13" style="text-align:center;color:var(--ink-muted);padding:20px;">Tidak ada data pengamatan yang sesuai filter.</td></tr>`;
  } else {
    tbody.innerHTML = data.rows.map((r) => `
      <tr>
        <td>${escHtml(r.obs_date)}</td>
        <td>${escHtml(r.age)}</td>
        <td><strong>${escHtml(r.pg)}</strong></td>
        <td>${escHtml(r.region || "—")}</td>
        <td><strong>${escHtml(r.block)}</strong></td>
        <td>${escHtml(r.clone || "—")}</td>
        <td>${escHtml(r.observer || "Belum tercatat")}</td>
        <td>${Number(r.samples).toLocaleString("id-ID")}</td>
        <td>${Number(r.mb).toLocaleString("id-ID")}</td>
        <td><strong>${(Number(r.rate) * 100).toFixed(2)}%</strong></td>
        <td><span class="badge badge-${r.ews_status.toLowerCase()}">${escHtml(r.ews_status)}</span></td>
        <td style="font-size:0.75rem;">${r.source_type === "field_input" ? "Lapangan (ACC)" : r.source_type === "csv_import" ? "Impor CSV" : "Excel Aktual"}</td>
        <td><button type="button" class="btn btn-soft btn-sm" onclick="openTraceModalByBlock('${escHtml(r.pg)}','${escHtml(r.block)}')">Trace</button></td>
      </tr>
    `).join("");
  }

  const start = data.page * data.page_size + 1;
  const end = Math.min(data.total, start + data.rows.length - 1);
  document.getElementById("log-page-info").textContent = data.total ? `${start}–${end} dari ${data.total.toLocaleString("id-ID")} baris` : "0 baris";
  document.getElementById("log-prev").disabled = data.page <= 0;
  document.getElementById("log-next").disabled = (data.page + 1) * data.page_size >= data.total;
}

function changeLogPage(delta) {
  loadLogPage(Math.max(0, currentLogPage + delta));
}

function exportFilteredCSV() {
  const params = currentFilterParams();
  params.set("q", document.getElementById("log-search")?.value || "");
  window.location.href = `/api/observations/export?${params.toString()}`;
}

async function openTraceModalByBlock(pg, block) {
  let found = cachedTraceItems.find((i) => i.pg === pg && i.block === block);
  if (!found) {
    const params = currentFilterParams();
    params.set("block", block);
    params.set("pg", pg);
    params.set("age", "ALL");
    const res = await fetch(`/api/locations/trace?${params.toString()}`);
    const data = await res.json();
    found = data.items?.[0];
  }
  if (!found) return;
  activeModalTrace = found;

  document.getElementById("tm-subtitle").textContent = `${found.pg} · ${found.region} · Clone ${found.clone}`;
  document.getElementById("tm-title").textContent = `Trace Lokasi ${found.block}`;
  document.getElementById("tm-latest").textContent = `${(found.latest_rate * 100).toFixed(2)}% (${found.latest_status})`;
  document.getElementById("tm-proj2").textContent = `${(found.proj_2w_rate * 100).toFixed(2)}%`;
  document.getElementById("tm-proj4").textContent = `${(found.proj_4w_rate * 100).toFixed(2)}% (${found.proj_4w_status})`;
  document.getElementById("tm-meta").innerHTML = `
    <div><strong>Arah Tren:</strong> ${escHtml(found.direction)}</div>
    <div><strong>Blok Critical Sekitar:</strong> ${found.neighbors_critical} blok di wilayah sama</div>
    <div><strong>Pengamat Terakhir:</strong> ${escHtml(found.observer)}</div>
    <div><strong>Mandor:</strong> ${escHtml(found.foreman)}</div>
  `;
  document.getElementById("tm-rec").innerHTML = `<strong>Rekomendasi Tindakan IKT:</strong> ${escHtml(found.recommendation)}`;
  document.getElementById("tm-gmaps").href = found.gmaps_url;

  renderLocationTraceChart(found);
  document.getElementById("trace-modal").showModal();
}

function jumpToLocationFromModal() {
  if (!activeModalTrace) return;
  document.getElementById("trace-modal").close();
  switchWorkspaceTab("tab-overview");
  focusMarker(activeModalTrace.pg, activeModalTrace.block);
}

function switchWorkspaceTab(tabId) {
  ["tab-overview", "tab-trace", "tab-log"].forEach((id) => {
    const pane = document.getElementById(id);
    const btn = document.getElementById("btn-" + id);
    if (pane) pane.classList.toggle("hidden", id !== tabId);
    if (btn) btn.classList.toggle("active", id === tabId);
  });
  if (tabId === "tab-overview" && liveMap) {
    setTimeout(() => liveMap.invalidateSize(), 120);
  }
}

async function resetFilters() {
  ["filter-pg", "filter-region", "filter-month", "filter-status", "filter-week", "filter-year", "filter-division", "filter-block", "filter-clone", "filter-source"].forEach((id) => {
    const el = document.getElementById(id);
    if (el) el.value = "ALL";
  });
  document.getElementById("filter-age").value = "10 MG";
  document.getElementById("filter-observer").value = "";
  await loadFilterOptions();
  await refreshDashboard();
}

document.addEventListener("DOMContentLoaded", async () => {
  await loadFilterOptions();
  await refreshDashboard();
});
