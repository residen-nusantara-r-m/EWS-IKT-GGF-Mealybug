import Head from "next/head";
import Link from "next/link";
import { useEffect, useState } from "react";

export default function Trace() {
  const [rows, setRows] = useState<any[]>([]);
  const [pg, setPg] = useState("ALL");
  const [age, setAge] = useState("ALL");
  const [direction, setDirection] = useState("ALL");
  const [search, setSearch] = useState("");
  useEffect(() => {
    const params = new URLSearchParams({ pg, age, direction, search });
    fetch(`/api/trace?${params}`).then((r) => r.json()).then((body) => setRows(body.locations || [])).catch(() => setRows([]));
  }, [pg, age, direction, search]);

  return (
    <>
      <Head><title>Trace Risiko Kedepan — EWS MealyBug IKT</title></Head>
      <div className="ews-shell"><aside className="ews-sidebar"><div className="brand-box"><img src="/img/ggf-logo.png" alt="GGF" style={{ height: 36 }} /><div className="brand-text"><div className="brand-title">EWS MealyBug</div><div className="brand-sub">IKT - GGF</div></div></div><div className="nav-section-label">Monitoring EWS</div><Link href="/" className="nav-link"><span className="nav-left"><span>📊</span><span>Dashboard EWS Mealybug</span></span></Link><Link href="/sap-mitigasi" className="nav-link"><span className="nav-left"><span>🐜</span><span>EWS Mitigasi OPT</span></span></Link><Link href="/supervisor/trace" className="nav-link active"><span className="nav-left"><span>🧭</span><span>Trace Risiko Mealybug</span></span></Link><Link href="/temuan" className="nav-link"><span className="nav-left"><span>📰</span><span>Temuan Masalah</span></span></Link></aside>
        <div className="ews-main"><header className="ews-topbar"><div className="topbar-title"><h1>Trace Kedepannya &amp; Proyeksi Eskalasi Lokasi</h1><p>Prediksi arah perkembangan berdasarkan histori pengamatan.</p></div><Link href="/" className="btn btn-soft btn-sm">← Dashboard</Link></header>
          <main className="ews-content"><section className="card"><div className="filter-grid" style={{ gridTemplateColumns: "repeat(4,minmax(0,1fr))" }}><div className="field-group"><label>Plantation Group</label><select className="field-input" value={pg} onChange={(e) => setPg(e.target.value)}><option value="ALL">Semua PG</option><option>PG 1</option><option>PG 2</option><option>PG 3</option><option>PG 4</option></select></div><div className="field-group"><label>Umur Buah</label><select className="field-input" value={age} onChange={(e) => setAge(e.target.value)}><option value="ALL">Semua Umur</option><option>8 MG</option><option>9 MG</option><option>10 MG</option></select></div><div className="field-group"><label>Arah Tren</label><select className="field-input" value={direction} onChange={(e) => setDirection(e.target.value)}><option value="ALL">Semua Arah</option><option value="up">Naik / Eskalasi</option><option value="down">Turun / Membaik</option><option value="flat">Stabil</option></select></div><div className="field-group"><label>Cari Lokasi</label><input className="field-input" value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Kode lokasi / wilayah" /></div></div></section>
            <section className="card"><div className="table-wrap"><table className="ews-table"><thead><tr><th>PG · Blok</th><th>Wilayah</th><th>Terakhir</th><th>Puncak</th><th>Arah Tren</th><th>Proyeksi +2 Mgg</th><th>Proyeksi +4 Mgg</th><th>Google Maps</th></tr></thead><tbody>{rows.slice(0, 100).map((row) => <tr key={row.key}><td><strong>{row.pg} · {row.block}</strong><br /><span style={{ fontSize: ".74rem", color: "var(--ink-muted)" }}>{row.count} pengamatan</span></td><td>{row.region}</td><td><strong>{(row.latestRate * 100).toFixed(2)}%</strong><br /><span style={{ fontSize: ".74rem", color: "var(--ink-muted)" }}>{row.latestDate}</span></td>            <td><span className={`badge badge-${row.peakStatus.toLowerCase() === "critical" ? "critical" : row.peakStatus.toLowerCase() === "mayor" ? "mayor" : "minor"}`}>{(row.peakRate * 100).toFixed(2)}%</span></td><td><span className={`badge badge-${row.trendCode === "up" ? "up" : row.trendCode === "down" ? "down" : "flat"}`}>{row.trendDirection}</span></td><td><strong>{(row.proj2 * 100).toFixed(2)}%</strong></td><td><span className="badge badge-critical">{(row.proj4 * 100).toFixed(2)}%</span></td><td><a className="btn btn-soft btn-sm" href={`https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(`${row.pg} ${row.block} Lampung`)}`} target="_blank" rel="noreferrer">Maps ↗</a></td></tr>)}</tbody></table></div></section>
          </main></div></div>
    </>
  );
}
