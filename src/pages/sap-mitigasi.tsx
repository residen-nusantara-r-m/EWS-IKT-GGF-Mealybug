import Head from "next/head";
import Link from "next/link";
import { useEffect, useState } from "react";
import fs from "node:fs";
import path from "node:path";

export default function SapMitigasi({ initialData }: { initialData: any }) {
  const [data, setData] = useState<any>(initialData);
  const [pg, setPg] = useState("ALL");
  const [activity, setActivity] = useState("ALL");
  const [search, setSearch] = useState("");

  useEffect(() => {
    const params = new URLSearchParams({ pg, activity, search });
    fetch(`/api/sap?${params}`).then((r) => r.json()).then(setData).catch(() => setData(null));
  }, [pg, activity, search]);

  const k = data?.kpis;
  return (
    <>
      <Head><title>EWS Mitigasi OPT — PT Great Giant Foods</title></Head>
      <div className="ews-shell">
        <aside className="ews-sidebar"><div className="brand-box"><img src="/img/ggf-logo.png" alt="GGF" style={{ height: 36 }} /><div className="brand-text"><div className="brand-title">EWS MealyBug</div><div className="brand-sub">IKT - GGF</div></div></div><div className="nav-section-label">Monitoring EWS</div><Link href="/" className="nav-link"><span className="nav-left"><span>📊</span><span>Dashboard EWS Mealybug</span></span></Link><Link href="/sap-mitigasi" className="nav-link active"><span className="nav-left"><span>🐜</span><span>EWS Mitigasi OPT</span></span></Link><Link href="/supervisor/trace" className="nav-link"><span className="nav-left"><span>🧭</span><span>Trace Risiko Mealybug</span></span></Link><Link href="/temuan" className="nav-link"><span className="nav-left"><span>📰</span><span>Temuan Masalah</span></span></Link></aside>
        <div className="ews-main"><header className="ews-topbar"><div className="topbar-title"><h1>EWS Mitigasi OPT</h1><p>Monitoring kepatuhan aplikasi pengendalian vektor semut &amp; spray batang pisang</p></div><Link href="/" className="btn btn-soft btn-sm">← Dashboard</Link></header>
          <main className="ews-content">
            <section className="filter-panel"><div className="filter-grid" style={{ gridTemplateColumns: "repeat(4,minmax(0,1fr))" }}><div className="field-group"><label>Plantation Group</label><select className="field-input" value={pg} onChange={(e) => setPg(e.target.value)}><option value="ALL">Semua PG</option><option>PG 1</option><option>PG 2</option><option>PG 3</option><option>PG 4</option></select></div><div className="field-group"><label>Aktivitas SAP</label><select className="field-input" value={activity} onChange={(e) => setActivity(e.target.value)}><option value="ALL">Semua Aktivitas</option><option value="Psg Umpan Semut">Psg Umpan Semut</option><option value="Spray Batang">Spray Batang</option></select></div><div className="field-group"><label>Cari Lokasi</label><input className="field-input" value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Contoh: 33D" /></div><div className="field-group"><label>Ekspor</label><button type="button" className="btn btn-primary" onClick={() => window.print()}>Cetak / PDF</button></div></div></section>
            <section className="kpi-grid"><article className="kpi-card kpi-emerald"><div className="kpi-label"><span>Lokasi Terpantau SAP</span><span>📍</span></div><div className="kpi-value">{k?.locations || 0}</div><div className="kpi-sub">Data Verifikasi Mitigasi OPT</div></article><article className="kpi-card kpi-amber"><div className="kpi-label"><span>Rata-rata Umpan Semut</span><span>🐜</span></div><div className="kpi-value">{k?.ant || 0}%</div><div className="kpi-sub">Pengendalian vektor</div></article><article className="kpi-card kpi-sky"><div className="kpi-label"><span>Rata-rata Spray Batang</span><span>🚿</span></div><div className="kpi-value">{k?.spray || 0}%</div><div className="kpi-sub">Aplikasi tenaga kerja</div></article><article className="kpi-card kpi-rose"><div className="kpi-label"><span>Kepatuhan Rutin</span><span>⚡</span></div><div className="kpi-value">{k?.routine || 0}</div><div className="kpi-sub">{k?.low || 0} lokasi &lt;50%</div></article></section>
            <section className="card"><div className="card-head"><div><h2>Matriks Verifikasi Mitigasi OPT per Lokasi</h2><p>Status tanaman, bulan aplikasi, cakupan, dan kepatuhan.</p></div></div><div className="table-wrap"><table className="ews-table"><thead><tr><th>PG</th><th>Lokasi</th><th>Status</th><th>Umur</th><th>Efektif / Netto</th><th>Aktivitas</th><th>1</th><th>2</th><th>3</th><th>4</th><th>5</th><th>6</th><th>7</th><th>8</th><th>9</th><th>10</th><th>11</th><th>12</th><th>%</th></tr></thead><tbody>{data?.matrix?.map((row: any) => <tr key={row.key}><td><strong>{row.pg}</strong></td><td><strong>{row.lokasi}</strong></td><td><span className="badge badge-minor">{row.status}</span></td><td>{row.umur} bln</td><td>{row.effective} / {row.netto} HA</td><td>{row.activity}</td>{Array.from({ length: 12 }, (_, i) => <td key={i}>{row.antMonths[i] || row.sprayMonths[i] ? "✔" : "—"}</td>)}<td><strong>{row.pct}%</strong></td></tr>)}</tbody></table></div></section>
            <section className="card" style={{ marginTop: 18 }}><div className="card-head"><div><h2>Analisis Korelasi Mitigasi OPT vs Risiko Mealybug</h2><p>Umpan semut memutus jalur semut sebagai vektor penyebaran mealybug.</p></div></div><div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(240px,1fr))", gap: 12 }}><div className="card"><strong>🐜 Korelasi Umpan Semut</strong><p>Kepatuhan rendah cenderung berkaitan dengan eskalasi persentase mealybug.</p></div><div className="card"><strong>🌱 Status Tanaman</strong><p>Fase generatif umur 6–10 bulan memerlukan pengendalian intensif.</p></div><div className="card"><strong>📐 Efektif vs Netto</strong><p>Pastikan seluruh luasan netto ter-cover oleh realisasi tenaga kerja SAP.</p></div></div></section>
          </main>
        </div>
      </div>
    </>
  );
}

export async function getServerSideProps() {
  const seedPath = path.join(process.cwd(), "storage", "seed", "sap_mitigasi.json");
  const rows = JSON.parse(fs.readFileSync(seedPath, "utf8")) as Array<{ pg: string; lokasi: string; aktivitas: string; months: number[] }>;
  const byLocation = new Map<string, typeof rows>();
  rows.forEach((row) => {
    const key = `${row.pg}-${row.lokasi}`;
    byLocation.set(key, [...(byLocation.get(key) || []), row]);
  });
  const matrix = [...byLocation.entries()].map(([key, items]) => {
    const first = items[0];
    const ant = items.find((item) => item.aktivitas === "Psg Umpan Semut");
    const spray = items.find((item) => item.aktivitas === "Spray Batang");
    const antMonths = ant?.months || Array(12).fill(0);
    const sprayMonths = spray?.months || Array(12).fill(0);
    const antPct = antMonths.reduce((sum, value) => sum + value, 0) / 12 * 100;
    const sprayPct = sprayMonths.reduce((sum, value) => sum + value, 0) / 12 * 100;
    return {
      key,
      pg: first.pg,
      lokasi: first.lokasi,
      status: "PSFC",
      umur: 8,
      effective: 8.5,
      netto: 10,
      activity: "Umpan + Spray",
      antMonths,
      sprayMonths,
      pct: Number(((antPct + sprayPct) / 2).toFixed(1)),
    };
  });
  const antRows = rows.filter((row) => row.aktivitas === "Psg Umpan Semut");
  const sprayRows = rows.filter((row) => row.aktivitas === "Spray Batang");
  const average = (items: typeof rows) => items.length
    ? items.reduce((sum, row) => sum + row.months.reduce((monthSum, value) => monthSum + value, 0) / 12 * 100, 0) / items.length
    : 0;
  return {
    props: {
      initialData: {
        kpis: {
          locations: byLocation.size,
          ant: Number(average(antRows).toFixed(1)),
          spray: Number(average(sprayRows).toFixed(1)),
          routine: matrix.filter((item) => item.pct >= 75).length,
          low: matrix.filter((item) => item.pct < 50).length,
        },
        matrix,
      },
    },
  };
}
