import Head from "next/head";
import Link from "next/link";
import { useEffect, useState } from "react";

type Health = {
  supabase: {
    configured: boolean;
    connected: boolean;
  };
};

type DashboardData = {
  kpis: {
    totalLocations: number;
    avgRatePct: number;
    criticalLocations: number;
    totalObservations: number;
    totalSamples: number;
  };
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

export default function Home() {
  const [health, setHealth] = useState<Health | null>(null);
  const [activeTab, setActiveTab] = useState("overview");
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [dashboard, setDashboard] = useState<DashboardData>(emptyDashboard);
  const [pg, setPg] = useState("ALL");
  const [region, setRegion] = useState("ALL");
  const [age, setAge] = useState("10 MG");
  const [month, setMonth] = useState("ALL");
  const [status, setStatus] = useState("ALL");
  const [search, setSearch] = useState("");

  useEffect(() => {
    fetch("/api/health")
      .then((response) => response.json())
      .then(setHealth)
      .catch(() => undefined);
  }, []);

  useEffect(() => {
    const params = new URLSearchParams({ pg, region, age, month, status, search });
    fetch(`/api/dashboard?${params}`)
      .then((response) => response.json())
      .then((data) => setDashboard(data))
      .catch(() => setDashboard(emptyDashboard));
  }, [pg, region, age, month, status, search]);

  const supabaseText = health
    ? health.supabase.connected
      ? "Supabase terhubung"
      : "Supabase menunggu data"
    : "Memeriksa Supabase";

  return (
    <>
      <Head>
        <title>Dashboard Monitoring EWS MealyBug — IKT GGF</title>
        <meta name="description" content="Early Warning System Monitoring Mealybug IKT GGF" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
      </Head>

      <div className="cinemaBackdrop" aria-hidden="true">
        <div className="cinemaScene sceneOne" />
        <div className="cinemaScene sceneTwo" />
        <div className="cinemaScrim" />
      </div>

      <div className="ewsShell">
        <aside className={`ewsSidebar${sidebarOpen ? " open" : ""}`}>
          <div className="brandBox">
            <img src="/img/ggf-logo.png" alt="GGF" />
            <div>
              <strong>EWS MealyBug</strong>
              <span>IKT - GGF</span>
            </div>
          </div>

          <div className="navLabel">Monitoring EWS</div>
          <nav className="sidebarNav">
            <Link className="navLink active" href="/">
              <span>📊</span><span>Dashboard EWS Mealybug</span>
            </Link>
            <Link className="navLink" href="/sap-mitigasi">
              <span>🐜</span><span>EWS Mitigasi OPT</span>
            </Link>
            <Link className="navLink" href="/supervisor/trace">
              <span>🧭</span><span>Trace Risiko Mealybug</span>
            </Link>
            <Link className="navLink" href="/temuan">
              <span>📰</span><span>Temuan Masalah</span>
            </Link>
          </nav>

          <div className="sidebarFooter">
            <div className="shieldChip">
              <span>🛡️</span>
              <div>
                <strong>Security Shield Aktif</strong>
                <small>CSRF · WAF · Audit</small>
              </div>
            </div>
            <Link className="logoutButton" href="/login">🚪 Keluar Sesi</Link>
          </div>
        </aside>

        <div className="ewsMain">
          <header className="ewsTopbar">
            <div className="topbarIdentity">
              <button className="menuButton" type="button" aria-label="Buka menu" onClick={() => setSidebarOpen((open) => !open)}>☰</button>
              <img src="/img/ggf-logo.png" alt="GGF" />
              <div className="topbarTitle">
                <h1>Dashboard Monitoring EWS MealyBug</h1>
                <p>Instalasi Karantina Tumbuhan · Monitoring Mealybug & SAP PG 1–4</p>
              </div>
            </div>
            <div className="topbarActions">
              <button type="button" className="softButton">🌙 Gelap</button>
              <a className="softButton" href="https://www.google.com/maps" target="_blank" rel="noreferrer">🗺️ My Maps GGF</a>
            </div>
          </header>

          <main className="ewsContent">
            <section className="urgentBanner">
              <div>
                <strong>{supabaseText}</strong>
                <span>Sinkronisasi data lapangan dan status lokasi aktif</span>
              </div>
              <div className="bannerActions">
                <button type="button" className="primaryButton">+ Input Data Lapangan</button>
                <button type="button" className="softButton">📍 Fokus Critical di Peta</button>
              </div>
            </section>

            <section className="filterPanel">
              <div className="filterGrid">
                <label>Plantation Group
                  <select value={pg} onChange={(event) => setPg(event.target.value)}><option value="ALL">Semua PG (1–4)</option><option value="PG 1">PG 1 (Terbanggi Tengah)</option><option value="PG 2">PG 2 (Terbanggi Utara)</option><option value="PG 3">PG 3 (Terbanggi Timur)</option><option value="PG 4">PG 4 (Way Kambas / NTF)</option></select>
                </label>
                <label>Wilayah
                  <select value={region} onChange={(event) => setRegion(event.target.value)}><option value="ALL">Semua Wilayah</option>{dashboard.regions.map((item) => <option key={item}>{item}</option>)}</select>
                </label>
                <label>Umur Buah
                  <select value={age} onChange={(event) => setAge(event.target.value)}><option value="ALL">Semua Umur</option><option value="8 MG">8 Minggu (8 MG)</option><option value="9 MG">9 Minggu (9 MG)</option><option value="10 MG">10 Minggu (10 MG)</option></select>
                </label>
                <label>Bulan
                  <select value={month} onChange={(event) => setMonth(event.target.value)}><option value="ALL">Semua Bulan</option>{dashboard.months.map((item) => <option key={item}>{item}</option>)}</select>
                </label>
                <label>Status EWS
                  <select value={status} onChange={(event) => setStatus(event.target.value)}><option value="ALL">Semua Status</option><option>Critical</option><option>Mayor</option><option>Minor</option></select>
                </label>
                <label>Pengamat
                  <input type="search" value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Nama / tim / lokasi" />
                </label>
              </div>
              <details className="advancedFilters">
                <summary>Filter Lanjutan (Week, Tahun, Divisi, Lokasi, Clone, Mandor, Sumber Data)</summary>
              </details>
              <div className="filterActions">
                <div className="statusBadges">
                  <span className="badge minor">Minor &lt; 2,5%</span>
                  <span className="badge mayor">Mayor 2,5% – &lt; 5%</span>
                  <span className="badge critical">Critical ≥ 5%</span>
                  <span className="activeSummary">Filter aktif: Semua PG · 10 MG</span>
                </div>
                <button type="button" className="softButton" onClick={() => { setPg("ALL"); setRegion("ALL"); setAge("10 MG"); setMonth("ALL"); setStatus("ALL"); setSearch(""); }}>↺ Reset Filter</button>
              </div>
            </section>

            <section className="kpiGrid">
              <article className="kpiCard emerald">
                <div className="kpiLabel"><span>Jumlah Lokasi Pengamatan <b title="Jumlah lokasi unik pada filter aktif">ⓘ</b></span><span>📍</span></div>
                <strong>{dashboard.kpis.totalLocations.toLocaleString("id-ID")}</strong><small>{dashboard.kpis.totalSamples.toLocaleString("id-ID")} sampel</small>
              </article>
              <article className="kpiCard amber">
                <div className="kpiLabel"><span>Rata-rata % Mealybug <b title="Rata-rata persentase pada filter aktif">ⓘ</b></span><span>📈</span></div>
                <strong>{dashboard.kpis.avgRatePct.toFixed(2)}%</strong><small>Rata-rata filter aktif</small>
              </article>
              <article className="kpiCard rose">
                <div className="kpiLabel"><span>Lokasi Critical (≥ 5%)</span><span>🚨</span></div>
                <strong>{dashboard.kpis.criticalLocations.toLocaleString("id-ID")}</strong><small>{dashboard.statusCounts.Critical.toLocaleString("id-ID")} pengamatan</small>
              </article>
              <article className="kpiCard sky">
                <div className="kpiLabel"><span>Jumlah Pengamatan</span><span>🧭</span></div>
                <strong>{dashboard.kpis.totalObservations.toLocaleString("id-ID")}</strong><small>Data terverifikasi</small>
              </article>
            </section>

            <div className="tabBar">
              <button type="button" className={activeTab === "overview" ? "active" : ""} onClick={() => setActiveTab("overview")}>📊 Grafik & Live Maps</button>
              <button type="button" className={activeTab === "trace" ? "active" : ""} onClick={() => setActiveTab("trace")}>🧭 Trace Kedepannya per Lokasi</button>
              <button type="button" className={activeTab === "log" ? "active" : ""} onClick={() => setActiveTab("log")}>📋 Log Pengamatan</button>
            </div>

            {activeTab === "overview" && (
              <>
                <div className="chartsGrid">
                  <article className="dataCard">
                    <div className="cardHead">
                      <div><h2>Tren Rata-rata % Mealybug per PG</h2><p>Pergerakan rata-rata persentase sesuai filter aktif.</p></div>
                      <span className="sourceBadge">Sumber Data: QC</span>
                    </div>
                    <div className="lineChart" aria-label="Contoh tren persentase">
                      <div className="chartGrid"><i /><i /><i /><i /></div>
                      <div className="trendBars">{dashboard.trend.map((item, index) => <span key={`${item.month}-${index}`} style={{ height: `${Math.min(95, item.rate * 100 * 16)}%` }} title={`${item.month}: ${(item.rate * 100).toFixed(2)}%`} />)}</div>
                    </div>
                  </article>

                  <article className="dataCard">
                    <div className="cardHead">
                      <div><h2>Perubahan Persentase Antarperiode</h2><p>Perubahan poin persentase dibanding periode sebelumnya.</p></div>
                      <span className="badge mayor">Stabil</span>
                    </div>
                    <div className="barDelta">
                      {[26, 38, -18, 52, -32, 24, -14, 44].map((value, index) => (
                        <div className="deltaColumn" key={index}>
                          <span className={value >= 0 ? "deltaUp" : "deltaDown"} style={{ height: `${Math.abs(value) * 1.7}px` }} />
                        </div>
                      ))}
                    </div>
                  </article>
                </div>

                <div className="chartsGrid">
                  <article className="dataCard">
                    <div className="cardHead">
                      <div><h2>10 Lokasi dengan Persentase Mealybug</h2><p>Garis ambang Mayor 2,5% dan Critical 5%.</p></div>
                      <select className="compactSelect"><option>Tertinggi</option><option>Terendah</option></select>
                    </div>
                    <div className="emptyChart">
                      {dashboard.topLocations.length ? (
                        <div className="topLocationList">
                          {dashboard.topLocations.map((item) => (
                            <div key={`${item.pg}-${item.block}`}><strong>{item.block}</strong><span>{item.pg} · {item.region}</span><b>{(item.rate * 100).toFixed(2)}%</b></div>
                          ))}
                        </div>
                      ) : <span>Tidak ada lokasi pada filter aktif</span>}
                    </div>
                  </article>

                  <article className="dataCard">
                    <div className="cardHead"><div><h2>Distribusi Status & Ringkasan per PG</h2><p>Proporsi Minor, Mayor, dan Critical.</p></div></div>
                    <div className="distribution">
                      <div className="donut">
                        <div><strong>{dashboard.kpis.totalObservations}</strong><span>Pengamatan</span></div>
                      </div>
                      <div className="statusLegend">
                        {([
                          { name: "Minor", value: dashboard.statusCounts.Minor, color: "#059669" },
                          { name: "Mayor", value: dashboard.statusCounts.Mayor, color: "#d97706" },
                          { name: "Critical", value: dashboard.statusCounts.Critical, color: "#dc2626" },
                        ]).map((item) => (
                          <div key={item.name}><span style={{ background: item.color }} /><strong>{item.name}</strong><b>{item.value.toLocaleString("id-ID")}</b></div>
                        ))}
                      </div>
                    </div>
                  </article>
                </div>

                <article className="dataCard matrixCard">
                  <div className="cardHead">
                    <div><h2>Matriks Status EWS per Lokasi</h2><p>Klik kartu lokasi untuk fokus di peta atau lihat trace.</p></div>
                    <div className="matrixTools">
                      <input type="search" value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Cari kode lokasi..." />
                      <select className="compactSelect"><option>% Mealybug Tertinggi</option><option>% Mealybug Terendah</option></select>
                    </div>
                  </div>
                  {dashboard.topLocations.length ? (
                    <div className="matrixGrid">
                      {dashboard.topLocations.slice(0, 12).map((item) => (
                        <div className="locationMatrixCard" key={`${item.pg}-${item.block}`}>
                          <div><strong>{item.block}</strong><span>{item.pg} · {item.region}</span></div>
                          <b>{(item.rate * 100).toFixed(2)}%</b>
                        </div>
                      ))}
                    </div>
                  ) : <div className="emptyMatrix">Tidak ada lokasi pada filter aktif.</div>}
                </article>
              </>
            )}

            {activeTab === "trace" && (
              <article className="dataCard tabContent"><h2>Trace Kedepannya per Lokasi</h2><p>Analisis histori, arah tren, dan proyeksi +2/+4 minggu akan dibaca dari data pengamatan Supabase.</p></article>
            )}

            {activeTab === "log" && (
              <article className="dataCard tabContent"><h2>Log Pengamatan</h2><p>Riwayat pengamatan, status approval, dan audit trail akan ditampilkan di sini.</p></article>
            )}
          </main>

          <footer className="ewsFooter">
            <span>© 2026 PT Great Giant Foods · EWS MealyBug IKT</span>
            <span>Security Shield Aktif</span>
          </footer>
        </div>
      </div>
    </>
  );
}
