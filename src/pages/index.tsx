import Head from "next/head";
import Link from "next/link";
import { useEffect, useState } from "react";

type Health = {
  supabase: {
    configured: boolean;
    connected: boolean;
  };
};

const trendValues = [2.2, 2.7, 2.4, 3.1, 2.9, 3.6, 3.3, 4.1];
const statusDistribution = [
  { name: "Minor", value: 68, color: "#059669" },
  { name: "Mayor", value: 22, color: "#d97706" },
  { name: "Critical", value: 10, color: "#dc2626" },
];

export default function Home() {
  const [health, setHealth] = useState<Health | null>(null);
  const [activeTab, setActiveTab] = useState("overview");
  const [sidebarOpen, setSidebarOpen] = useState(false);

  useEffect(() => {
    fetch("/api/health")
      .then((response) => response.json())
      .then(setHealth)
      .catch(() => undefined);
  }, []);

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
                  <select defaultValue="ALL"><option value="ALL">Semua PG (1–4)</option><option>PG 1 (Terbanggi Tengah)</option><option>PG 2 (Terbanggi Utara)</option><option>PG 3 (Terbanggi Timur)</option><option>PG 4 (Way Kambas / NTF)</option></select>
                </label>
                <label>Wilayah
                  <select defaultValue="ALL"><option value="ALL">Semua Wilayah</option></select>
                </label>
                <label>Umur Buah
                  <select defaultValue="10 MG"><option value="ALL">Semua Umur</option><option>8 Minggu (8 MG)</option><option>9 Minggu (9 MG)</option><option>10 Minggu (10 MG)</option></select>
                </label>
                <label>Bulan
                  <select defaultValue="ALL"><option value="ALL">Semua Bulan</option></select>
                </label>
                <label>Status EWS
                  <select defaultValue="ALL"><option value="ALL">Semua Status</option><option>Critical (≥ 5%)</option><option>Mayor (2,5–&lt;5%)</option><option>Minor (&lt; 2,5%)</option></select>
                </label>
                <label>Pengamat
                  <input type="search" placeholder="Nama / tim / lokasi" />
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
                <button type="button" className="softButton">↺ Reset Filter</button>
              </div>
            </section>

            <section className="kpiGrid">
              <article className="kpiCard emerald">
                <div className="kpiLabel"><span>Jumlah Lokasi Pengamatan <b title="Jumlah lokasi unik pada filter aktif">ⓘ</b></span><span>📍</span></div>
                <strong>—</strong><small>Menunggu data</small>
              </article>
              <article className="kpiCard amber">
                <div className="kpiLabel"><span>Rata-rata % Mealybug <b title="Rata-rata persentase pada filter aktif">ⓘ</b></span><span>📈</span></div>
                <strong>—</strong><small>Menunggu data</small>
              </article>
              <article className="kpiCard rose">
                <div className="kpiLabel"><span>Lokasi Critical (≥ 5%)</span><span>🚨</span></div>
                <strong>—</strong><small>Menunggu verifikasi</small>
              </article>
              <article className="kpiCard sky">
                <div className="kpiLabel"><span>Jumlah Pengamatan</span><span>🧭</span></div>
                <strong>—</strong><small>Menunggu data</small>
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
                      <div className="trendBars">{trendValues.map((value, index) => <span key={index} style={{ height: `${value * 16}%` }} title={`${value}%`} />)}</div>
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
                      <span>Data lokasi akan ditampilkan dari Supabase PostgreSQL</span>
                    </div>
                  </article>

                  <article className="dataCard">
                    <div className="cardHead"><div><h2>Distribusi Status & Ringkasan per PG</h2><p>Proporsi Minor, Mayor, dan Critical.</p></div></div>
                    <div className="distribution">
                      <div className="donut">
                        <div><strong>{statusDistribution.length}</strong><span>Status</span></div>
                      </div>
                      <div className="statusLegend">
                        {statusDistribution.map((item) => (
                          <div key={item.name}><span style={{ background: item.color }} /><strong>{item.name}</strong><b>{item.value}%</b></div>
                        ))}
                      </div>
                    </div>
                  </article>
                </div>

                <article className="dataCard matrixCard">
                  <div className="cardHead">
                    <div><h2>Matriks Status EWS per Lokasi</h2><p>Klik kartu lokasi untuk fokus di peta atau lihat trace.</p></div>
                    <div className="matrixTools">
                      <input type="search" placeholder="Cari kode lokasi..." />
                      <select className="compactSelect"><option>% Mealybug Tertinggi</option><option>% Mealybug Terendah</option></select>
                    </div>
                  </div>
                  <div className="emptyMatrix">Matriks lokasi akan tersinkron setelah tabel pengamatan tersedia di Supabase.</div>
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
