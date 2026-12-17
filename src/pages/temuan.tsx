import Head from "next/head";
import Link from "next/link";

export default function Temuan() {
  const news = [
    {
      pg: "PG 1",
      location: "033D-A3",
      severity: "Perhatian",
      title: "Temuan Koloni Mealybug & Aktivitas Semut Vektor",
      summary: "Peningkatan koloni mealybug pada tandan buah umur 10 MG yang berasosiasi dengan jalur semut.",
      content: "Tim IKT bersama QC lapangan melakukan verifikasi langsung. Diperlukan penguatan pemasangan umpan semut dan spray batang pisang.",
      image: "/img/plantation-1.jpg",
    },
  ];
  return (
    <>
      <Head><title>Temuan Masalah PH — EWS IKT</title></Head>
      <div className="ews-shell"><aside className="ews-sidebar"><div className="brand-box"><img src="/img/ggf-logo.png" alt="GGF" style={{ height: 36 }} /><div className="brand-text"><div className="brand-title">EWS MealyBug</div><div className="brand-sub">IKT - GGF</div></div></div><div className="nav-section-label">Monitoring EWS</div><Link href="/" className="nav-link"><span className="nav-left"><span>📊</span><span>Dashboard EWS Mealybug</span></span></Link><Link href="/sap-mitigasi" className="nav-link"><span className="nav-left"><span>🐜</span><span>EWS Mitigasi OPT</span></span></Link><Link href="/supervisor/trace" className="nav-link"><span className="nav-left"><span>🧭</span><span>Trace Risiko Mealybug</span></span></Link><Link href="/temuan" className="nav-link active"><span className="nav-left"><span>📰</span><span>Temuan Masalah</span></span></Link></aside>
        <div className="ews-main"><header className="ews-topbar"><div className="topbar-title"><h1>Temuan Masalah PH &amp; Berita Lapangan</h1><p>Dokumentasi temuan lapangan dan Packing House.</p></div><Link href="/" className="btn btn-soft btn-sm">← Dashboard</Link></header>
          <main className="ews-content"><section className="card"><div className="card-head"><div><h2>+ Tambah Berita / Temuan Masalah PH</h2><p>Unggah foto dan penjelasan lengkap untuk tim PG 1–4.</p></div></div><div className="filter-grid" style={{ gridTemplateColumns: "repeat(4,minmax(0,1fr))" }}><div className="field-group"><label>Judul</label><input className="field-input" placeholder="Judul temuan" /></div><div className="field-group"><label>Plantation Group</label><select className="field-input"><option>Semua PG</option><option>PG 1</option><option>PG 2</option><option>PG 3</option><option>PG 4</option></select></div><div className="field-group"><label>Kode Lokasi / PH</label><input className="field-input" placeholder="033D / PH-1" /></div><div className="field-group"><label>Tingkat</label><select className="field-input"><option>Info</option><option>Perhatian</option><option>Kritis</option></select></div></div></section>
            <div className="trace-grid">{news.map((item) => <article className="card" key={item.location} style={{ padding: 0, overflow: "hidden" }}><img src={item.image} alt={item.title} style={{ width: "100%", height: 190, objectFit: "cover" }} /><div style={{ padding: 18 }}><div style={{ display: "flex", justifyContent: "space-between" }}><strong style={{ color: "var(--emerald-700)" }}>{item.pg} · {item.location}</strong><span className="badge badge-mayor">{item.severity}</span></div><h3>{item.title}</h3><p>{item.summary}</p><p style={{ color: "var(--ink-muted)" }}>{item.content}</p></div></article>)}</div>
          </main></div></div>
    </>
  );
}
