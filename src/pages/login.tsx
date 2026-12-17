import Head from "next/head";
import { FormEvent, useState } from "react";
import { createClient } from "@supabase/supabase-js";

export default function Login() {
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setMessage("");

    const form = new FormData(event.currentTarget);
    const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
    const key = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY;
    if (!url || !key) {
      setMessage("Konfigurasi Supabase belum tersedia.");
      setLoading(false);
      return;
    }

    const supabase = createClient(url, key);
    const { error } = await supabase.auth.signInWithPassword({
      email: String(form.get("email")),
      password: String(form.get("password")),
    });

    setLoading(false);
    setMessage(error ? error.message : "Login berhasil.");
  }

  return (
    <>
      <Head><title>Masuk | EWS Mealybug IKT</title></Head>
      <main className="loginPage">
        <form className="loginCard" onSubmit={submit}>
          <div className="brandMark">EWS</div>
          <h1>Masuk ke EWS IKT</h1>
          <p>Gunakan akun yang terdaftar pada Supabase Auth.</p>
          <label>Email<input name="email" type="email" required /></label>
          <label>Password<input name="password" type="password" required /></label>
          {message && <div className="notice">{message}</div>}
          <button disabled={loading}>{loading ? "Memproses..." : "Masuk"}</button>
        </form>
      </main>
    </>
  );
}
