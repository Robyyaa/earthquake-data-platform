# Earthquake Data Platform

Pipeline data gempa berbasis time window UTC: ingestion REST API (USGS), quality gate PySpark, warehouse Supabase PostgreSQL, dan dashboard Streamlit.

## Struktur

| Lokasi | Isi |
|---|---|
| `etl_pipeline.ipynb` | Notebook ETL gabungan: ingestion, PySpark, load ke Supabase, verifikasi |
| `window.json` | Window yang dipakai run terakhir (ditulis oleh notebook) |
| `sql/schema.sql` | Skema tabel Supabase (satu-satunya file skema) |
| `app.py` | Dashboard Streamlit |
| `data/` | Data contoh dummy (`sample_*.csv`) |
| `scripts/make_sample.py` | Pembuat data dummy |

## Secret

| Tempat | Nama secret | Isi |
|---|---|---|
| Colab (menu kunci) | `SUPABASE_PASSWORD` | Password database Supabase, Notebook access aktif |
| Streamlit (Settings → Secrets) | `DB_URL` | URI Session pooler lengkap |

Password yang mengandung `@`, `&`, atau `#` harus di-encode di `DB_URL`, atau pilih password yang hanya berisi huruf dan angka.

## Menjalankan

Pipeline: buka `etl_pipeline.ipynb` di Colab, jalankan dari atas ke bawah.

Dashboard:

```
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Tanpa `DB_URL`, dashboard memakai data dummy dan menampilkan peringatan. Kalau `DB_URL` sudah diisi tetapi koneksi gagal, dashboard menampilkan error, bukan data dummy.
