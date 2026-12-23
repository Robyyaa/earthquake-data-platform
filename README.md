# Earthquake Data Platform

Pipeline data gempa berbasis time window UTC: ingestion REST API (USGS), quality gate PySpark, warehouse Supabase PostgreSQL, dan dashboard Streamlit.

## Struktur

| Lokasi | Isi |
|---|---|
| `app.py` | Dashboard Streamlit |
| `data/` | Data mentah dan contoh (`sample_*.csv` adalah data dummy) |
| `sql/schema.sql` | Skema tabel Supabase |
| `scripts/make_sample.py` | Pembuat data dummy |

## Menjalankan dashboard

```
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Tanpa `DB_URL` di Streamlit Secrets, dashboard memakai data dummy.
