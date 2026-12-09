/* Live Leaflet Map + Google Maps Integration for PG 1 - PG 4 */
let liveMap = null;
let markersLayer = null;
let zonesLayer = null;
let cachedMarkers = [];
let cachedZones = [];
let markerByKey = new Map();

function escHtml(v) {
  return String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function initLiveMap() {
  const el = document.getElementById("ggp-live-map");
  if (!el || liveMap) return;

  liveMap = L.map("ggp-live-map", {
    center: [-4.91, 105.40],
    zoom: 10,
    maxZoom: 19,
  });

  const esriSat = L.tileLayer(
    "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
    { attribution: "Citra Satelit © Esri", maxNativeZoom: 18, maxZoom: 19 }
  );
  const osmStreet = L.tileLayer(
    "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
    { attribution: "© OpenStreetMap", maxZoom: 19 }
  );
  const googleHybrid = L.tileLayer(
    "https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}",
    { attribution: "Google Hybrid", maxZoom: 20 }
  );

  esriSat.addTo(liveMap);

  L.control.layers(
    {
      "Citra Satelit (Esri)": esriSat,
      "Google Maps Hybrid": googleHybrid,
      "Peta Jalan (OSM)": osmStreet,
    },
    {},
    { position: "topright" }
  ).addTo(liveMap);

  zonesLayer = L.layerGroup().addTo(liveMap);
  markersLayer = L.layerGroup().addTo(liveMap);

  new ResizeObserver(() => {
    if (el.clientWidth && el.clientHeight) {
      liveMap.invalidateSize({ debounceMoveend: true });
    }
  }).observe(el);
}

function updateLiveMapData(markers, zones) {
  cachedMarkers = markers || [];
  cachedZones = zones || [];
  initLiveMap();
  drawZones();
  renderMapMarkers();
}

function drawZones() {
  if (!zonesLayer) return;
  zonesLayer.clearLayers();
  cachedZones.forEach((z) => {
    const poly = L.polygon(z.bounds, {
      color: z.color,
      weight: 2,
      dashArray: "6 4",
      fillColor: z.color,
      fillOpacity: 0.06,
    });
    poly.bindTooltip(`<strong>${escHtml(z.name)}</strong><br>${escHtml(z.kabupaten)}`, { sticky: true });
    poly.addTo(zonesLayer);
  });
}

function markerColor(status) {
  if (status === "Critical") return "#dc2626";
  if (status === "Mayor") return "#f59e0b";
  return "#10b981";
}

function renderMapMarkers() {
  if (!markersLayer) return;
  markersLayer.clearLayers();
  markerByKey.clear();

  const filterMode = document.getElementById("map-status-filter")?.value || "ALL";
  const visible = cachedMarkers.filter((m) => {
    if (filterMode === "Critical") return m.status === "Critical";
    if (filterMode === "CRITICAL_MAYOR") return m.status === "Critical" || m.status === "Mayor";
    return true;
  });

  visible.forEach((m) => {
    const color = markerColor(m.status);
    const isCrit = m.status === "Critical";
    const icon = L.divIcon({
      className: "",
      iconSize: [18, 18],
      iconAnchor: [9, 9],
      html: `<div class="ews-pin-wrap">${isCrit ? '<span class="ews-pin-pulse"></span>' : ""}<div class="ews-pin-core" style="background:${color};"></div></div>`,
    });

    const marker = L.marker([m.lat, m.lng], { icon });
    const popupHtml = `
      <div style="min-width:230px;font-family:inherit;">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:4px;">
          <strong style="font-size:0.95rem;">${escHtml(m.pg)} · Lokasi ${escHtml(m.block)}</strong>
          <span class="badge badge-${m.status.toLowerCase()}">${escHtml(m.status)}</span>
        </div>
        <div style="font-size:0.78rem;color:#486355;margin-bottom:6px;">${escHtml(m.region)} · ${escHtml(m.coord_source)}</div>
        <div style="font-size:0.82rem;line-height:1.45;">
          <div>% MB Puncak: <strong>${m.peak_pct.toFixed(2)}%</strong> | Terakhir: <strong>${m.latest_pct.toFixed(2)}%</strong></div>
          <div>Arah Tren: <strong>${escHtml(m.direction)}</strong></div>
          <div>Proyeksi +4 Mgg: <strong>${m.proj_4w_pct.toFixed(2)}%</strong></div>
        </div>
        <div style="display:flex;gap:6px;margin-top:9px;flex-wrap:wrap;">
          <a href="${escHtml(m.gmaps_url)}" target="_blank" rel="noopener noreferrer"
             style="padding:5px 9px;border-radius:7px;background:#059669;color:#fff;font-size:0.74rem;font-weight:700;">Google Maps ↗</a>
          <button type="button" onclick="openTraceModalByBlock('${escHtml(m.pg)}','${escHtml(m.block)}')"
             style="padding:5px 9px;border-radius:7px;background:#fef3c7;color:#92400e;border:1px solid #fcd34d;font-size:0.74rem;font-weight:700;cursor:pointer;">Lihat Trace</button>
        </div>
      </div>
    `;
    marker.bindPopup(popupHtml);
    marker.addTo(markersLayer);
    markerByKey.set(`${m.pg}|${m.block}`, marker);
  });

  renderHotspotSidebar();
}

function renderHotspotSidebar() {
  const host = document.getElementById("map-hotspot-list");
  const countBadge = document.getElementById("hotspot-list-count");
  if (!host) return;

  const priority = cachedMarkers.filter((m) => m.status === "Critical" || m.status === "Mayor");
  const critCount = cachedMarkers.filter((m) => m.status === "Critical").length;
  if (countBadge) countBadge.textContent = `${critCount} Critical`;

  if (!priority.length) {
    host.innerHTML = `<div style="padding:16px;text-align:center;color:#486355;font-size:0.84rem;">Tidak ada lokasi Critical / Mayor pada filter ini (Semua lokasi aman / hijau).</div>`;
    return;
  }

  host.innerHTML = priority.slice(0, 40).map((m) => `
    <div class="hotspot-item ${m.status === "Critical" ? "is-crit" : "is-mayor"}">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;">
        <strong style="font-size:0.86rem;">${escHtml(m.pg)} · ${escHtml(m.block)}</strong>
        <span class="badge badge-${m.status.toLowerCase()}">${m.peak_pct.toFixed(2)}%</span>
      </div>
      <div style="font-size:0.76rem;color:#486355;">${escHtml(m.region)} · Tren: <strong>${escHtml(m.direction)}</strong> · +4 Mgg: ${m.proj_4w_pct.toFixed(2)}%</div>
      <div style="display:flex;gap:6px;flex-wrap:wrap;">
        <button type="button" class="btn btn-soft btn-sm" onclick="focusMarker('${escHtml(m.pg)}','${escHtml(m.block)}')">📍 Fokus Peta</button>
        <a href="${escHtml(m.gmaps_url)}" target="_blank" rel="noopener noreferrer" class="btn btn-primary btn-sm">Google Maps ↗</a>
      </div>
    </div>
  `).join("");
}

function focusMarker(pg, block) {
  if (!liveMap) return;
  const marker = markerByKey.get(`${pg}|${block}`);
  if (marker) {
    liveMap.flyTo(marker.getLatLng(), 15, { duration: 0.6 });
    marker.openPopup();
    document.getElementById("live-map-section")?.scrollIntoView({ behavior: "smooth", block: "center" });
  }
}

function zoomToPG(pgName) {
  if (!liveMap) return;
  const zone = cachedZones.find((z) => z.pg === pgName);
  if (zone) {
    liveMap.flyTo(zone.center, 13, { duration: 0.6 });
  }
}

function zoomToAllPG() {
  if (!liveMap) return;
  liveMap.flyTo([-4.96, 105.44], 10, { duration: 0.6 });
}

function focusCriticalOnMap() {
  switchWorkspaceTab("tab-overview");
  const sel = document.getElementById("map-status-filter");
  if (sel) sel.value = "Critical";
  renderMapMarkers();
  const firstCrit = cachedMarkers.find((m) => m.status === "Critical");
  if (firstCrit) {
    focusMarker(firstCrit.pg, firstCrit.block);
  } else {
    document.getElementById("live-map-section")?.scrollIntoView({ behavior: "smooth" });
  }
}
