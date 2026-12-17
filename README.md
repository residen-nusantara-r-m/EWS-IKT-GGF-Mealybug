# EWS MealyBug IKT — PT Great Giant Pineapple (PG 1 s.d. PG 4)

Sistem Early Warning System (EWS) Monitoring Hama Mealybug komoditas pisang **Instalasi Karantina Tumbuhan (IKT)** PT Great Giant Pineapple dengan arsitektur MVC siap-deploy di VS Code, kontrol akses 3 peran pengguna, analisis tren kenaikan/penurunan & trace risiko kedepan, Live Maps PG 1–4 terintegrasi Google Maps, serta proteksi keamanan berlapis (Anti-Malware & WAF Shield).

---

## Struktur Folder Proyek (VS Code Ready)

```text
ews-mealybug-ikt/
├── app.py                          # Entry point WSGI / Development server
├── requirements.txt                # Dependensi Python (Flask, Argon2id, Bleach, Gunicorn)
├── Procfile                        # Deploy PaaS (Render / Railway / Heroku)
├── Dockerfile                      # Deploy container non-root
├── .env.example                    # Template variabel lingkungan produksi
├── app/
│   ├── __init__.py                 # App factory, security headers, blueprints
│   ├── config.py                   # Konfigurasi keamanan, CSRF, rate limit, DB
│   ├── database.py                 # SQLite WAL + parameterized query schema
│   ├── http/
│   │   ├── controllers/
│   │   │   ├── auth_controller.py
│   │   │   ├── dashboard_controller.py
│   │   │   ├── admin/
│   │   │   │   ├── admin_dashboard_controller.py
│   │   │   │   ├── user_controller.py
│   │   │   │   ├── lokasi_controller.py
│   │   │   │   └── security_log_controller.py
│   │   │   ├── pengamat/
│   │   │   │   ├── input_data_controller.py
│   │   │   │   └── riwayat_controller.py
│   │   │   └── supervisor/
│   │   │       ├── verifikasi_controller.py
│   │   │       └── trace_audit_controller.py
│   │   ├── middleware/
│   │   │   ├── pastikan_role.py    # RBAC role guard (Admin, Pengamat, Supervisor)
│   │   │   ├── security_shield.py  # WAF, Anti-Malware CSV scanner, CSRF, Rate Limit, CSP
│   │   │   └── audit_trail.py      # Pencatatan insiden keamanan & audit pengguna
│   │   └── requests/
│   │       ├── auth_request.py
│   │       ├── observation_request.py
│   │       └── approval_request.py
│   ├── models/
│   │   ├── user.py
│   │   ├── observation.py
│   │   ├── location_geo.py
│   │   └── security_event.py
│   └── services/
│       ├── ews_analytics.py        # KPI, Delta Naik/Turun % MB, Trace Proyeksi +2/+4 Minggu
│       ├── geo_service.py          # Georeferensi PG 1–3 Lampung Tengah & PG 4 Way Kambas
│       └── seed_service.py         # Seeder 4.947 data aktual Excel + 3 akun simulasi
├── resources/views/
│   ├── layouts/app.html
│   ├── partials/{header,sidebar,footer}.html
│   ├── components/ews_badge.html
│   ├── auth/{login,blocked}.html
│   ├── dashboard/index.html
│   ├── admin/{index,users,lokasi,security}.html
│   ├── pengamat/{input,riwayat}.html
│   └── supervisor/{verifikasi,trace}.html
├── public/
│   ├── css/ews-theme.css
│   ├── js/{ews-dashboard,ews-charts,ews-map}.js
│   └── vendor/{leaflet.css,vendor-charts-map.js}
├── storage/
│   ├── seed/qc_workbook.json       # 4.947 data aktual PG 1–4
│   └── logs/security.log
└── tests/
    └── test_security_and_workflow.py
```

---

## Akun Simulasi 3 Peran Pengguna

| Peran | Username | Password | Hak Akses Utama |
|---|---|---|---|
| **Admin** | `admin` | `Admin@GGP2026!` | Manajemen user, GPS blok, Security & Anti-Malware Center, Impor CSV aman |
| **Pengamat (QC)** | `pengamat` | `Pengamat@GGP2026!` | Input data lapangan, ambil GPS perangkat, pantau status & revisi pengajuan |
| **Supervisor** | `supervisor` | `Supervisor@GGP2026!` | Verifikasi & ACC / Tolak laporan Pengamat, cek anomali, Trace Risiko Kedepan |

> **Catatan Produksi:** Segera ubah seluruh password bawaan melalui menu **Admin → Manajemen Pengguna** dan atur `EWS_SECRET_KEY` + `SESSION_COOKIE_SECURE=1` di `.env` sebelum publikasi online.

---

## Menjalankan di Lokal (VS Code Terminal)

```bash
pip install -r requirements.txt
python app.py
```
Buka browser ke `http://127.0.0.1:5050`.

## Deploy ke Vercel

Vercel mendeteksi aplikasi Flask dari `app.py`. Tambahkan environment variables ini di **Project → Settings → Environment Variables**:

- `EWS_SECRET_KEY`: kunci acak tetap, misalnya hasil `python -c "import secrets; print(secrets.token_hex(32))"`.
- `SESSION_COOKIE_SECURE`: `1`.

Tanpa `EWS_SECRET_KEY`, aplikasi memakai kunci sementara dan sesi login dapat terputus saat instance berubah.

**Penting:** SQLite lokal pada Vercel hanya disimpan sementara di `/tmp`. Data, akun yang dibuat, dan perubahan aplikasi dapat hilang atau berbeda antar-instance. Ini hanya cukup untuk demo; untuk penggunaan nyata, hubungkan aplikasi ke database eksternal yang persisten.

## Deploy ke Hosting / Server Produksi

1. **PaaS (Render / Railway / VPS Linux):**
   ```bash
   gunicorn -w 4 -b 0.0.0.0:8080 app:app
   ```
2. **Docker:**
   ```bash
   docker build -t ews-mealybug-ikt .
   docker run -d -p 8080:8080 -e EWS_SECRET_KEY="$(openssl rand -hex 32)" ews-mealybug-ikt
   ```
