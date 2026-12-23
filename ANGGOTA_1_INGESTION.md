# Anggota 1: Ingestion (branch: ingestion)
Baca KONTRAK.md. Kerjakan di Colab: `01_ingestion.ipynb`.

```python
import requests, time, json, pandas as pd
from datetime import datetime, timedelta, timezone

URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"
start = datetime(2026,12,1,tzinfo=timezone.utc)
end = datetime(2026,12,13,tzinfo=timezone.utc)

def fetch(a, b, tries=4):
    p = {"format":"geojson", "starttime":a.isoformat(), "endtime":b.isoformat()}
    for i in range(tries):
        try:
            r = requests.get(URL, params=p, timeout=60)
            r.raise_for_status()
            return r.json()["features"]
        except requests.RequestException:
            if i == tries-1: raise
            time.sleep(2**i)

events, day = {}, start
while day < end:
    nxt = min(day+timedelta(days=1), end)
    found = fetch(day, nxt)
    print(day.date(), len(found))
    for f in found: events[f["id"]] = f
    day = nxt

rows = []
for f in events.values():
    p = f["properties"]; lon, lat, depth = f["geometry"]["coordinates"]
    rows.append(dict(event_id=f["id"], time_ms=p["time"], magnitude=p["mag"], place=p["place"],
        longitude=lon, latitude=lat, depth_km=depth, tsunami=p["tsunami"], alert=p["alert"],
        significance=p["sig"], event_type=p["type"]))
pd.DataFrame(rows).to_csv("raw_events.csv", index=False)
json.dump({"starttime":"2026-12-01T00:00:00Z","endtime":"2026-12-13T00:00:00Z"}, open("window.json","w"))
print("Total:", len(rows))
```

## Selesai jika
- [ ] raw_events.csv dan window.json ada di folder data/ repo
- [ ] Screenshot jumlah per hari dan total
- [ ] Uji batas window
- [ ] Draf diagram arsitektur
