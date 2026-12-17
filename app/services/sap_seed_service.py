"""Seeder for SAP Mitigasi OPT (Psg Umpan Semut & Spray Batang) + Field News."""
from app.database import get_db
from app.http.middleware.audit_trail import utc_now_iso

# Data aktual Verifikasi Mitigasi OPT (Based on SAP) Periode Tahun 2026
# Format: (pg_num, lokasi, aktivitas, [m1..m12])
SAP_MITIGASI_ROWS = [
    ("PG 1", "17G", "Psg Umpan Semut", [1,1,1,0,1,1,1,1,1,1,1,0]),
    ("PG 1", "17G", "Spray Batang", [0,0,0,0,1,0,0,1,1,1,0,0]),
    ("PG 1", "04H2", "Psg Umpan Semut", [0,0,1,0,1,0,1,0,0,0,0,0]),
    ("PG 1", "04H2", "Spray Batang", [0,0,0,0,0,0,0,1,1,1,0,0]),
    ("PG 1", "034D2", "Psg Umpan Semut", [1,1,0,1,1,1,1,1,1,1,1,0]),
    ("PG 1", "034D2", "Spray Batang", [0,0,0,0,0,0,0,0,0,1,1,0]),
    ("PG 1", "014F1", "Psg Umpan Semut", [1,1,0,1,1,1,1,1,1,1,1,0]),
    ("PG 1", "014F1", "Spray Batang", [0,0,0,0,0,0,0,0,1,1,1,0]),
    ("PG 1", "21C2", "Psg Umpan Semut", [1,0,0,1,1,1,1,0,1,1,1,0]),
    ("PG 1", "21C2", "Spray Batang", [0,0,0,0,0,0,0,0,0,1,1,0]),
    ("PG 1", "33C", "Psg Umpan Semut", [1,1,0,1,1,1,1,1,1,1,1,0]),
    ("PG 1", "33C", "Spray Batang", [1,0,1,1,0,0,0,0,0,1,1,0]),
    ("PG 1", "55C1", "Psg Umpan Semut", [1,1,1,1,1,1,1,1,1,1,1,0]),
    ("PG 1", "55C1", "Spray Batang", [0,0,0,0,0,0,0,0,1,1,1,0]),
    ("PG 1", "33D", "Psg Umpan Semut", [1,1,0,1,1,1,1,1,1,1,1,0]),
    ("PG 1", "33D", "Spray Batang", [1,0,1,1,0,0,0,0,1,1,1,0]),
    ("PG 1", "33A", "Psg Umpan Semut", [1,1,0,1,1,1,1,1,1,1,1,0]),
    ("PG 1", "33A", "Spray Batang", [1,0,0,1,0,0,0,0,1,1,1,0]),
    ("PG 2", "114C", "Psg Umpan Semut", [0,0,0,1,1,1,1,1,1,1,1,0]),
    ("PG 2", "114C", "Spray Batang", [0,0,0,0,0,0,0,0,1,1,1,0]),
    ("PG 2", "112G", "Psg Umpan Semut", [1,1,1,1,1,1,1,1,1,1,1,0]),
    ("PG 2", "112G", "Spray Batang", [0,0,0,0,1,1,0,1,1,1,1,0]),
    ("PG 2", "107A2", "Psg Umpan Semut", [1,1,0,1,1,1,1,1,1,1,1,0]),
    ("PG 2", "107A2", "Spray Batang", [0,0,0,0,0,0,0,0,1,1,1,0]),
    ("PG 3", "573E2", "Psg Umpan Semut", [1,0,0,0,0,0,1,0,1,1,1,0]),
    ("PG 3", "573E2", "Spray Batang", [0,0,0,0,0,0,0,0,1,1,1,0]),
    ("PG 3", "564D2B", "Psg Umpan Semut", [0,0,0,0,0,1,1,0,1,1,1,0]),
    ("PG 3", "564D2B", "Spray Batang", [0,0,0,0,0,0,0,0,1,1,1,0]),
    ("PG 3", "571B2", "Psg Umpan Semut", [0,0,0,0,0,0,1,1,1,1,1,0]),
    ("PG 3", "571B2", "Spray Batang", [0,0,0,0,0,0,0,1,1,1,1,0]),
    ("PG 3", "573F4", "Psg Umpan Semut", [0,0,0,0,1,0,1,0,1,1,1,0]),
    ("PG 3", "573F4", "Spray Batang", [0,0,0,0,0,0,0,0,1,1,1,0]),
    ("PG 3", "545B2", "Psg Umpan Semut", [1,1,1,1,1,0,1,0,1,1,1,0]),
    ("PG 3", "545B2", "Spray Batang", [0,0,0,0,0,0,1,0,1,1,1,0]),
    ("PG 3", "524C", "Psg Umpan Semut", [0,0,0,0,1,0,1,0,1,1,1,0]),
    ("PG 3", "524C", "Spray Batang", [1,0,0,0,1,1,1,0,1,1,1,0]),
    ("PG 1", "04F", "Psg Umpan Semut", [0,0,1,0,1,0,1,0,1,1,1,0]),
    ("PG 1", "04F", "Spray Batang", [0,0,0,0,0,0,0,0,1,1,1,0]),
    ("PG 1", "30A3", "Psg Umpan Semut", [1,1,1,1,1,1,1,1,1,1,1,0]),
    ("PG 1", "30A3", "Spray Batang", [0,0,0,0,0,0,0,0,1,1,1,0]),
    ("PG 1", "30A6", "Psg Umpan Semut", [0,1,1,1,1,1,1,1,1,1,1,0]),
    ("PG 1", "30A6", "Spray Batang", [0,0,0,0,0,0,0,0,1,1,1,0]),
    ("PG 1", "50C1", "Psg Umpan Semut", [1,1,1,1,1,1,1,1,1,1,1,0]),
    ("PG 1", "50C1", "Spray Batang", [0,0,0,1,1,0,0,0,1,1,1,0]),
    ("PG 1", "55C2", "Psg Umpan Semut", [1,1,1,1,1,1,1,1,1,0,0,0]),
    ("PG 1", "55C2", "Spray Batang", [0,0,0,0,0,0,0,0,1,1,1,0]),
    ("PG 1", "30B", "Psg Umpan Semut", [0,0,0,1,1,1,1,1,1,1,1,0]),
    ("PG 1", "30B", "Spray Batang", [0,0,0,0,0,0,0,1,1,1,1,0]),
    ("PG 1", "30A5", "Psg Umpan Semut", [1,1,1,1,1,1,1,1,1,1,1,0]),
    ("PG 1", "30A5", "Spray Batang", [0,0,0,0,0,0,0,0,1,1,1,0]),
    ("PG 2", "107K", "Psg Umpan Semut", [1,1,0,1,1,1,1,1,1,1,1,0]),
    ("PG 2", "107K", "Spray Batang", [0,0,0,0,0,0,0,0,0,1,1,0]),
    ("PG 2", "109B1", "Psg Umpan Semut", [1,1,1,1,1,1,1,1,1,1,1,0]),
    ("PG 2", "109B1", "Spray Batang", [0,0,0,0,0,0,0,1,1,1,1,0]),
    ("PG 2", "107G", "Psg Umpan Semut", [0,0,0,1,1,1,1,1,1,1,1,0]),
    ("PG 2", "107G", "Spray Batang", [0,0,0,0,0,0,0,1,1,1,1,0]),
    ("PG 3", "517A", "Psg Umpan Semut", [0,0,0,0,1,0,1,0,1,1,1,0]),
    ("PG 3", "517A", "Spray Batang", [0,0,0,0,0,1,1,0,1,1,1,0]),
    ("PG 3", "541A1B", "Psg Umpan Semut", [1,1,1,1,0,1,1,0,1,1,1,0]),
    ("PG 3", "541A1B", "Spray Batang", [0,0,0,0,0,0,0,0,0,0,0,0]),
    ("PG 3", "552A2", "Psg Umpan Semut", [1,0,1,0,1,0,1,1,1,1,1,0]),
    ("PG 3", "552A2", "Spray Batang", [0,0,0,0,0,0,0,0,0,0,0,0]),
    ("PG 3", "573A2B", "Psg Umpan Semut", [1,0,1,0,1,0,1,0,1,1,1,0]),
    ("PG 3", "573A2B", "Spray Batang", [0,0,0,0,0,0,0,0,0,0,0,0]),
    ("PG 3", "571B2B", "Psg Umpan Semut", [0,0,0,0,0,0,1,0,1,1,1,0]),
    ("PG 3", "571B2B", "Spray Batang", [0,0,0,0,0,0,0,0,0,0,0,0]),
    ("PG 3", "571B2A", "Psg Umpan Semut", [0,0,0,0,0,1,1,1,1,1,1,0]),
    ("PG 3", "571B2A", "Spray Batang", [0,0,0,0,0,0,0,1,0,0,0,0]),
    ("PG 3", "571C2", "Psg Umpan Semut", [1,0,0,1,0,0,0,1,1,1,1,0]),
    ("PG 3", "571C2", "Spray Batang", [0,0,0,0,0,0,0,0,0,0,0,0]),
    ("PG 4", "413Z", "Psg Umpan Semut", [1,1,0,0,1,1,0,0,1,1,1,0]),
    ("PG 4", "413Z", "Spray Batang", [1,1,1,1,1,1,1,1,1,1,1,0]),
    ("PG 4", "409G3", "Psg Umpan Semut", [1,0,0,0,0,0,1,0,1,1,1,0]),
    ("PG 4", "409G3", "Spray Batang", [1,1,0,1,1,1,1,1,1,1,1,0]),
    ("PG 4", "407V3", "Psg Umpan Semut", [0,0,1,1,1,1,0,1,1,1,1,0]),
    ("PG 4", "407V3", "Spray Batang", [1,1,0,1,1,1,0,1,1,1,1,0]),
    ("PG 4", "408F3", "Psg Umpan Semut", [0,0,1,1,1,1,0,0,1,1,1,0]),
    ("PG 4", "408F3", "Spray Batang", [0,0,0,1,1,1,1,1,1,1,1,0]),
    ("PG 4", "411K", "Psg Umpan Semut", [1,1,1,1,0,0,0,0,1,1,1,0]),
    ("PG 4", "411K", "Spray Batang", [1,1,1,1,1,1,0,1,1,1,1,0]),
    ("PG 4", "412B1", "Psg Umpan Semut", [0,0,1,1,1,0,1,0,1,1,1,0]),
    ("PG 4", "412B1", "Spray Batang", [0,0,1,1,1,1,1,1,1,1,1,0]),
    ("PG 1", "38C3", "Psg Umpan Semut", [1,1,0,1,1,1,1,1,1,1,1,0]),
    ("PG 1", "38C3", "Spray Batang", [1,1,0,0,0,0,1,0,1,1,0,0]),
    ("PG 1", "79C", "Psg Umpan Semut", [0,0,0,0,0,1,1,1,1,1,1,0]),
    ("PG 1", "79C", "Spray Batang", [0,0,0,0,0,0,0,0,0,0,0,0]),
    ("PG 3", "571A", "Psg Umpan Semut", [0,0,0,0,0,1,1,1,1,1,1,0]),
    ("PG 3", "571A", "Spray Batang", [0,0,0,0,0,0,0,1,0,0,0,0]),
    ("PG 3", "571C1", "Psg Umpan Semut", [1,0,0,1,0,0,1,1,1,1,1,0]),
    ("PG 3", "571C1", "Spray Batang", [0,0,0,0,0,0,0,1,1,0,0,0]),
    ("PG 3", "552C3", "Psg Umpan Semut", [1,1,1,1,1,1,1,1,1,1,1,0]),
    ("PG 3", "552C3", "Spray Batang", [0,0,0,0,0,0,0,1,0,0,0,0]),
    ("PG 3", "573A2", "Psg Umpan Semut", [0,0,0,0,0,1,0,0,1,1,1,0]),
    ("PG 3", "573A2", "Spray Batang", [0,0,0,0,0,0,0,1,0,0,0,0]),
    ("PG 1", "14E2", "Psg Umpan Semut", [1,1,0,1,1,1,1,1,1,1,1,0]),
    ("PG 1", "14E2", "Spray Batang", [0,0,0,0,0,0,0,0,1,0,0,0]),
    ("PG 1", "27J", "Psg Umpan Semut", [1,1,0,1,1,1,1,1,1,1,1,0]),
    ("PG 1", "27J", "Spray Batang", [1,1,0,0,0,0,1,0,1,1,1,0]),
    ("PG 1", "28C", "Psg Umpan Semut", [1,1,0,1,1,1,1,1,1,1,1,0]),
    ("PG 1", "28C", "Spray Batang", [0,1,0,0,0,0,1,0,1,1,1,0]),
    ("PG 1", "71D4", "Psg Umpan Semut", [0,1,0,1,1,1,1,1,1,1,1,0]),
    ("PG 1", "71D4", "Spray Batang", [0,0,0,0,0,0,0,0,1,0,0,0]),
    ("PG 1", "34E1", "Psg Umpan Semut", [1,1,1,1,1,1,1,1,1,1,1,0]),
    ("PG 1", "34E1", "Spray Batang", [0,0,0,0,0,0,0,0,1,1,0,0]),
    ("PG 1", "56F", "Psg Umpan Semut", [1,1,1,1,1,1,1,1,1,1,1,0]),
    ("PG 1", "56F", "Spray Batang", [0,0,0,0,0,0,0,1,1,0,0,0]),
    ("PG 1", "37E", "Psg Umpan Semut", [1,1,0,1,1,1,1,1,1,1,1,0]),
    ("PG 1", "37E", "Spray Batang", [0,0,0,0,1,1,1,1,1,1,0,0]),
    ("PG 1", "34D3", "Psg Umpan Semut", [1,1,1,1,1,1,1,1,1,1,1,0]),
    ("PG 1", "34D3", "Spray Batang", [0,0,0,0,0,0,1,0,1,1,1,0]),
    ("PG 3", "553D1", "Psg Umpan Semut", [1,1,0,1,1,1,1,1,1,1,1,0]),
    ("PG 3", "553D1", "Spray Batang", [0,0,0,0,0,0,0,1,1,1,0,0]),
    ("PG 3", "541A1A", "Psg Umpan Semut", [1,1,1,1,1,1,1,1,1,1,1,0]),
    ("PG 3", "541A1A", "Spray Batang", [0,0,0,0,0,0,0,0,1,1,0,0]),
    ("PG 3", "552C2", "Psg Umpan Semut", [1,1,1,1,1,1,1,1,1,1,1,0]),
    ("PG 3", "552C2", "Spray Batang", [0,0,0,0,0,0,0,1,0,0,0,0]),
    ("PG 3", "571A2A", "Psg Umpan Semut", [0,0,0,0,0,1,1,1,1,1,1,0]),
    ("PG 3", "571A2A", "Spray Batang", [0,0,0,0,0,0,0,1,0,0,0,0]),
    ("PG 1", "15B", "Psg Umpan Semut", [0,0,0,0,0,0,1,1,1,1,1,0]),
    ("PG 1", "15B", "Spray Batang", [0,0,0,0,0,0,0,0,1,1,1,0]),
    ("PG 1", "22C", "Psg Umpan Semut", [0,1,0,1,0,1,1,1,1,1,1,0]),
    ("PG 1", "22C", "Spray Batang", [0,0,0,0,0,0,0,0,1,1,0,0]),
    ("PG 1", "27D", "Psg Umpan Semut", [1,1,0,1,1,1,1,1,1,1,1,0]),
    ("PG 1", "27D", "Spray Batang", [1,1,0,0,0,0,1,0,1,1,1,0]),
    ("PG 1", "15B2", "Psg Umpan Semut", [1,1,0,0,0,1,1,1,1,1,1,0]),
    ("PG 1", "15B2", "Spray Batang", [0,0,0,0,0,1,0,0,1,1,1,0]),
    ("PG 2", "112B4", "Psg Umpan Semut", [0,0,0,0,0,1,1,1,1,1,1,0]),
    ("PG 2", "112B4", "Spray Batang", [0,0,0,0,0,0,0,1,1,1,1,0]),
    ("PG 1", "90A2", "Psg Umpan Semut", [0,0,0,0,1,1,1,1,1,1,1,0]),
    ("PG 1", "90A2", "Spray Batang", [0,0,0,0,0,0,0,0,0,1,1,0]),
    ("PG 2", "113B", "Psg Umpan Semut", [0,0,0,0,0,0,1,1,1,1,1,0]),
    ("PG 2", "113B", "Spray Batang", [0,0,0,0,0,0,0,0,1,1,1,0]),
]


def seed_sap_and_news() -> None:
    db = get_db()
    sap_count = db.execute("SELECT COUNT(*) FROM sap_mitigasi").fetchone()[0]
    if sap_count == 0:
        rows = []
        for pg, lokasi, akt, months in SAP_MITIGASI_ROWS:
            jml = sum(months)
            pct = round((jml / 12.0) * 100.0, 1)
            rows.append((pg, lokasi, akt, *months, jml, pct))
        db.executemany(
            """
            INSERT OR IGNORE INTO sap_mitigasi
            (pg, lokasi, aktivitas, m1, m2, m3, m4, m5, m6, m7, m8, m9, m10, m11, m12, jumlah, pct)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rows,
        )
        db.commit()

    news_count = db.execute("SELECT COUNT(*) FROM field_news").fetchone()[0]
    if news_count == 0:
        now = utc_now_iso()
        db.execute(
            """
            INSERT INTO field_news
            (title, category, pg, location_code, severity, summary, content, image_path, author_name, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                "Temuan Koloni Mealybug & Aktivitas Semut Vektor di Packing House / Lapangan",
                "Temuan PH",
                "PG 1",
                "033D-A3",
                "Perhatian",
                "Monitoring drone pagi dan inspeksi PH menemukan peningkatan koloni mealybug pada tandan buah umur 10 MG yang berasosiasi dengan jalur semut.",
                "Tim IKT bersama QC lapangan melakukan verifikasi langsung pada blok terkait. Diperlukan penguatan pemasangan umpan semut secara rutin setiap bulan dan spray batang pisang untuk memutus jalur transportasi mealybug.",
                "/public/img/plantation-1.jpg",
                "Admin Sistem EWS IKT",
                now,
                now,
            ),
        )
        db.commit()
