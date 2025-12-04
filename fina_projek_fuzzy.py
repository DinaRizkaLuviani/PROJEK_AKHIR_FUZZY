import streamlit as st
import pandas as pd
import numpy as np

# ---------------------------------------------
# KONFIGURASI HALAMAN
# ---------------------------------------------
st.set_page_config(page_title="SPK Cloud Server - SAW & WP", layout="wide")

# ---------------------------------------------
# CSS CUSTOM TEMA #BF4767 + LAYOUT PUTIH
# ---------------------------------------------
st.markdown("""
<style>

/* ----------------------------------------
   SIDEBAR (kiri)
---------------------------------------- */
[data-testid="stSidebar"] {
    background-color: #BF4767 !important;
    color: white !important;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

/* Judul sidebar */
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: white !important;
}


/* ----------------------------------------
   AREA KONTEN UTAMA (KANAN)
---------------------------------------- */
html, body, [data-testid="stAppViewContainer"] {
    background-color: white !important;
    color: #333 !important;
}

/* Heading */
h1, h2, h3 {
    color: #BF4767 !important;
    font-weight: 800 !important;
}


/* ----------------------------------------
   CARD BOX
---------------------------------------- */
.card {
    padding: 25px;
    background: white;
    border-radius: 12px;
    border: 1.5px solid #eac7d1;
    box-shadow: 0px 2px 5px rgba(0,0,0,0.05);
    margin-bottom: 25px;
}


/* ----------------------------------------
   INPUT FORM
---------------------------------------- */
input[type="text"],
input[type="number"],
textarea,
select {
    background-color: #fafafa !important;
    color: #333 !important;
    border: 1px solid #d8a2b2 !important;
    border-radius: 6px !important;
}

label {
    color: #444 !important;
    font-weight: 600 !important;
}


/* ----------------------------------------
   BUTTON
---------------------------------------- */
.stButton>button {
    width: 100%;
    background-color: #BF4767 !important;
    color: white !important;
    border-radius: 8px;
    padding: 12px;
    font-size: 16px;
    border: none;
    font-weight: 600;
    transition: 0.2s ease;
}
.stButton>button:hover {
    background-color: #9d3854 !important;
    transform: scale(1.02);
}


/* ----------------------------------------
   TABEL HEADER
---------------------------------------- */
thead tr th {
    background-color: #BF4767 !important;
    color: white !important;
}

</style>
""", unsafe_allow_html=True)


# ---------------------------------------------
# KONVERSI KRITERIA
# ---------------------------------------------
def konversi_harga(x):
    if x > 8_000_000: return 5
    elif 4_000_000 <= x <= 8_000_000: return 4
    elif 2_000_000 <= x < 4_000_000: return 3
    elif 1_000_000 <= x < 2_000_000: return 2
    else: return 1

def konversi_performa(x):
    if x > 192: return 5
    elif 96 <= x <= 128: return 4
    elif 32 <= x <= 64: return 3
    elif 8 <= x <= 24: return 2
    else: return 1

def konversi_kapasitas(x):
    if x > 3840: return 5
    elif 1920 <= x <= 2560: return 4
    elif 480 <= x <= 1280: return 3
    elif 160 <= x <= 320: return 2
    else: return 1

def konversi_keamanan(x):
    if 86 <= x <= 100: return 5
    elif 76 <= x < 86: return 4
    elif 56 <= x < 76: return 3
    elif 36 <= x < 56: return 2
    else: return 1


# ---------------------------------------------
# BOBOT & JENIS KRITERIA
# ---------------------------------------------
bobot_asli = {"Harga":5, "Performa":5, "Kapasitas":4, "Keamanan":4}
jenis = {"Harga":"cost", "Performa":"benefit", "Kapasitas":"benefit", "Keamanan":"benefit"}


# ---------------------------------------------
# METODE SAW
# ---------------------------------------------
def hitung_saw(df_rating):
    kriteria = df_rating.columns
    X = df_rating.values.astype(float)
    total_bobot = sum(bobot_asli.values())
    W = np.array([bobot_asli[k]/total_bobot for k in kriteria], dtype=float)

    R = np.zeros_like(X, dtype=float)
    for j, k in enumerate(kriteria):
        if jenis[k] == "benefit":
            R[:, j] = X[:, j] / X[:, j].max()
        else:
            R[:, j] = X[:, j].min() / X[:, j]
    return R.dot(W)


# ---------------------------------------------
# METODE WP
# ---------------------------------------------
def hitung_wp(df_rating):
    kriteria = df_rating.columns
    X = df_rating.values.astype(float)
    total_bobot = sum(bobot_asli.values())
    W = np.array([bobot_asli[k]/total_bobot for k in kriteria], dtype=float)

    # cost → bobot negatif
    for i, k in enumerate(kriteria):
        if jenis[k] == "cost":
            W[i] *= -1

    S = np.prod(np.power(X, W), axis=1)
    return S / S.sum()


# ---------------------------------------------
# SIDEBAR INPUT
# ---------------------------------------------
st.sidebar.header("⚙️ Pengaturan Input")
n_alt = st.sidebar.number_input("Jumlah Alternatif", 1, 20, 3, step=1)

st.sidebar.subheader("Keterangan Input")
st.sidebar.write("• Harga → Rupiah")
st.sidebar.write("• Performa → GB")
st.sidebar.write("• Kapasitas → GB")
st.sidebar.write("• Keamanan → Persentase (%)")

# ---------------------------------------------
# TAMPILAN UTAMA
# ---------------------------------------------
st.markdown("<h1 style='text-align:center;'>🖥️ Sistem Pendukung Keputusan Pemilihan Cloud Server</h1>", unsafe_allow_html=True)
st.markdown("<h3 style='text-align:center;'>Metode: SAW & Weighted Product (WP)</h3><br>", unsafe_allow_html=True)

st.markdown("<div class='card'>", unsafe_allow_html=True)
st.subheader("📥 Input Nilai Alternatif")
st.markdown("</div>", unsafe_allow_html=True)

# Tabel input alternatif
cols_header = st.columns([1.5, 2, 2, 2, 2])
cols_header[0].write("**Alternatif**")
cols_header[1].write("**Harga (Rp)**")
cols_header[2].write("**Performa (GB)**")
cols_header[3].write("**Kapasitas (GB)**")
cols_header[4].write("**Keamanan (%)**")

alternatif = []

for i in range(n_alt):
    cols = st.columns([1.5, 2, 2, 2, 2])

    nama = cols[0].text_input(f"Nama{i}", value=f"A{i+1}")
    harga = cols[1].number_input(f"Harga {i}", min_value=0, step=1000)
    perf = cols[2].number_input(f"Performa {i}", min_value=0.0, step=1.0)
    kap = cols[3].number_input(f"Kapasitas {i}", min_value=0.0, step=1.0)
    keam = cols[4].number_input(f"Keamanan {i}", min_value=0.0, max_value=100.0, step=0.1)

    alternatif.append({
        "Nama": nama,
        "Harga": harga,
        "Performa": perf,
        "Kapasitas": kap,
        "Keamanan": keam
    })


# ---------------------------------------------
# PROSES SPK
# ---------------------------------------------
if st.button("🔍 Proses Perhitungan SAW & WP"):
    df_asli = pd.DataFrame(alternatif).set_index("Nama")

    st.subheader("📘 Tabel Nilai Asli")
    st.dataframe(df_asli)

    # Konversi ke rating
    df_rating = pd.DataFrame({
        "Harga": df_asli["Harga"].apply(konversi_harga),
        "Performa": df_asli["Performa"].apply(konversi_performa),
        "Kapasitas": df_asli["Kapasitas"].apply(konversi_kapasitas),
        "Keamanan": df_asli["Keamanan"].apply(konversi_keamanan)
    }, index=df_asli.index)

    st.subheader("📊 Tabel Rating (1–5)")
    st.dataframe(df_rating)

    # SAW
    nilai_saw = hitung_saw(df_rating)
    df_saw = pd.DataFrame({"Nilai SAW": nilai_saw}, index=df_asli.index)
    df_saw["Ranking"] = df_saw["Nilai SAW"].rank(ascending=False).astype(int)
    df_saw = df_saw.sort_values("Nilai SAW", ascending=False)

    st.subheader("🏆 Hasil SAW")
    st.dataframe(df_saw)

    # WP
    nilai_wp = hitung_wp(df_rating)
    df_wp = pd.DataFrame({"Nilai WP": nilai_wp}, index=df_asli.index)
    df_wp["Ranking"] = df_wp["Nilai WP"].rank(ascending=False).astype(int)
    df_wp = df_wp.sort_values("Nilai WP", ascending=False)

    st.subheader("🏆 Hasil WP")
    st.dataframe(df_wp)

    # Download
    st.download_button("Download Hasil SAW (CSV)", df_saw.to_csv().encode("utf-8"), "hasil_saw.csv")
    st.download_button("Download Hasil WP (CSV)", df_wp.to_csv().encode("utf-8"), "hasil_wp.csv")

