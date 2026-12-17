import Head from "next/head";
import Link from "next/link";

export default function SapMitigasi() {
  return (
    <>
      <Head><title>Mitigasi OPT | EWS Mealybug IKT</title></Head>
      <main className="loginPage">
        <section className="loginCard">
          <h1>EWS Mitigasi OPT</h1>
          <p>Modul SAP akan menampilkan status PSY1, PSY2, PSY3, PSFC, cakupan, dan matriks bulanan setelah schema Supabase siap.</p>
          <Link className="loginButton" href="/">Kembali ke Dashboard</Link>
        </section>
      </main>
    </>
  );
}
