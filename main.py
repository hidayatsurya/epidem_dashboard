import streamlit as st
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import plotly.express as px
from matplotlib.colors import LinearSegmentedColormap
import json

st.set_page_config(layout='wide')

@st.cache_data
def load_data():
    return pd.read_excel('data.xlsx')

def format_number(x):
    return f'{x:,.0f}'
df = load_data()
d_map = gpd.read_file('gadm41_IDN_3.json')
d_map = d_map[d_map['NAME_1'] == 'JawaBarat']
d_map = d_map[d_map['NAME_2'] == 'KotaBandung']    # t = st.selectbox('Pilih Tahun', df['tahun'].unique().tolist().reverse())
t = st.selectbox('Pilih Tahun', df['tahun'].unique().tolist()[::-1])


tab1, tab2, tab3 = st.tabs(['Main', 'Analisis Epidem', 'Coming soon'])
df = df[df['tahun'] == t]
df['kecamatan'] = df['kecamatan'].apply(lambda x: x.lower())
df['kecamatan'] = df['kecamatan'].astype(str).str.replace(' ', '', regex=False)

d_map['NAME_3'] = d_map['NAME_3'].apply(lambda x: x.lower())

merged = d_map.merge(df, left_on='NAME_3', right_on='kecamatan')

d_map = d_map[d_map['NAME_2'] == 'KotaBandung']

col = ['PASIEN DIOBATI (L)', 'PASIEN DIOBATI (P)', 'angka kematian']
jumlah_diobati_laki = df[col[0]].sum()
jumlah_diobati_perempuan = df[col[1]].sum()
jumlah_kematian = df[col[2]].sum()

piedf = pd.DataFrame({'Jenis Kelamin': ['Laki-laki', 'Perempuan'], 'Values': [jumlah_diobati_laki, jumlah_diobati_perempuan]})

with tab1:
    with st.container(border=True):
        # st.markdown('## Jumlah')
        with st.expander('Dataframe'):
            st.dataframe(df.set_index('kecamatan'))
        st.markdown("<h2 style='text-align:center;'>Jumlah</h2>", unsafe_allow_html=True)
        a1, a2, a3 = st.columns([1, 1, 1])
        with a1:
            with st.container(border=True):
                st.markdown('#### Pasien Diobati Laki')
                st.markdown(format_number(jumlah_diobati_laki))
        with a2:
            with st.container(border=True):
                st.markdown('#### Pasien Diobati Perempuan')
                st.markdown(format_number(jumlah_diobati_perempuan))
        with a3:
            with st.container(border=True):
                st.markdown('#### Kematian')
                st.markdown(format_number(jumlah_kematian))

        st.divider()
        # st.write(merged.iloc[:, -1].columns)
        merged_px = merged.copy()
        merged_px.set_index('NAME_3', inplace=True)
        geojson_data = json.loads(merged_px.to_json())
        for i, c in enumerate(st.columns([1, 1, 1])):
            with c:
                mer = merged_px.iloc[:, -3:]
                col_px = mer.columns[i]
                with st.container(border=True):
                    st.markdown(f'#### {col_px}')
                    fig = px.choropleth(
                        merged_px,
                        geojson=geojson_data,
                        locations=merged_px.index,
                        color=col_px,
                        hover_name=merged_px.index
                        )
                    fig.update_geos(fitbounds="locations", visible=False)
                    fig.update_layout(
                        margin=dict(l=0, r=0, t=0, b=0),
                        coloraxis_colorbar=dict(title='', thickness=10, len=0.6),
                        showlegend=True
                    )
                    # st.plotly_chart(fig, use_container_width=True, config={
                    #     'scrollZoom': False,
                    #     'displayModeBar': True
                    # })
                    # fig.update_layout(height=400, margin={"r":0,"t":0,"l":0,"b":0})
                    st.plotly_chart(fig, use_container_width=True)

        b1, b2 = st.columns([1, 1])
        with b1:
            with st.container(border=True):
                st.markdown("<h3 style='text-align:center;'>Proporsi Pasien Diobati</h3>", unsafe_allow_html=True)
                pie1 = px.pie(
                    piedf, values='Values', names="Jenis Kelamin",
                    color='Jenis Kelamin',
                    color_discrete_map={'Perempuan': "#ba2be6", 'Laki-laki': "#190aeb"},
                    hole=0.4
                )

                pie1.update_layout(height=500)
                st.plotly_chart(pie1, use_container_width=True)

        with b2:
            with st.container(border=True, vertical_alignment='center', height='stretch'):
                st.markdown("<h3 style='text-align:center;'>Bar Chart Pasien Diobati</h3>", unsafe_allow_html=True)
                st.bar_chart(df.set_index('kecamatan')[[col[0], col[1]]], stack=False)

with tab2:
   df = pd.read_excel("penduduk.xlsx")

# --- 1. Load Data ---
try:
    df = pd.read_excel("penduduk.xlsx")
except Exception as e:
    st.error(f"Gagal memuat 'penduduk.xlsx'. Error: {e}")
    st.stop()

try:
    # GANTI "path/ke/file_peta.shp" DENGAN PATH FILE PETA GEOJSON/SHAPEFILE ANDA
    d_map = gpd.read_file("gadm41_IDN_3.json") 
except Exception as e:
    st.error(f"Gagal memuat file peta (d_map). Pastikan path-nya benar. Error: {e}")
    st.stop()


# --- 2. Hitung Metrik ---
df['Prevalensi tb paru per 1000'] = (df['total_kasus'] / df['penduduk_2']) * 1000
df['CFR tb paru (%)'] = (df['kematian'] / df['total_kasus']) * 100
df['CMR tb paru'] = (df['kematian'] / df['penduduk_1']) * 1000

final_df = df[['kecamatan','Prevalensi tb paru per 1000','CFR tb paru (%)','CMR tb paru']]
d_awal = df.copy() # Kita butuh data asli (df) untuk detail, bukan final_df

# --- 3. Nilai Ekstrem ---
prev_max = df.loc[df["Prevalensi tb paru per 1000"].idxmax()]
prev_min = df.loc[df["Prevalensi tb paru per 1000"].idxmin()]
cfr_max = df.loc[df["CFR tb paru (%)"].idxmax()]    
cfr_min = df.loc[df["CFR tb paru (%)"].idxmin()]
cmr_max = df.loc[df["CMR tb paru"].idxmax()]
cmr_min = df.loc[df["CMR tb paru"].idxmin()]

# --- 4. CSS Styling (Gunakan st.html) ---
css_style = """
<style>
/* ===== GRID UTAMA ===== */
.metric-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
    gap: 18px;
    justify-items: stretch;
    align-items: stretch;
    max-width: 1200px;
    margin: 0 auto 25px auto;
    padding: 0 15px;
}
.metric-box {
    border-radius: 9px;
    background-color: rgba(255, 255, 255, 0.05);
    box-shadow: 0 6px 15px rgba(0,0,0,0.10);
    padding: 18px 20px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    transition: all 0.25s ease;
    text-align: center;
}
.metric-box:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 20px rgba(0,0,0,0.18);
}
.metric-title {
    font-size: 17px;
    font-weight: 700;
    color: #1E90FF;
    margin-bottom: 6px;
}
.metric-value {
    font-size: 34px;
    font-weight: 1000;
    color: #1E90FF;
    margin-bottom: 4px;
}
.metric-sub, .subtitle, .subname, .subvalue {
    color: #1E90FF;
}
.subrow {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-top: 8px;
}
.subcol-left, .subcol-right { width: 48%; }
.subtitle { font-size: 12px; font-weight: 700; margin-bottom: 2px; }
.subname { font-size: 12px; font-weight: 400; }
.subvalue { font-size: 13px; font-weight: 700; }
</style>
"""
st.html(css_style)

# --- 5. Persiapan Variabel untuk HTML ---
# (Metode paling aman: siapkan string lengkap di luar HTML)

# Box 1: Prevalensi
prev_max_kec = prev_max['kecamatan']
prev_max_val = f"{prev_max['Prevalensi tb paru per 1000']:.2f}"
prev_min_kec = prev_min['kecamatan']
prev_min_val = f"{prev_min['Prevalensi tb paru per 1000']:.2f}"

# Box 2: CFR
cfr_max_kec = cfr_max['kecamatan']
cfr_max_val = f"{cfr_max['CFR tb paru (%)']:.2f}%"  # Buat string DENGAN % di sini
cfr_min_kec = cfr_min['kecamatan']
cfr_min_val = f"{cfr_min['CFR tb paru (%)']:.2f}%"  # Buat string DENGAN % di sini

# Box 3: CMR
cmr_max_kec = cmr_max['kecamatan']
cmr_max_val = f"{cmr_max['CMR tb paru']:.2f}"
cmr_min_kec = cmr_min['kecamatan']
cmr_min_val = f"{cmr_min['CMR tb paru']:.2f}"


# --- 6. Render Metric Grid (Gunakan st.html dan .format()) ---
html_metric_grid = """
<div class="metric-grid">
    <div class="metric-box">
        <div class="metric-title">Prevalensi TB Paru per 1000 Penduduk</div>
        <div class="subrow">
            <div class="subcol-left" style="text-align:left;">
                <div class="subtitle">Tertinggi</div>
                <div class="subname">{prev_max_kec}</div>
                <div class="subvalue">{prev_max_val}</div>
            </div>
            <div class="subcol-right" style="text-align:right;">
                <div class="subtitle">Terendah</div>
                <div class="subname">{prev_min_kec}</div>
                <div class="subvalue">{prev_min_val}</div>
            </div>
        </div>
    </div>

    <div class="metric-box">
        <div class="metric-title">Case Fatality Rate (CFR)</div>
        <div class="subrow">
            <div class="subcol-left" style="text-align:left;">
                <div class="subtitle">Tertinggi</div>
                <div class="subname">{cfr_max_kec}</div>
                <div class="subvalue">{cfr_max_val}</div>
            </div>
            <div class="subcol-right" style="text-align:right;">
                <div class="subtitle">Terendah</div>
                <div class="subname">{cfr_min_kec}</div>
                <div class="subvalue">{cfr_min_val}</div>
            </div>
        </div>
    </div>

    <div class="metric-box">
        <div class="metric-title">Crude Mortality Rate</div>
        <div class="subrow">
            <div class="subcol-left" style="text-align:left;">
                <div class="subtitle">Tertinggi</div>
                <div class="subname">{cmr_max_kec}</div>
                <div class="subvalue">{cmr_max_val}</div>
            </div>
            <div class="subcol-right" style="text-align:right;">
                <div class="subtitle">Terendah</div>
                <div class="subname">{cmr_min_kec}</div>
                <div class="subvalue">{cmr_min_val}</div>
            </div>
        </div>
    </div>
</div>
""".format(
    prev_max_kec=prev_max_kec,
    prev_max_val=prev_max_val,
    prev_min_kec=prev_min_kec,
    prev_min_val=prev_min_val,
    cfr_max_kec=cfr_max_kec,
    cfr_max_val=cfr_max_val,
    cfr_min_kec=cfr_min_kec,
    cfr_min_val=cfr_min_val,
    cmr_max_kec=cmr_max_kec,
    cmr_max_val=cmr_max_val,
    cmr_min_kec=cmr_min_kec,
    cmr_min_val=cmr_min_val
)

st.html(html_metric_grid)


# --- 7. Persiapan Data Peta (Perbaikan Merge) ---

# --- (OPSIONAL) Tampilkan semua Nama Kab/Kota di Peta ---
# Baris ini membantu Anda menemukan ejaan yang benar
# with st.expander("Lihat semua Nama Kab/Kota (NAME_2) di Peta"):
#    st.dataframe(d_map['NAME_2'].unique())

# !!!!! TAMBAHKAN FILTER INI !!!!!
# Ganti 'Kota Bandung' dengan nama Kab/Kota yang sesuai di file peta
# (Berdasarkan file GADM, ejaan yang benar adalah 'Kota Bandung')
NAMA_KOTA_DI_PETA = "KotaBandung" 
d_map_filtered = d_map[d_map['NAME_2'] == NAMA_KOTA_DI_PETA].copy()

# Cek apakah filter berhasil
if d_map_filtered.empty:
    st.error(f"Nama Kab/Kota '{NAMA_KOTA_DI_PETA}' tidak ditemukan di kolom 'NAME_2' file peta.")
    st.error("Periksa ejaan Anda. Ejaan umum di GADM adalah 'Kota Bandung' atau 'Bandung'.")
    st.stop()

# --- Gunakan data yang sudah difilter ---
d_map_processed = d_map_filtered
final_df_processed = final_df.copy()

# Buat 'kecamatan_key' di kedua DataFrame
final_df_processed['kecamatan_key'] = final_df_processed['kecamatan'].astype(str).str.lower().str.replace(' ', '', regex=False)
d_map_processed['kecamatan_key'] = d_map_processed['NAME_3'].astype(str).str.lower().str.replace(' ', '', regex=False)

# Lakukan merge
merged = d_map_processed.merge(final_df_processed, on='kecamatan_key', how='left')

# Cek apakah merge berhasil (Sekarang seharusnya tidak muncul lagi)
if merged['Prevalensi tb paru per 1000'].isnull().any():
    # Isi NaN dengan 0 atau nilai default agar Plotly tidak error
    merged.fillna(0, inplace=True) 

merged_px = merged.copy()
merged_px.set_index('NAME_3', inplace=True) 
try:
    geojson_data = json.loads(merged_px.to_json())
except Exception as e:
    st.error(f"Gagal konversi data Peta ke GeoJSON. Error: {e}")
    st.stop()

# --- 8. Render Peta dan Show Info ---
with st.container(border=True):
    c, _, _ = st.columns([1, 1, 1])
    with c:
        col = st.selectbox('Pilih Tipe', options=['Prevalensi tb paru per 1000', 'CFR tb paru (%)', 'CMR tb paru'])
    
    info_contents = {
        'Prevalensi tb paru per 1000': """
            Angka prevalensi TB Paru per 1000 penduduk di setiap kecamatan dalam peta ini mengartikan bahwa 
            dalam 1000 penduduk terdapat sejumlah kasus TB Paru di kecamatan tersebut. Angka ini tidak bisa 
            digunakan untuk perbandingan antar kecamatan secara langsung tanpa mempertimbangkan faktor lain 
            seperti akses layanan kesehatan dan populasi berisiko.
        """,
        'CFR tb paru (%)': """
            Angka dalam persen di CFR TB Paru di setiap kecamatan dalam peta ini mengartikan bahwa tinggi 
            atau rendahnya risiko kematian karena TB Paru di kecamatan tersebut ditandai dengan tinggi atau 
            rendahnya persentase CFR kecamatan tersebut. Semakin tinggi persentase CFR maka semakin tinggi 
            risiko kematiannya.
        """,
        'CMR tb paru': """
            Crude Mortality Rate (CMR) TB Paru menunjukkan angka kematian akibat TB Paru per 1000 penduduk 
            di setiap kecamatan. CMR memberikan gambaran beban kematian TB Paru dalam populasi secara keseluruhan 
            dan dapat digunakan untuk membandingkan tingkat kematian antar wilayah.
        """
    }
    
    # Render peta DULU
    fig = px.choropleth(
        merged_px,
        geojson=geojson_data,
        locations=merged_px.index,
        color=col,
        hover_name=merged_px.index,
        hover_data={'kecamatan': True} # Tampilkan nama kecamatan
    )
    fig.update_geos(fitbounds="locations", visible=False)
    fig.update_layout(
        margin=dict(l=0, r=0, t=0, b=0),
        showlegend=True
    )
    st.plotly_chart(fig, use_container_width=True) 

    # Tampilkan info SESUDAH peta
    with st.expander("ℹ️ Show Info", expanded=False):
        st.write(info_contents[col].strip())
        
# --- 9. Render Detail per Kecamatan (Gunakan st.html) ---
with st.container(border=True):
    # Gunakan 'kecamatan' dari df asli (d_awal)
    kec = st.selectbox('', options=d_awal['kecamatan'].unique(), label_visibility='collapsed')
    
    d = d_awal[d_awal['kecamatan'] == kec]
    
    # Siapkan variabel HTML (Paling aman)
    h1_kec = f"<h1 style='text-align: center;'>{kec}</h1>"
    
    prev_detail_val = f"{d['Prevalensi tb paru per 1000'].values[0]:.2f}"
    cfr_detail_val = f"{d['CFR tb paru (%)'].values[0]:.2f}%"
    cmr_detail_val = f"{d['CMR tb paru'].values[0]:.2f}"
    
    h2_prev = f"<h2 style='text-align: center;'>{prev_detail_val}</h2>"
    h2_cfr = f"<h2 style='text-align: center;'>{cfr_detail_val}</h2>"
    h2_cmr = f"<h2 style='text-align: center;'>{cmr_detail_val}</h2>"
    
    h4_prev = "<h4 style='text-align: center;'>Prevalensi</h4>"
    h4_cfr = "<h4 style='text-align: center;'>Case Fatality Rate (CFR)</h4>"
    h4_cmr = "<h4 style='text-align: center;'>Crude Mortality Rate (CMR)</h4>"

    st.html(h1_kec)
    st.divider()
    
    c1, c2, c3 = st.columns([1, 1, 1])
    with c1:
        with st.container(border=True):
            st.html(h4_prev)
            st.html(h2_prev)
    
    with c2:
        with st.container(border=True):
            st.html(h4_cfr)
            st.html(h2_cfr)
    
    with c3:
        with st.container(border=True):
            st.html(h4_cmr)
            st.html(h2_cmr)