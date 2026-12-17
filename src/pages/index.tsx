import Head from "next/head";
import Link from "next/link";
import { useEffect, useState } from "react";
import fs from "node:fs";
import path from "node:path";
import { Line, Bar, Doughnut } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Tooltip,
  Legend,
  Filler,
} from "chart.js";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, BarElement, ArcElement, Tooltip, Legend, Filler);

type DashboardData = {
  kpis: { totalLocations: number; avgRatePct: number; criticalLocations: number; totalObservations: number; totalSamples: number };
  statusCounts: { Minor: number; Mayor: number; Critical: number };
  topLocations: Array<{ block: string; pg: string; region: string; rate: number; observations: number }>;
  trend: Array<{ month: string; rate: number }>;
  regions: string[];
  months: string[];
};

const emptyDashboard: DashboardData = {
  kpis: { totalLocations: 0, avgRatePct: 0, criticalLocations: 0, totalObservations: 0, totalSamples: 0 },
  statusCounts: { Minor: 0, Mayor: 0, Critical: 0 },
  topLocations: [],
  trend: [],
  regions: [],
  months: [],
};

export default function Home({ initialData }: { initialData: DashboardData }) {
  const [data, setData] = useState<DashboardData>(initialData);
  const [tab, setTab] = useState("overview");
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [health, setHealth] = useState<any>(null);
  const [pg, setPg] = useState("ALL");
  const [region, setRegion] = useState("ALL");
  const [age, setAge] = useState("10 MG");
  const [month, setMonth] = useState("ALL");
  const [status, setStatus] = useState("ALL");
  const [search, setSearch] = useState("");
  const [observations, setObservations] = useState<any[]>([]);

  useEffect(() => {
    fetch("/api/health").then((r) => r.json()).then(setHealth).catch(() => undefined);
  }, []);

  useEffect(() => {
    const params = new URLSearchParams({ pg, region, age, month, status, search });
    fetch(`/api/dashboard?${params}`).then((r) => r.json()).then(setData).catch(() => setData(emptyDashboard));
    fetch(`/api/observations?${params}&page=0`).then((r) => r.json()).then((body) => setObservations(body.rows || [])).catch(() => setObservations([]));
  }, [pg, region, age, month, status, search]);

  useEffect(() => {
    const el = document.getElementById("ggp-live-map");
    if (!el) return;
    let map: any;
    let cancelled = false;

    import("leaflet").then((L) => {
      if (cancelled) return;
      el.innerHTML = "";
      map = L.map("ggp-live-map").setView([-4.9, 105.4], 9);
      L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}", {
        attribution: "Citra Satelit © Esri",
        maxZoom: 18,
      }).addTo(map);
      data.topLocations.slice(0, 40).forEach((item, index) => {
        const lat = -4.78 - (index % 12) * 0.055 - (item.pg === "PG 3" ? 0.35 : item.pg === "PG 4" ? 0.7 : 0);
        const lng = 105.18 + (index % 10) * 0.055 + (item.pg === "PG 2" ? 0.12 : item.pg === "PG 3" ? 0.32 : item.pg === "PG 4" ? 0.55 : 0);
        const color = item.rate >= 0.05 ? "#dc2626" : item.rate >= 0.025 ? "#f59e0b" : "#10b981";
        L.circleMarker([lat, lng], { radius: 7, color, fillColor: color, fillOpacity: 0.9 }).addTo(map)
          .bindPopup(`<strong>${item.pg} · ${item.block}</strong><br>${(item.rate * 100).toFixed(2)}% · ${item.region}`);
      });
    });

    return () => {
      cancelled = true;
      if (map) map.remove();
    };
  }, [tab, data.topLocations]);

  const supabaseStatus = health?.supabase?.connected ? "Supabase terhubung" : "Memeriksa Supabase";

  return (
    <>
      <Head>
        <title>Dashboard Monitoring EWS MealyBug — IKT GGF</title>
        <meta name="description" content="Dashboard EWS MealyBug IKT GGF" />
      </Head>

      <div className="ews-shell">
        <aside id="ews-sidebar" className={`ews-sidebar${sidebarOpen ? " open" : ""}`}>
          <div className="brand-box">
            <img src="/img/ggf-logo.png" alt="GGF" style={{ height: 36, width: "auto", objectFit: "contain" }} />
            <div className="brand-text"><div className="brand-title">EWS MealyBug</div><div className="brand-sub">IKT - GGF</div></div>
          </div>
          <div className="nav-section-label">Monitoring EWS</div>
          <Link href="/" className="nav-link active"><span className="nav-left"><span>📊</span><span className="nav-label-text">Dashboard EWS Mealybug</span></span></Link>
          <Link href="/sap-mitigasi" className="nav-link"><span className="nav-left"><span>🐜</span><span className="nav-label-text">EWS Mitigasi OPT</span></span></Link>
          <Link href="/supervisor/trace" className="nav-link"><span className="nav-left"><span>🧭</span><span className="nav-label-text">Trace Risiko Mealybug</span></span></Link>
          <Link href="/temuan" className="nav-link"><span className="nav-left"><span>📰</span><span className="nav-label-text">Temuan Masalah</span></span></Link>
          <div className="sidebar-footer">
            <div className="shield-chip"><span>🛡️</span><div className="shield-text"><div>Security Shield Aktif</div><div style={{ fontWeight: 500, fontSize: ".68rem", color: "#15803d" }}>Argon2id · CSRF · WAF · Audit</div></div></div>
            <Link href="/login" className="btn btn-soft" style={{ width: "100%" }}>🚪 Keluar Sesi</Link>
          </div>
        </aside>

        <div className="ews-main">
          <header className="ews-topbar">
            <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
              <button type="button" className="btn btn-soft btn-sm mobile-menu-btn" onClick={() => setSidebarOpen((open) => !open)}>☰</button>
              <img src="/img/ggf-logo.png" alt="GGF Logo" style={{ height: 34, width: "auto", objectFit: "contain" }} />
              <div className="topbar-title"><h1>Dashboard Monitoring EWS MealyBug</h1><p>Instalasi Karantina Tumbuhan (PT Great Giant Foods) · Monitoring Mealybug &amp; SAP PG 1–4</p></div>
            </div>
            <div className="topbar-right"><button type="button" className="btn btn-soft btn-sm">🌙 Gelap</button><a href="https://www.google.com/maps" target="_blank" rel="noreferrer" className="btn btn-soft btn-sm">🗺️ My Maps GGF</a></div>
          </header>

          <main className="ews-content">
            <div className="alert alert-warn" style={{ display: "flex", justifyContent: "space-between", gap: 12, flexWrap: "wrap" }}>
              <div><strong>{data.kpis.criticalLocations ? `Perhatian: ${data.kpis.criticalLocations} Lokasi Critical (≥ 5%)` : "Tidak ada lokasi Critical pada filter aktif"}</strong><div style={{ fontSize: ".82rem", marginTop: 2 }}>{supabaseStatus} · Filter sinkron dengan data QC</div></div>
              <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}><Link href="/login" className="btn btn-primary btn-sm">+ Input Data Lapangan</Link><button type="button" className="btn btn-soft btn-sm" onClick={() => document.getElementById("live-map-section")?.scrollIntoView({ behavior: "smooth" })}>📍 Fokus Critical di Peta</button></div>
            </div>

            <section className="filter-panel">
              <div className="filter-grid">
                <div className="field-group"><label>Plantation Group</label><select className="field-input" value={pg} onChange={(e) => setPg(e.target.value)}><option value="ALL">Semua PG (1–4)</option><option value="PG 1">PG 1</option><option value="PG 2">PG 2</option><option value="PG 3">PG 3</option><option value="PG 4">PG 4</option></select></div>
                <div className="field-group"><label>Wilayah</label><select className="field-input" value={region} onChange={(e) => setRegion(e.target.value)}><option value="ALL">Semua Wilayah</option>{data.regions.map((item) => <option key={item}>{item}</option>)}</select></div>
                <div className="field-group"><label>Umur Buah</label><select className="field-input" value={age} onChange={(e) => setAge(e.target.value)}><option value="ALL">Semua Umur</option><option value="8 MG">8 MG</option><option value="9 MG">9 MG</option><option value="10 MG">10 MG</option></select></div>
                <div className="field-group"><label>Bulan</label><select className="field-input" value={month} onChange={(e) => setMonth(e.target.value)}><option value="ALL">Semua Bulan</option>{data.months.map((item) => <option key={item}>{item}</option>)}</select></div>
                <div className="field-group"><label>Status EWS</label><select className="field-input" value={status} onChange={(e) => setStatus(e.target.value)}><option value="ALL">Semua Status</option><option>Critical</option><option>Mayor</option><option>Minor</option></select></div>
                <div className="field-group"><label>Pengamat / Lokasi</label><input className="field-input" value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Nama / kode lokasi" /></div>
              </div>
              <details style={{ marginTop: 12 }}><summary style={{ cursor: "pointer", fontSize: ".82rem", fontWeight: 700, color: "var(--emerald-700)" }}>Filter Lanjutan (Week, Tahun, Divisi, Lokasi, Clone, Mandor, Sumber Data)</summary></details>
              <div className="filter-actions"><div style={{ display: "flex", flexWrap: "wrap", gap: 12, alignItems: "center" }}><span className="badge badge-minor">Minor &lt; 2,5%</span><span className="badge badge-mayor">Mayor 2,5%–&lt;5%</span><span className="badge badge-critical">Critical ≥5%</span></div><button type="button" className="btn btn-soft btn-sm" onClick={() => { setPg("ALL"); setRegion("ALL"); setAge("10 MG"); setMonth("ALL"); setStatus("ALL"); setSearch(""); }}>↺ Reset Filter</button></div>
            </section>

            <section className="kpi-grid">
              <article className="kpi-card kpi-emerald"><div className="kpi-label"><span>Jumlah Lokasi Pengamatan ⓘ</span><span>📍</span></div><div className="kpi-value">{data.kpis.totalLocations.toLocaleString("id-ID")}</div><div className="kpi-sub">{data.kpis.totalSamples.toLocaleString("id-ID")} sampel tandan</div></article>
              <article className="kpi-card kpi-amber"><div className="kpi-label"><span>Rata-rata % Mealybug ⓘ</span><span>📈</span></div><div className="kpi-value">{data.kpis.avgRatePct.toFixed(2)}%</div><div className="kpi-sub">Rata-rata filter aktif</div></article>
              <article className="kpi-card kpi-rose"><div className="kpi-label"><span>Lokasi Critical (≥ 5%)</span><span>🚨</span></div><div className="kpi-value">{data.kpis.criticalLocations.toLocaleString("id-ID")}</div><div className="kpi-sub">{data.statusCounts.Critical.toLocaleString("id-ID")} pengamatan</div></article>
              <article className="kpi-card kpi-sky"><div className="kpi-label"><span>Jumlah Pengamatan</span><span>🧭</span></div><div className="kpi-value">{data.kpis.totalObservations.toLocaleString("id-ID")}</div><div className="kpi-sub">Data terverifikasi</div></article>
            </section>

            <div className="tab-bar" role="tablist">
              <button type="button" className={`tab-btn ${tab === "overview" ? "active" : ""}`} onClick={() => setTab("overview")}>📊 Grafik &amp; Live Maps</button>
              <button type="button" className={`tab-btn ${tab === "trace" ? "active" : ""}`} onClick={() => setTab("trace")}>🧭 Trace Kedepannya per Lokasi</button>
              <button type="button" className={`tab-btn ${tab === "log" ? "active" : ""}`} onClick={() => setTab("log")}>📋 Log Pengamatan</button>
            </div>

            {tab === "overview" && (
              <div className="tab-pane">
                <div className="charts-grid-2">
                  <section className="card"><div className="card-head"><div><h2>Tren Rata-rata % Mealybug per PG</h2><p>Pergerakan rata-rata persentase sesuai filter aktif.</p></div></div><div className="chart-box"><Line data={{ labels: data.trend.map((item) => item.month), datasets: [{ label: "Rata-rata % Mealybug", data: data.trend.map((item) => Number((item.rate * 100).toFixed(2))), borderColor: "#059669", backgroundColor: "rgba(5,150,105,.12)", fill: true, tension: 0.35, pointRadius: 3 }] }} options={{ responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true, ticks: { callback: (value) => `${value}%` } } } }} /></div></section>
                  <section className="card"><div className="card-head"><div><h2>Perubahan Persentase Antarperiode</h2><p>Perubahan poin persentase dibanding periode sebelumnya.</p></div></div><div className="chart-box"><Bar data={{ labels: data.trend.map((item) => item.month), datasets: [{ label: "Poin persentase", data: data.trend.map((item, index, all) => index === 0 ? 0 : Number(((item.rate - all[index - 1].rate) * 100).toFixed(2))), backgroundColor: data.trend.map((item, index, all) => index === 0 || item.rate >= all[index - 1].rate ? "#dc2626" : "#059669"), borderRadius: 5 }] }} options={{ responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } } }} /></div></section>
                </div>

                <section id="live-map-section" className="card"><div className="card-head"><div><h2>Live Maps PG 1–4</h2><p>Lokasi hasil filter, merah Critical, kuning Mayor, hijau Minor.</p></div></div><div className="map-layout"><div id="ggp-live-map" /><div id="map-hotspot-list" className="hotspot-list">{data.topLocations.slice(0, 12).map((item) => <div className="hotspot-item" key={`${item.pg}-${item.block}`}><strong>{item.pg} · {item.block}</strong><span className={`badge badge-${item.rate >= 0.05 ? "critical" : item.rate >= 0.025 ? "mayor" : "minor"}`}>{(item.rate * 100).toFixed(2)}%</span><div>{item.region}</div></div>)}</div></div></section>

                <div className="charts-grid-2">
                  <section className="card"><div className="card-head"><div><h2>10 Lokasi dengan Persentase Mealybug</h2><p>Tertinggi pada filter aktif.</p></div></div><div className="chart-box"><Bar data={{ labels: data.topLocations.map((item) => item.block), datasets: [{ label: "% Mealybug", data: data.topLocations.map((item) => Number((item.rate * 100).toFixed(2))), backgroundColor: data.topLocations.map((item) => item.rate >= 0.05 ? "#dc2626" : item.rate >= 0.025 ? "#d97706" : "#059669"), borderRadius: 5 }] }} options={{ indexAxis: "y", responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { x: { beginAtZero: true, ticks: { callback: (value) => `${value}%` } } } }} /></div></section>
                  <section className="card"><div className="card-head"><div><h2>Distribusi Status &amp; Ringkasan per PG</h2><p>Minor, Mayor, dan Critical.</p></div></div><div className="chart-box"><Doughnut data={{ labels: ["Minor", "Mayor", "Critical"], datasets: [{ data: [data.statusCounts.Minor, data.statusCounts.Mayor, data.statusCounts.Critical], backgroundColor: ["#059669", "#d97706", "#dc2626"], borderWidth: 2 }] }} options={{ responsive: true, maintainAspectRatio: false, cutout: "68%", plugins: { legend: { position: "bottom" } } }} /></div></section>
                </div>

                <section className="card"><div className="card-head"><div><h2>Matriks Status EWS per Lokasi</h2><p>Klik lokasi untuk lihat persentase dan status terkini.</p></div></div><div className="matrix-grid">{data.topLocations.map((item) => <article className="matrix-card" key={`${item.pg}-${item.block}`}><div><strong>{item.pg} · {item.block}</strong><span>{item.region}</span></div><b className={item.rate >= 0.05 ? "text-critical" : item.rate >= 0.025 ? "text-mayor" : "text-minor"}>{(item.rate * 100).toFixed(2)}%</b></article>)}</div></section>
              </div>
            )}

            {tab === "trace" && (
              <section className="card"><div className="card-head"><div><h2>Trace Kedepannya &amp; Proyeksi Eskalasi Lokasi</h2><p>Prediksi arah perkembangan berdasarkan histori pengamatan.</p></div><Link href="/supervisor/trace" className="btn btn-primary btn-sm">Buka Trace Lengkap</Link></div><div className="matrix-grid">{data.topLocations.map((item) => <article className="matrix-card" key={item.block}><div><strong>{item.pg} · {item.block}</strong><span>{item.region}</span></div><b>{(item.rate * 100).toFixed(2)}%</b></article>)}</div></section>
            )}

            {tab === "log" && (
              <section className="card"><div className="card-head"><div><h2>Log Pengamatan</h2><p>{observations.length} baris terbaru pada filter aktif.</p></div></div><div className="table-wrap"><table className="ews-table"><thead><tr><th>Tanggal</th><th>Umur</th><th>PG</th><th>Wilayah</th><th>Lokasi</th><th>Clone</th><th>Pengamat</th><th>Sample</th><th>MB</th><th>%</th></tr></thead><tbody>{observations.map((row, index) => <tr key={index}><td>{row.date}</td><td>{row.age}</td><td>{row.pg}</td><td>{row.region}</td><td><strong>{row.block}</strong></td><td>{row.clone || "-"}</td><td>{row.observer || "-"}</td><td>{row.samples}</td><td>{row.mb}</td><td><strong>{(row.rate * 100).toFixed(2)}%</strong></td></tr>)}</tbody></table></div></section>
            )}
          </main>
        </div>
      </div>
    </>
  );
}

export async function getServerSideProps() {
  const seedPath = path.join(process.cwd(), "storage", "seed", "qc_workbook.json");
  const seed = JSON.parse(fs.readFileSync(seedPath, "utf8"));
  const records = (seed.records || []).filter((item: any) => item.age === "10 MG");
  const classify = (rate: number) => rate >= 0.05 ? "Critical" : rate >= 0.025 ? "Mayor" : "Minor";
  const locations = new Set(records.map((item: any) => `${item.pg}-${item.block}`));
  const statusCounts = {
    Minor: records.filter((item: any) => classify(Number(item.rate || 0)) === "Minor").length,
    Mayor: records.filter((item: any) => classify(Number(item.rate || 0)) === "Mayor").length,
    Critical: records.filter((item: any) => classify(Number(item.rate || 0)) === "Critical").length,
  };
  const avgRate = records.length ? records.reduce((sum: number, item: any) => sum + Number(item.rate || 0), 0) / records.length : 0;
  const locationMap = new Map<string, any[]>();
  records.forEach((item: any) => {
    const key = `${item.pg}-${item.block}`;
    locationMap.set(key, [...(locationMap.get(key) || []), item]);
  });
  const topLocations = [...locationMap.entries()].map(([key, items]) => ({
    block: String(items[0].block || ""),
    pg: String(items[0].pg || ""),
    region: String(items[0].region || ""),
    rate: items.reduce((sum, item) => sum + Number(item.rate || 0), 0) / items.length,
    observations: items.length,
  })).sort((a, b) => b.rate - a.rate).slice(0, 10);
  const monthMap = new Map<string, any[]>();
  records.forEach((item: any) => {
    const key = String(item.month || "Tanpa Bulan");
    monthMap.set(key, [...(monthMap.get(key) || []), item]);
  });
  const trend = [...monthMap.entries()].map(([month, items]) => ({
    month,
    rate: items.reduce((sum: number, item: any) => sum + Number(item.rate || 0), 0) / items.length,
  })).sort((a, b) => a.month.localeCompare(b.month));
  const regions = [...new Set(records.map((item: any) => item.region).filter(Boolean))].sort();
  const months = [...new Set(records.map((item: any) => item.month).filter(Boolean))].sort();

  return {
    props: {
      initialData: {
        kpis: {
          totalLocations: locations.size,
          avgRatePct: Number((avgRate * 100).toFixed(2)),
          criticalLocations: new Set(records.filter((item: any) => classify(Number(item.rate || 0)) === "Critical").map((item: any) => `${item.pg}-${item.block}`)).size,
          totalObservations: records.length,
          totalSamples: records.reduce((sum: number, item: any) => sum + Number(item.samples || 0), 0),
        },
        statusCounts,
        topLocations,
        trend,
        regions,
        months,
      },
    },
  };
}
