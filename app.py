import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Atmosfer Indonesia | Dashboard Cuaca BMKG",
    layout="wide",
    initial_sidebar_state="collapsed",
)

CSV = "dataset_cuaca_bmkg_seluruh_wilayah_indonesia.csv"
PALET = ["#1565C0", "#F57C00", "#2E7D32", "#8E24AA", "#C62828",
         "#00838F", "#F9A825", "#5D4037", "#546E7A"]
px.defaults.template = "plotly_white"
px.defaults.color_discrete_sequence = PALET

# ---------------- GAYA (CSS) ----------------
st.markdown(
    """
<style>
#MainMenu, footer {visibility: hidden;}
header[data-testid="stHeader"] {background: transparent;}
.stApp {background: #F4F7FB;}
.block-container {padding-top: 1.4rem; max-width: 1500px;}
.hero {
    background: linear-gradient(110deg, #0B3C8C 0%, #1565C0 55%, #29A5E8 100%);
    border-radius: 14px; padding: 26px 32px; margin-bottom: 18px;
    border-bottom: 5px solid #F9A825;
}
.hero h1 {font-size: 2.1rem; margin: 0; color: #fff; letter-spacing: .5px;}
.hero p {margin: 6px 0 0; color: #E3F0FF; font-size: .98rem;}
.kpi {
    background: #FFFFFF; border: 1px solid #D5DFEC; border-left: 5px solid var(--accent);
    border-radius: 10px; padding: 14px 18px; box-shadow: 0 1px 3px rgba(11,60,140,.08);
}
.kpi span {display: block; font-size: .75rem; color: #5B6B82;
           text-transform: uppercase; letter-spacing: .08em;}
.kpi b {font-size: 1.9rem; color: #0B2A55;}
.kpi small {color: #5B6B82; margin-left: 6px;}
.panel-title {font-size: 1.05rem; font-weight: 700; color: #0B3C8C; margin-bottom: 4px;}
.stTabs [data-baseweb="tab"] {font-weight: 600;}
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_data
def load_data():
    df = pd.read_csv(CSV)
    df = df.drop(columns=["jarak_pandang"])  # kosong 100%
    df["waktu_lokal"] = pd.to_datetime(df["waktu_lokal"])
    df["tanggal"] = df["waktu_lokal"].dt.date.astype(str)
    df["cuaca"] = df["cuaca"].replace({"Hujan Lebat": "Hujan Sedang"})  # hanya 1 baris
    return df


def tampil(fig, tinggi=380):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=55, b=10), height=tinggi,
    )
    st.plotly_chart(fig, width="stretch")


def pie_ringkas(seri, judul, top=8):
    """Pie chart ringkas: tampilkan 'top' kategori terbesar, sisanya digabung jadi 'Lainnya'.
    Jumlah irisan maksimal top + 1 (selalu di bawah 10 selama top <= 8)."""
    vc = seri.value_counts()
    if len(vc) > top + 1:
        sisa = vc.iloc[top:].sum()
        vc = pd.concat([vc.iloc[:top], pd.Series({"Lainnya": sisa})])
    data = vc.reset_index()
    data.columns = ["kategori", "jumlah"]
    fig = px.pie(data, names="kategori", values="jumlah", hole=0.45, title=judul)
    fig.update_traces(textposition="inside", textinfo="percent")
    fig.update_layout(uniformtext_minsize=10, uniformtext_mode="hide")  # sembunyikan label yang tidak muat
    return fig


def kartu(label, nilai, satuan, warna):
    return (f'<div class="kpi" style="--accent:{warna}"><span>{label}</span>'
            f'<b>{nilai}</b><small>{satuan}</small></div>')


df = load_data()

# ---------------- HERO ----------------
st.markdown(
    """
<div class="hero">
  <h1>Atmosfer Indonesia</h1>
  <p>Pemantau prakiraan cuaca BMKG per desa/kelurahan &bull; 7 - 9 Desember 2026 &bull; interval 3 jam</p>
</div>
""",
    unsafe_allow_html=True,
)

# ---------------- LAYOUT: konten di atas, filter di bawah ----------------
# Ganti POSISI_FILTER menjadi "kanan" kalau ingin filter di sisi kanan.
POSISI_FILTER = "bawah"

if POSISI_FILTER == "kanan":
    utama, panel = st.columns([3.7, 1.1], gap="large")
else:
    utama = st.container()
    panel = st.container()

# ---------------- PANEL FILTER ----------------
with panel:
    with st.container(border=True):
        st.markdown('<div class="panel-title">Panel filter (berlaku untuk semua grafik di atas)</div>',
                    unsafe_allow_html=True)
        if POSISI_FILTER == "kanan":
            prov = st.multiselect("Provinsi", sorted(df["provinsi"].unique()))
            tgl = st.multiselect("Tanggal", sorted(df["tanggal"].unique()))
            cuaca = st.multiselect("Jenis cuaca", sorted(df["cuaca"].unique()))
        else:
            f1, f2, f3 = st.columns(3)
            prov = f1.multiselect("Provinsi", sorted(df["provinsi"].unique()))
            tgl = f2.multiselect("Tanggal", sorted(df["tanggal"].unique()))
            cuaca = f3.multiselect("Jenis cuaca", sorted(df["cuaca"].unique()))
        st.caption("Kosongkan filter untuk menampilkan semua data. Sumber data: BMKG.")

d = df.copy()
if prov:
    d = d[d["provinsi"].isin(prov)]
if tgl:
    d = d[d["tanggal"].isin(tgl)]
if cuaca:
    d = d[d["cuaca"].isin(cuaca)]

with panel:
    with st.container(border=True):
        st.markdown('<div class="panel-title">Data terpilih</div>', unsafe_allow_html=True)
        if POSISI_FILTER == "kanan":
            st.metric("Baris data", f"{len(d):,}")
            st.metric("Provinsi", d["provinsi"].nunique())
            st.metric("Kota/kabupaten", d["kotkab"].nunique())
        else:
            m1, m2, m3 = st.columns(3)
            m1.metric("Baris data", f"{len(d):,}")
            m2.metric("Provinsi", d["provinsi"].nunique())
            m3.metric("Kota/kabupaten", d["kotkab"].nunique())
        if not d.empty:
            st.download_button(
                "Unduh data terfilter (CSV)",
                d.drop(columns=["tanggal"]).to_csv(index=False).encode("utf-8"),
                file_name="cuaca_terfilter.csv", mime="text/csv", width="stretch",
            )

# ---------------- KONTEN UTAMA ----------------
with utama:
    if d.empty:
        st.warning("Tidak ada data untuk filter yang dipilih. Ubah filter di panel bawah.")
        st.stop()

    k = st.columns(4)
    k[0].markdown(kartu("Suhu rata-rata", f"{d['suhu_c'].mean():.1f}", "°C", "#F59E0B"), unsafe_allow_html=True)
    k[1].markdown(kartu("Kelembapan", f"{d['kelembapan_persen'].mean():.1f}", "%", "#1565C0"), unsafe_allow_html=True)
    k[2].markdown(kartu("Angin rata-rata", f"{d['kec_angin_kmj'].mean():.1f}", "km/j", "#8E24AA"), unsafe_allow_html=True)
    k[3].markdown(kartu("Lokasi (desa)", f"{d['kode_adm4'].nunique():,}", "titik", "#2E7D32"), unsafe_allow_html=True)
    st.write("")

    t1, t2, t3, t4 = st.tabs(["Kondisi cuaca", "Suhu & angin", "Peta sebaran", "Tabulasi statistik"])

    # ----- TAB 1: CUACA -----
    with t1:
        c1, c2 = st.columns(2)
        with c1:
            tampil(pie_ringkas(d["cuaca"], "Grafik 1 - Pie Chart (Diagram Lingkaran): Proporsi Jenis Cuaca"))
            st.caption("Cara baca: tiap irisan = satu jenis cuaca; makin besar irisan, makin sering cuaca itu muncul.")
        with c2:
            pilih_cuaca = st.selectbox("Rincian Grafik 2: pilih jenis cuaca", sorted(d["cuaca"].unique()))
            n_prov = st.slider("Jumlah provinsi teratas yang ditampilkan", 3, 8, 5)
            sub = d[d["cuaca"] == pilih_cuaca]
            tampil(pie_ringkas(sub["provinsi"],
                               f"Grafik 2 - Pie Chart (Diagram Lingkaran): {n_prov} Provinsi Teratas untuk Cuaca {pilih_cuaca}", top=n_prov), 340)
            st.caption("Cara baca: rincian Grafik 1; irisan = provinsi dengan cuaca terpilih terbanyak, sisanya digabung 'Lainnya'.")
        # Grafik 3: line graph dengan beberapa garis (modul 7.1.3), 4 cuaca terbanyak + "Lainnya"
        top4 = d["cuaca"].value_counts().head(4).index
        grup = d.assign(kelompok=d["cuaca"].where(d["cuaca"].isin(top4), "Lainnya"),
                        jam=d["waktu_lokal"].dt.hour)
        tren = grup.groupby(["jam", "kelompok"]).size().reset_index(name="jumlah")
        tren["persen"] = tren["jumlah"] / tren.groupby("jam")["jumlah"].transform("sum") * 100
        fig = px.line(tren, x="jam", y="persen", color="kelompok", markers=True,
                      title="Grafik 3 - Line Chart Multi-Garis (Grafik Garis): Persentase Jenis Cuaca per Jam Lokal",
                      labels={"jam": "Jam lokal (0-23)", "persen": "Persentase data (%)", "kelompok": "Jenis cuaca"})
        fig.update_xaxes(dtick=2)
        tampil(fig, 360)
        st.caption("Cara baca: tiap garis = satu jenis cuaca; sumbu X jam lokal, sumbu Y persentase data pada jam itu "
                   "(gabungan 7 sampai 9 Desember), jadi tidak terpengaruh perbedaan jumlah data per jam.")

    # ----- TAB 2: SUHU & ANGIN -----
    with t2:
        c1, c2 = st.columns(2)
        with c1:
            bar = d.groupby("provinsi", as_index=False)["suhu_c"].mean().sort_values("suhu_c", ascending=False)
            fig = px.bar(bar, x="provinsi", y="suhu_c", color="suhu_c", color_continuous_scale="Sunsetdark",
                         title="Grafik 4 - Bar Chart (Diagram Batang): Rata-rata Suhu per Provinsi",
                         labels={"suhu_c": "Suhu (°C)", "provinsi": "Provinsi"})
            fig.update_coloraxes(showscale=False)
            tampil(fig)
            st.caption("Cara baca: tiap batang = satu provinsi; makin tinggi batang, makin panas rata-ratanya.")
        with c2:
            pilih_prov = st.selectbox("Rincian Grafik 5: pilih provinsi", sorted(d["provinsi"].unique()))
            sub = d[d["provinsi"] == pilih_prov]
            bar2 = sub.groupby("kotkab", as_index=False)["suhu_c"].mean().sort_values("suhu_c", ascending=False)
            fig = px.bar(bar2, x="kotkab", y="suhu_c",
                         title=f"Grafik 5 - Bar Chart (Diagram Batang): Suhu Rata-rata Kota/Kabupaten di {pilih_prov}",
                         labels={"suhu_c": "Suhu (°C)", "kotkab": "Kota/Kabupaten"})
            tampil(fig, 340)
            st.caption("Cara baca: rincian Grafik 4; tiap batang = satu kota/kabupaten di provinsi yang dipilih.")

        urut = d.groupby("provinsi")["suhu_c"].median().sort_values().index.tolist()
        fig = px.box(d, x="provinsi", y="suhu_c", category_orders={"provinsi": urut},
                     title="Grafik 6 - Boxplot (Diagram Kotak-Garis): Sebaran Suhu per Provinsi (urut median)",
                     labels={"suhu_c": "Suhu (°C)", "provinsi": "Provinsi"})
        tampil(fig, 400)
        st.caption("Cara baca: garis tengah kotak = median; kotak = Q1 sampai Q3 (50% data tengah); kumis = rentang wajar; titik = nilai ekstrem.")

        c3, c4 = st.columns(2)
        with c3:
            tren = d.groupby("waktu_lokal", as_index=False)["suhu_c"].mean()
            fig = px.line(tren, x="waktu_lokal", y="suhu_c", title="Grafik 7 - Line Chart (Grafik Garis): Tren Suhu Rata-rata per Waktu",
                          labels={"suhu_c": "Suhu (°C)", "waktu_lokal": "Waktu"})
            tampil(fig, 340)
            st.caption("Cara baca: sumbu X waktu, sumbu Y rata-rata suhu; naik turunnya garis = siklus siang-malam.")
        with c4:
            arah = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
            angin = d["arah_angin"].value_counts().reindex(arah, fill_value=0).reset_index()
            angin.columns = ["arah_angin", "jumlah"]
            fig = px.bar_polar(angin, r="jumlah", theta="arah_angin", color="jumlah",
                               color_continuous_scale="Blues", title="Grafik 8 - Wind Rose (Mawar Angin): Arah Angin")
            fig.update_coloraxes(showscale=False)
            tampil(fig, 340)
            st.caption("Cara baca: tiap batang menunjuk satu arah mata angin; makin panjang, makin sering angin dari arah itu.")

    # ----- TAB 3: PETA -----
    with t3:
        st.markdown("**Peta 1 - Scatter Map (Peta Sebaran Titik): Lokasi Prakiraan Cuaca**")
        st.caption("Cara baca: satu titik = satu desa/kelurahan; arahkan kursor ke titik untuk melihat detailnya.")
        lokasi = d.groupby("kode_adm4").agg(
            desa=("desa", "first"), kotkab=("kotkab", "first"), provinsi=("provinsi", "first"),
            lat=("lat", "first"), lon=("lon", "first"),
            suhu=("suhu_c", "mean"), cuaca=("cuaca", lambda s: s.mode().iloc[0]),
        ).reset_index()
        lokasi["suhu"] = lokasi["suhu"].round(1)
        warna = st.radio("Warna titik berdasarkan", ["suhu", "cuaca"], horizontal=True)
        if warna == "suhu":
            fig = px.scatter_map(lokasi, lat="lat", lon="lon", color="suhu", color_continuous_scale="Turbo",
                                 hover_name="desa", hover_data=["kotkab", "provinsi", "cuaca"],
                                 zoom=3.6, height=600, map_style="carto-positron")
        else:
            fig = px.scatter_map(lokasi, lat="lat", lon="lon", color="cuaca",
                                 hover_name="desa", hover_data=["kotkab", "provinsi", "suhu"],
                                 zoom=3.6, height=600, map_style="carto-positron")
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", margin=dict(l=0, r=0, t=0, b=0))
        st.plotly_chart(fig, width="stretch")

    # ----- TAB 4: TABULASI -----
    with t4:
        st.markdown("**Tabel 1 - Statistik Deskriptif (mean, median, modus, min, Q1, Q3, max, std)**")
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

        a, b = st.columns(2)
        with a:
            st.markdown("**Tabel 2 - Tabel Frekuensi Jenis Cuaca**")
            frek = d["cuaca"].value_counts().reset_index()
            frek.columns = ["Cuaca", "Frekuensi"]
            frek["Persen (%)"] = (frek["Frekuensi"] / frek["Frekuensi"].sum() * 100).round(2)
            st.dataframe(frek, width="stretch", hide_index=True)
        with b:
            st.markdown("**Tabel 3 - Tabel Rata-rata Suhu, Kelembapan, Angin per Provinsi**")
            prov_tab = d.groupby("provinsi").agg(
                Suhu=("suhu_c", "mean"), Kelembapan=("kelembapan_persen", "mean"), Angin=("kec_angin_kmj", "mean"),
            ).round(2).reset_index()
            st.dataframe(prov_tab, width="stretch", hide_index=True)

        st.markdown("**Tabel 4 - Statistik Deskriptif Variabel Kategorik (setara describe(include='object') di modul 7.3)**")
        kat = {"provinsi": "Provinsi", "kotkab": "Kota/Kabupaten", "kecamatan": "Kecamatan",
               "desa": "Desa/Kelurahan", "cuaca": "Jenis cuaca", "arah_angin": "Arah angin"}
        baris = []
        for col, nama in kat.items():
            vc = d[col].value_counts()
            baris.append({"Variabel": nama, "Count": int(d[col].count()), "Unique": int(d[col].nunique()),
                          "Top (paling sering)": vc.index[0], "Freq": int(vc.iloc[0])})
        st.dataframe(pd.DataFrame(baris), width="stretch", hide_index=True)
        st.caption("Cara baca: Count = jumlah data, Unique = jumlah kategori berbeda, Top = kategori paling sering, Freq = berapa kali Top muncul.")
