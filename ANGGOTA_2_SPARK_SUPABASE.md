# Anggota 2: Spark dan Supabase (branch: spark-warehouse)
Baca KONTRAK.md. Kerjakan di Colab: `02_spark_load.ipynb`.
Mulai dengan data/sample_raw_events.csv (upload ke Colab), tanpa menunggu Anggota 1.
Jalankan schema.sql di Supabase SQL Editor. Simpan URI **Session pooler** di Colab Secrets: SUPABASE_DB_URL.

## Cell 1: baca dan bersihkan
```python
!pip install -q psycopg2-binary
import time, uuid, json, pandas as pd, psycopg2
from datetime import datetime
from psycopg2.extras import execute_values
from google.colab import userdata
from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import *

t0 = time.time()
FILE = "sample_raw_events.csv"   # ganti: raw_events.csv
params = {"starttime":"2026-12-01T00:00:00Z","endtime":"2026-12-13T00:00:00Z"}  # samakan dengan window.json

spark = SparkSession.builder.config("spark.sql.session.timeZone","UTC").getOrCreate()
types = dict(event_id=StringType(), time_ms=LongType(), magnitude=DoubleType(), place=StringType(),
    longitude=DoubleType(), latitude=DoubleType(), depth_km=DoubleType(), tsunami=IntegerType(),
    alert=StringType(), significance=IntegerType(), event_type=StringType())
cast = {LongType:int, IntegerType:int, DoubleType:float, StringType:str}
pdf = pd.read_csv(FILE, dtype={"event_id":str})
rows = [{k: None if pd.isna(r[k]) else cast[type(t)](r[k]) for k,t in types.items()}
        for r in pdf.to_dict("records")]
raw_df = spark.createDataFrame(rows, StructType([StructField(k,t) for k,t in types.items()])).dropDuplicates(["event_id"])
raw_df.printSchema()

ms = lambda s: int(datetime.fromisoformat(s.replace("Z","+00:00")).timestamp()*1000)
c = F.col
rule = lambda cond, name: F.when(cond, F.lit(name))
checked = raw_df.withColumn("rejection_reason", F.concat_ws(", ",
    rule(c("event_id").isNull() | (c("event_id")==""), "id_kosong"),
    rule(c("time_ms").isNull() | (c("time_ms")<ms(params["starttime"])) | (c("time_ms")>=ms(params["endtime"])), "di_luar_window"),
    rule(c("latitude").isNull() | ~c("latitude").between(-90,90), "latitude_invalid"),
    rule(c("longitude").isNull() | ~c("longitude").between(-180,180), "longitude_invalid"),
    rule(c("magnitude").isNull() | (c("magnitude")<0), "magnitude_invalid"),
    rule(c("depth_km").isNull() | (c("depth_km")<0), "depth_invalid")))
clean_df = checked.filter(c("rejection_reason")=="").drop("rejection_reason")
bad_df = checked.filter(c("rejection_reason")!="")
print(raw_df.count(), clean_df.count(), bad_df.count())
bad_df.select(F.explode(F.split("rejection_reason",", ")).alias("alasan")).groupBy("alasan").count().show()

df = (clean_df.withColumn("t", F.timestamp_millis("time_ms"))
  .withColumn("event_date", F.to_date("t")).withColumn("event_hour", F.hour("t"))
  .withColumn("day_of_week", F.date_format("t","EEEE"))
  .withColumn("magnitude_category", F.when(c("magnitude")<4,"Minor").when(c("magnitude")<5,"Light").when(c("magnitude")<6,"Moderate").otherwise("Strong"))
  .withColumn("depth_category", F.when(c("depth_km")<70,"Shallow").when(c("depth_km")<=300,"Intermediate").otherwise("Deep"))
  .withColumn("region", F.coalesce(F.trim(F.element_at(F.split("place",","),-1)), F.lit("Unknown"))))
```

## Cell 2: load (jalankan HANYA setelah FILE = raw_events.csv untuk data asli)
Untuk latihan dengan data dummy, pakai project Supabase terpisah atau hapus isinya sesudahnya (`truncate`).
```python
run_id = str(uuid.uuid4())
cols = "event_id time_ms event_date event_hour day_of_week magnitude magnitude_category depth_km depth_category latitude longitude place region tsunami alert significance event_type".split()
data = [tuple(r) for r in df.select(cols).collect()]
dbc = ["event_time_utc" if x=="time_ms" else x for x in cols]
sql = f"insert into fact_events ({','.join(dbc)}) values %s on conflict (event_id) do update set " + ",".join(f"{x}=excluded.{x}" for x in dbc[1:])
tpl = "(%s,to_timestamp(%s/1000.0)," + ",".join(["%s"]*15) + ")"
def audit(cur, status):
    cur.execute("insert into pipeline_runs values (%s,%s,%s,%s,%s,%s,%s,%s)",
      (run_id, params["starttime"], params["endtime"], raw_df.count(), clean_df.count(), bad_df.count(), time.time()-t0, status))
conn = psycopg2.connect(userdata.get("SUPABASE_DB_URL"))
try:
    with conn, conn.cursor() as cur:
        execute_values(cur, sql, data, template=tpl, page_size=500)
        for table, key in {"summary_magnitude":"magnitude_category","summary_depth":"depth_category",
                           "summary_hourly":"event_date, event_hour","summary_region":"region"}.items():
            cur.execute(f"delete from {table}")
            cur.execute(f"insert into {table} select {key}, count(*) from fact_events group by {key}")
        audit(cur, "SUCCESS")
except Exception:
    with conn, conn.cursor() as cur: audit(cur, "FAILED")
    raise
finally:
    conn.close()
```

## Selesai jika
- [ ] Load dijalankan 2x: count(*) = count(distinct event_id), 2 baris audit
- [ ] Screenshot printSchema, tabel karantina, Table Editor
- [ ] Analisis skalabilitas
