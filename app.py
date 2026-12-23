import pandas as pd, plotly.express as px, streamlit as st

st.set_page_config(page_title="Earthquake Dashboard", layout="wide")

@st.cache_data(ttl=300)
def load():
    try:
        url = st.secrets["DB_URL"]
    except (KeyError, FileNotFoundError):
        return pd.read_csv("data/sample_fact_events.csv"), pd.DataFrame(), None, True
    import psycopg2
    conn = psycopg2.connect(url)
    def q(sql):
        with conn.cursor() as cur:
            cur.execute(sql)
            return pd.DataFrame(cur.fetchall(), columns=[d[0] for d in cur.description])
    out = q("select * from fact_events"), q("select * from pipeline_runs order by run_at desc"), None, False
    conn.close()
    return out

df, runs, _, dummy = load()
if dummy: st.warning("Memakai DATA DUMMY")
if df.empty: st.info("Belum ada data"); st.stop()
df["event_time_utc"] = pd.to_datetime(df["event_time_utc"], utc=True)
st.title("Earthquake Dashboard (UTC)")

s = st.sidebar
lo, hi = df.event_time_utc.min().date(), df.event_time_utc.max().date()
dates = s.date_input("Tanggal UTC", (lo, hi), lo, hi)
f = df.copy()
if len(dates) == 2:
    f = f[f.event_time_utc.dt.date.between(*dates)]
for col in ["region", "magnitude_category", "depth_category", "alert", "event_type", "tsunami"]:
    pick = s.multiselect(col, sorted(df[col].dropna().unique()))
    if pick: f = f[f[col].isin(pick)]
for col in ["magnitude", "depth_km"]:
    a, b = float(df[col].min()), float(df[col].max())
    if a < b:
        x, y = s.slider(col, a, b, (a, b))
        f = f[f[col].between(x, y)]

a, b, c = st.columns(3)
a.metric("Hasil filter", len(f)); b.metric("Total database", len(df))
c.metric("Magnitudo maks", "-" if f.empty else f.magnitude.max())
st.plotly_chart(px.line(f.groupby(f.event_time_utc.dt.date).size().rename("jumlah"), title="Tren harian"))
l, r = st.columns(2)
l.plotly_chart(px.histogram(f, x="magnitude"))
r.plotly_chart(px.histogram(f, x="depth_km"))
st.plotly_chart(px.bar(f.region.value_counts().head(10), title="Wilayah teratas"))
st.plotly_chart(px.scatter_geo(f, lat="latitude", lon="longitude", color="magnitude", hover_name="place"))
term = st.text_input("Cari lokasi")
st.dataframe(f[f.place.str.contains(term, case=False, na=False, regex=False)] if term else f)
st.subheader("Riwayat run"); st.dataframe(runs)
