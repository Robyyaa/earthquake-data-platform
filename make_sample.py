import random, pandas as pd
from datetime import datetime, timedelta, timezone
random.seed(1)
raw, fact = [], []
for i in range(200):
    t = datetime(2026,12,1,tzinfo=timezone.utc)+timedelta(minutes=random.randrange(12*1440))
    m = round(random.uniform(0.5,7),1); d = round(random.uniform(1,600),1)
    region = random.choice(["Indonesia","Japan","Alaska","Chile"])
    base = dict(event_id=f"dummy{i}", magnitude=m, place=f"10 km N of X, {region}",
        longitude=round(random.uniform(-180,180),3), latitude=round(random.uniform(-60,60),3),
        depth_km=d, tsunami=int(random.random()<.05), alert=random.choice(["","green","yellow"]),
        significance=int(m*80), event_type="earthquake")
    raw.append({**base, "time_ms": int(t.timestamp()*1000)})
    fact.append({**base, "event_time_utc": t.isoformat(), "event_date": t.date(), "event_hour": t.hour,
        "day_of_week": t.strftime("%A"), "region": region,
        "magnitude_category": "Minor" if m<4 else "Light" if m<5 else "Moderate" if m<6 else "Strong",
        "depth_category": "Shallow" if d<70 else "Intermediate" if d<=300 else "Deep"})
pd.DataFrame(raw).to_csv("data/sample_raw_events.csv", index=False)
pd.DataFrame(fact).to_csv("data/sample_fact_events.csv", index=False)
