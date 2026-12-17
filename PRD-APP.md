# PRD-APP.md — EWS MealyBug IKT (PT Great Giant Foods, PG 1–PG 4)

## 1. Tech Stack Overview
- **Frontend (Production Web & Mobile PWA):** Next.js (App Router) / HTML5 + Tailwind CSS + Chart.js + Leaflet GIS
- **Backend API:** Python 3.11 + Flask (REST API & Jinja2 SSR) / Next.js API Routes
- **Database:** Supabase (PostgreSQL + Row Level Security) / SQLite (Local Production Seed)
- **Authentication & Security:** Argon2id Password Hashing, CSRF Protection, Anti-XSS/SQLi WAF, Brute-Force Lockout, Audit Trail
- **Deployment & Hosting:** Vercel (Frontend/Next.js) + Supabase (`.env.local`)
- **Testing & QA:** Zest Agent URL Verification & `tests/test_security_and_workflow.py`

## 2. Scope & Role Pengguna
Sistem menggunakan **2 peran pengguna** utama:
1. **`admin`** (`Admin Sistem EWS IKT`): Akses penuh seluruh modul monitoring, Manajemen Pengguna, Koordinat GPS Lokasi, Security & Anti-Malware, serta input/update Temuan Masalah.
2. **`user`** (`Pengguna Biasa`): Akses penuh 4 modul monitoring utama (`Dashboard EWS Mealybug`, `EWS Mitigasi OPT`, `Trace Risiko Mealybug`, `Temuan Masalah`) serta menerima notifikasi status lokasi (Critical / Mayor / Aman) di HP/Browser.

## 3. Daftar Fitur & Requirements
1. **Dashboard EWS Mealybug & Live Maps (`/`)**
   - Filter terpusat: Plantation Group (`PG 1–4`), Wilayah (`Wil 1–12` urut numerik), Umur Buah (`8–10 MG`), Bulan, Status EWS (`Critical ≥ 5%`, `Mayor 2,5–<5%`, `Minor < 2,5%`), Week, Tahun, Divisi, Kode Lokasi, Clone, Sumber Data.
   - 4 KPI Cards dengan tooltip `ⓘ`: `Jumlah Lokasi Pengamatan`, `Rata-rata % Mealybug`, `Lokasi Critical (≥ 5%)`, `Jumlah Pengamatan`.
   - Grafik analitik di bagian atas: Tren Rata-rata % Mealybug per PG, Perubahan Persentase Mealybug Antarperiode (Poin Persentase), 10 Lokasi dengan Persentase Mealybug (Tertinggi/Terendah), Distribusi Status & Ringkasan per PG.
   - **Matriks Status EWS per Lokasi** di bawah grafik dengan pencarian & pengurutan, terhubung langsung ke **Live Maps** dan **Google Maps**.
2. **EWS Mitigasi OPT (`/sap-mitigasi`)**
   - Integrasi data SAP Umpan Semut & Spray Batang Pisang.
   - Menampilkan **Status Tanaman (`PSY1`, `PSY2`, `PSY3`, `PSFC`)**, **Umur (Bulan)**, **Hasil Efektif vs Luas Netto (HA)**, dan **% Cakupan**.
   - Filter PG, Aktivitas TK, Status Tanaman, Bulan Aplikasi, Urutkan Kepatuhan (`Rutin ≥75%`, `Belum <50%`), serta ekspor **CSV** & **Cetak/PDF**.
   - Simbol matriks bulanan standar: `✔` (Terlaksana & terverifikasi), `◷` (Menunggu verifikasi), `✕` (Tidak terlaksana hingga panen), `!` (Terlambat), `—` (Tidak dijadwalkan), `…` (Belum jatuh tempo).
3. **Trace Risiko Mealybug (`/supervisor/trace`)**
   - Analisis histori pengamatan, arah tren, proyeksi +2 & +4 minggu, serta filter PG, Umur Buah, Arah Tren, Status EWS, dan Pencarian Lokasi.
4. **Temuan Masalah (`/temuan`)**
   - Dokumentasi temuan masalah lapangan & Packing House (PH) lengkap dengan foto evidence dan penjelasan real-time.
5. **Notifikasi Status Lokasi di HP (Web Push / Browser Notification)**
   - Peringatan otomatis untuk lokasi Critical/Mayor/Aman agar QC/pengguna langsung mengetahui kondisi tanpa harus membuka web terus-menerus.

## 4. Konfigurasi Supabase (`.env.local`) & Deploy Vercel
```env
NEXT_PUBLIC_SUPABASE_URL=https://<your-project-ref>.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=<your-anon-key>
SUPABASE_SERVICE_ROLE_KEY=<your-service-role-key>
```
1. Hubungkan repository ke **Vercel**, masukkan environment variables di atas, lalu klik **Deploy**.
2. Setelah URL aktif (mis. `https://ews-mealybug-ikt.vercel.app`), jalankan pengujian **Zest Agent** terhadap URL tersebut untuk memastikan seluruh endpoint, login, filter, dan responsivitas HP berjalan 100%.
