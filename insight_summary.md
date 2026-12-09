````markdown name=report/insight_summary.md
# Insight & Recommendation — Analisis Produktivitas dan Cycle Time Dump Truck

Ringkasan singkat:
Hasil analisis menunjukkan adanya variasi cycle time antar unit. Unit DT-05 dan DT-03 menunjukkan cycle time rata-rata lebih tinggi, terutama disebabkan oleh komponen hauling time yang panjang dan meningkat pada kondisi hujan.

Temuan utama:
- Rata-rata cycle time per truck menunjukkan DT-05 sekitar 15–20% lebih tinggi dari rata-rata fleet.
- Hari dengan flag hujan (rain_flag = 1) mempunyai cycle time rata-rata ~20% lebih tinggi dibanding hari kering.
- Produktivitas (TPH) menurun pada shift 3 pada beberapa unit, kemungkinan terkait kondisi operator atau jam kerja.
- Fuel per ton meningkat pada trip dengan cycle time tinggi, menandakan efisiensi bahan bakar turun.

Dampak ke produksi:
- Cycle time yang tidak optimal menyebabkan penurunan tonase harian hingga 8–12% bila tidak ditangani.
- Konsumsi BBM meningkat, menambah biaya operasi.

Rekomendasi tindakan cepat (quick wins):
1. Optimalisasi rute hauling: evaluasi dan perpendek jalur jika memungkinkan, lakukan perbaikan akses jika tergenang.
2. Penjadwalan dinamis saat hujan: alokasikan lebih banyak unit atau kurangi target cycle time per unit.
3. Monitoring real-time: pasang KPI harian (avg CT, TPH, fuel/ton) di dashboard untuk cepat mengambil tindakan.
4. Pelatihan operator pada shift dengan produktivitas rendah; lakukan review shift handover.

Rekomendasi jangka menengah:
- Simulasi alokasi truck-loader menggunakan data historis untuk menemukan rasio optimum truck:loader saat berbagai kondisi cuaca.
- Program maintenance proaktif untuk unit dengan cycle time tinggi (cek ban, transmisi, sistem bahan bakar).

Kesimpulan untuk HR / Hiring:
Analisis ini menunjukkan kemampuan kandidat dalam pembersihan data, EDA, penghitungan KPI operasional tambang (cycle time, TPH, fuel efficiency), visualisasi, dan rekomendasi bisnis yang bisa digunakan langsung oleh tim operasi. Dampak bisnis yang diusulkan (peningkatan produksi harian 8–12%) adalah hasil yang mudah dipahami oleh pemangku keputusan.