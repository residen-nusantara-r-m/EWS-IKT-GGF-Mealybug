import Head from "next/head";
import Link from "next/link";

export default function Trace() {
  return (
    <>
      <Head><title>Trace Risiko | EWS Mealybug IKT</title></Head>
      <main className="loginPage">
        <section className="loginCard">
          <h1>Trace Risiko Mealybug</h1>
          <p>Analisis histori, arah tren, dan proyeksi +2/+4 minggu akan dibaca dari tabel pengamatan Supabase.</p>
          <Link className="loginButton" href="/">Kembali ke Dashboard</Link>
        </section>
      </main>
    </>
  );
}
