import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Dashboard Cuaca BMKG", layout="wide")

CSV = "dataset_cuaca_bmkg_seluruh_wilayah_indonesia.csv"


@st.cache_data
def load_data():
    df = pd.read_csv(CSV)
    df = df.drop(columns=["jarak_pandang"])  # kosong 100%
    df["waktu_lokal"] = pd.to_datetime(df["waktu_lokal"])
    df["tanggal"] = df["waktu_lokal"].dt.date.astype(str)
    df["cuaca"] = df["cuaca"].replace({"Hujan Lebat": "Hujan Sedang"})  # hanya 1 baris
    return df


df = load_data()

# ---------------- SIDEBAR: FILTER ----------------
st.sidebar.header("Filter")
prov = st.sidebar.multiselect("Provinsi", sorted(df["provinsi"].unique()))
tgl = st.sidebar.multiselect("Tanggal", sorted(df["tanggal"].unique()))
cuaca = st.sidebar.multiselect("Jenis cuaca", sorted(df["cuaca"].unique()))

d = df.copy()
if prov:
    d = d[d["provinsi"].isin(prov)]
if tgl:
    d = d[d["tanggal"].isin(tgl)]
if cuaca:
    d = d[d["cuaca"].isin(cuaca)]

st.title("Dashboard Prakiraan Cuaca Indonesia (BMKG)")
st.caption("Sumber data: BMKG | Periode: 7-9 Desember 2026 | Kosongkan filter untuk menampilkan semua data")

if d.empty:
    st.warning("Tidak ada data untuk filter yang dipilih.")
    st.stop()

# ---------------- KARTU RINGKASAN ----------------
k1, k2, k3, k4 = st.columns(4)
k1.metric("Rata-rata suhu (°C)", f"{d['suhu_c'].mean():.1f}")
k2.metric("Rata-rata kelembapan (%)", f"{d['kelembapan_persen'].mean():.1f}")
k3.metric("Rata-rata angin (km/j)", f"{d['kec_angin_kmj'].mean():.1f}")
k4.metric("Jumlah lokasi (desa)", f"{d['kode_adm4'].nunique():,}")

st.divider()

# ---------------- PIE & BAR (DRILL-DOWN) ----------------
c1, c2 = st.columns(2)

with c1:
    st.subheader("Proporsi jenis cuaca")
    fig = px.pie(d, names="cuaca", hole=0.3)
    st.plotly_chart(fig, width="stretch")
    st.markdown("**Rincian per provinsi**")
    pilih_cuaca = st.selectbox("Pilih jenis cuaca", sorted(d["cuaca"].unique()))
    sub = d[d["cuaca"] == pilih_cuaca]
    fig = px.pie(sub, names="provinsi", title=f"Sebaran provinsi untuk cuaca: {pilih_cuaca}")
    st.plotly_chart(fig, width="stretch")

with c2:
    st.subheader("Rata-rata suhu per provinsi")
    bar = d.groupby("provinsi", as_index=False)["suhu_c"].mean().sort_values("suhu_c", ascending=False)
    fig = px.bar(bar, x="provinsi", y="suhu_c", labels={"suhu_c": "Suhu rata-rata (°C)"})
    st.plotly_chart(fig, width="stretch")
    st.markdown("**Rincian per kota/kabupaten**")
    pilih_prov = st.selectbox("Pilih provinsi", sorted(d["provinsi"].unique()))
    sub = d[d["provinsi"] == pilih_prov]
    bar2 = sub.groupby("kotkab", as_index=False)["suhu_c"].mean().sort_values("suhu_c", ascending=False)
    fig = px.bar(bar2, x="kotkab", y="suhu_c", title=f"Suhu rata-rata kota/kabupaten di {pilih_prov}",
                 labels={"suhu_c": "Suhu rata-rata (°C)"})
    st.plotly_chart(fig, width="stretch")

st.divider()

# ---------------- BOXPLOT ----------------
st.subheader("Sebaran suhu per provinsi (boxplot)")
fig = px.box(d, x="provinsi", y="suhu_c", labels={"suhu_c": "Suhu (°C)"})
st.plotly_chart(fig, width="stretch")

# ---------------- LINE & ARAH ANGIN ----------------
c3, c4 = st.columns(2)
with c3:
    st.subheader("Tren suhu rata-rata per waktu")
    tren = d.groupby("waktu_lokal", as_index=False)["suhu_c"].mean()
    fig = px.line(tren, x="waktu_lokal", y="suhu_c", labels={"suhu_c": "Suhu rata-rata (°C)"})
    st.plotly_chart(fig, width="stretch")
with c4:
    st.subheader("Arah angin")
    angin = d["arah_angin"].value_counts().reset_index()
    angin.columns = ["arah_angin", "jumlah"]
    fig = px.bar(angin, x="arah_angin", y="jumlah")
    st.plotly_chart(fig, width="stretch")

st.divider()

# ---------------- PETA ----------------
st.subheader("Peta sebaran lokasi")
lokasi = d.groupby("kode_adm4").agg(
    desa=("desa", "first"), kotkab=("kotkab", "first"), provinsi=("provinsi", "first"),
    lat=("lat", "first"), lon=("lon", "first"),
    suhu=("suhu_c", "mean"), cuaca=("cuaca", lambda s: s.mode().iloc[0]),
).reset_index()
warna = st.radio("Warna titik berdasarkan", ["suhu", "cuaca"], horizontal=True)
fig = px.scatter_map(
    lokasi, lat="lat", lon="lon", color=warna,
    hover_name="desa", hover_data=["kotkab", "provinsi", "suhu", "cuaca"],
    zoom=3.5, height=550, map_style="open-street-map",
)
st.plotly_chart(fig, width="stretch")

st.divider()

# ---------------- TABULASI ----------------
st.subheader("Tabulasi: statistik deskriptif")
vars_ = {"suhu_c": "Suhu (°C)", "kelembapan_persen": "Kelembapan (%)", "kec_angin_kmj": "Kecepatan angin (km/j)"}
rows = []
for col, nama in vars_.items():
    s = d[col]
    rows.append({
        "Variabel": nama, "N": s.count(), "Mean": s.mean(), "Median": s.median(),
        "Modus": s.mode().iloc[0], "Min": s.min(), "Q1": s.quantile(0.25),
        "Q3": s.quantile(0.75), "Max": s.max(), "Std": s.std(),
    })
st.dataframe(pd.DataFrame(rows).round(2), width="stretch", hide_index=True)

t1, t2 = st.columns(2)
with t1:
    st.markdown("**Tabel frekuensi jenis cuaca**")
    frek = d["cuaca"].value_counts().reset_index()
    frek.columns = ["Cuaca", "Frekuensi"]
    frek["Persen (%)"] = (frek["Frekuensi"] / frek["Frekuensi"].sum() * 100).round(2)
    st.dataframe(frek, width="stretch", hide_index=True)
with t2:
    st.markdown("**Rata-rata per provinsi**")
    prov_tab = d.groupby("provinsi").agg(
        Suhu=("suhu_c", "mean"), Kelembapan=("kelembapan_persen", "mean"), Angin=("kec_angin_kmj", "mean"),
    ).round(2).reset_index()
    st.dataframe(prov_tab, width="stretch", hide_index=True)