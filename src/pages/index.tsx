import { useEffect, useState } from "react";
import Head from "next/head";
import Link from "next/link";

type Health = {
  supabase: {
    configured: boolean;
    connected: boolean;
  };
};

export default function Home() {
  const [health, setHealth] = useState<Health | null>(null);

  useEffect(() => {
    fetch("/api/health")
      .then((response) => response.json())
      .then(setHealth)
      .catch(() => undefined);
  }, []);

  return (
    <>
      <Head>
        <title>EWS Mealybug IKT</title>
        <meta
          name="description"
          content="Early Warning System monitoring mealybug IKT"
        />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
      </Head>

      <main className="shell">
        <aside className="sidebar">
          <div className="brand">
            <div className="brandMark">EWS</div>
            <div>
              <strong>IKT Mealybug</strong>
              <span>PT Great Giant Pineapple</span>
            </div>
          </div>

          <nav>
            <Link className="navActive" href="/">Dashboard</Link>
            <Link href="/sap-mitigasi">EWS Mitigasi OPT</Link>
            <Link href="/supervisor/trace">Trace Risiko</Link>
            <Link href="/temuan">Temuan Masalah</Link>
          </nav>

          <div className="connection">
            <span>Supabase</span>
            <strong>
              {health
                ? health.supabase.connected
                  ? "Terhubung"
                  : "Belum terhubung"
                : "Memeriksa"}
            </strong>
          </div>
        </aside>

        <section className="content">
          <header className="topbar">
            <div>
              <p>Monitoring lapangan</p>
              <h1>Dashboard EWS Mealybug</h1>
            </div>
            <Link className="loginButton" href="/login">Masuk</Link>
          </header>

          <div className="filters">
            <label>Plantation Group<select><option>Semua PG</option><option>PG 1</option><option>PG 2</option><option>PG 3</option><option>PG 4</option></select></label>
            <label>Wilayah<select><option>Semua Wilayah</option></select></label>
            <label>Umur Buah<select><option>Semua Umur</option><option>8 MG</option><option>9 MG</option><option>10 MG</option></select></label>
            <label>Status EWS<select><option>Semua Status</option><option>Critical</option><option>Mayor</option><option>Minor</option></select></label>
          </div>

          <div className="kpis">
            <article><span>Jumlah Lokasi</span><strong>—</strong><small>Menunggu data Supabase</small></article>
            <article><span>Rata-rata Mealybug</span><strong>—</strong><small>Menunggu data Supabase</small></article>
            <article className="critical"><span>Lokasi Critical</span><strong>—</strong><small>Kriteria ≥ 5%</small></article>
            <article><span>Jumlah Pengamatan</span><strong>—</strong><small>Menunggu data Supabase</small></article>
          </div>

          <div className="grid">
            <article className="panel">
              <h2>Tren Persentase Mealybug</h2>
              <div className="emptyState">Grafik akan terisi setelah tabel pengamatan dibuat di Supabase.</div>
            </article>
            <article className="panel">
              <h2>Distribusi Status EWS</h2>
              <div className="emptyState">Belum ada data pengamatan.</div>
            </article>
          </div>

          <article className="panel tablePanel">
            <div className="panelTitle">
              <h2>Matriks Status EWS per Lokasi</h2>
              <input aria-label="Cari lokasi" placeholder="Cari lokasi..." />
            </div>
            <div className="emptyState">Tabel lokasi akan ditampilkan dari Supabase PostgreSQL.</div>
          </article>
        </section>
      </main>
    </>
  );
}
