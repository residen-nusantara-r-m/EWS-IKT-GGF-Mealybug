import Head from "next/head";
import Link from "next/link";

export default function Temuan() {
  return (
    <>
      <Head><title>Temuan Masalah | EWS Mealybug IKT</title></Head>
      <main className="loginPage">
        <section className="loginCard">
          <h1>Temuan Masalah</h1>
          <p>Dokumentasi lapangan dan Packing House beserta bukti foto akan menggunakan Supabase Storage.</p>
          <Link className="loginButton" href="/">Kembali ke Dashboard</Link>
        </section>
      </main>
    </>
  );
}
