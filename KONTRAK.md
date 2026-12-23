# Kontrak bersama (jangan diubah sepihak)
Repo: https://github.com/indrwjyn/earthquake-data-platform

## Window
`starttime=2026-12-01T00:00:00Z`, `endtime=2026-12-13T00:00:00Z` (awal inklusif, akhir eksklusif)

## Data mentah: data/raw_events.csv (Anggota 1 -> 2)
event_id, time_ms, magnitude, place, longitude, latitude, depth_km, tsunami, alert, significance, event_type

## data/window.json
{"starttime": "...", "endtime": "..."}

## Tabel fact_events (Anggota 2 -> 3)
event_id, event_time_utc, event_date, event_hour, day_of_week, magnitude, magnitude_category,
depth_km, depth_category, latitude, longitude, place, region, tsunami, alert, significance, event_type

- magnitude_category: Minor (<4), Light (4-<5), Moderate (5-<6), Strong (>=6)
- depth_category: Shallow (<70), Intermediate (70-300), Deep (>300)
- Tabel audit: pipeline_runs

## Aturan Git
- Commit dari akun GitHub masing-masing, di branch sendiri: ingestion, spark-warehouse, dashboard. Lalu Pull Request ke main.
- Jangan commit password, connection string, atau secrets.toml.
- data/sample_*.csv adalah DATA DUMMY. Jangan dipakai sebagai bukti atau temuan di laporan.
