import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import sys, os

st.set_page_config(page_title="What-If Analysis", layout="wide",
                   initial_sidebar_state="expanded")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import ensure_data, apply_sidebar_filter, inject_css

inject_css()

st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@400;700;800&family=DM+Sans:wght@300;400;500&display=swap" rel="stylesheet">
<style>
* { box-sizing: border-box; }

.page-eyebrow {
    font-family: 'DM Sans', sans-serif; font-size: 11px; font-weight: 500;
    letter-spacing: 0.12em; text-transform: uppercase; color: rgba(255,255,255,0.35);
    display: flex; align-items: center; gap: 8px; margin-bottom: 12px;
}
.page-eyebrow::before {
    content: ''; display: inline-block; width: 24px; height: 1px;
    background: rgba(255,255,255,0.25);
}
.page-title {
    font-family: 'Syne', sans-serif; font-size: 2.2rem; font-weight: 800;
    line-height: 1.1; letter-spacing: -0.03em; color: #FFFFFF; margin: 0 0 6px;
}
.page-caption {
    font-family: 'DM Sans', sans-serif; font-size: 0.9rem;
    color: rgba(255,255,255,0.4); font-weight: 300; margin: 0 0 36px;
}
.sec-header {
    font-family: 'Syne', sans-serif; font-size: 1rem; font-weight: 700;
    color: #FFFFFF; letter-spacing: -0.01em;
    display: flex; align-items: center; gap: 10px; margin: 0 0 16px;
}
.sec-header::after {
    content: ''; flex: 1; height: 0.5px; background: rgba(255,255,255,0.08);
}
.kpi-grid {
    display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px;
    margin-bottom: 40px;
}
.kpi-card {
    background: rgba(255,255,255,0.04);
    border: 0.5px solid rgba(255,255,255,0.09);
    border-radius: 14px; padding: 18px 16px;
}
.kpi-label {
    font-family: 'DM Sans', sans-serif; font-size: 11px; font-weight: 500;
    letter-spacing: 0.06em; text-transform: uppercase;
    color: rgba(255,255,255,0.38); margin-bottom: 8px;
}
.kpi-value {
    font-family: 'Syne', sans-serif; font-size: 1.9rem; font-weight: 800;
    color: #FFFFFF; line-height: 1;
}
.kpi-delta {
    font-family: 'DM Sans', sans-serif; font-size: 12px;
    color: rgba(255,255,255,0.4); margin-top: 4px;
}
.param-label {
    font-family: 'Syne', sans-serif; font-size: 0.85rem; font-weight: 700;
    color: rgba(255,255,255,0.7); letter-spacing: -0.01em; margin-bottom: 12px;
}
.alert-padat  { background:rgba(239,68,68,0.12);  border:0.5px solid rgba(239,68,68,0.3);  color:#FCA5A5; border-radius:10px; padding:12px 16px; font-family:'DM Sans',sans-serif; font-size:13px; margin-top:12px; }
.alert-sedang { background:rgba(245,158,11,0.12); border:0.5px solid rgba(245,158,11,0.3); color:#FCD34D; border-radius:10px; padding:12px 16px; font-family:'DM Sans',sans-serif; font-size:13px; margin-top:12px; }
.alert-jarang { background:rgba(34,197,94,0.12);  border:0.5px solid rgba(34,197,94,0.3);  color:#86EFAC; border-radius:10px; padding:12px 16px; font-family:'DM Sans',sans-serif; font-size:13px; margin-top:12px; }
</style>
""", unsafe_allow_html=True)

_, df = ensure_data()
filtered = apply_sidebar_filter(df)

PLOTLY_FONT = "DM Sans, sans-serif"
PLOTLY_TEXT = "rgba(255,255,255,0.6)"
PLOTLY_GRID = "rgba(255,255,255,0.04)"
PLOTLY_BASE = dict(
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(family=PLOTLY_FONT, color=PLOTLY_TEXT),
)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="page-eyebrow">Berbasis Data BPS Kota Surabaya</div>
<div class="page-title">What-If Analysis</div>
<div class="page-caption">Simulasikan dampak pertumbuhan usaha dan investasi terhadap proyeksi kepadatan wilayah</div>
""", unsafe_allow_html=True)

# ── Baseline ──────────────────────────────────────────────────────────────────
total_usaha  = len(filtered)
jml_kec      = max(filtered["kecamatan"].nunique(), 1)
jml_kel      = max(filtered["kelurahan"].nunique(), 1)
base_per_kec = total_usaha / jml_kec
base_per_kel = total_usaha / jml_kel

zona_counts = filtered["zona_kepadatan"].value_counts()
pct_padat   = zona_counts.get("Padat",  0) / max(total_usaha, 1) * 100

# ── Kondisi Baseline ──────────────────────────────────────────────────────────
st.markdown('<div class="sec-header">Kondisi Baseline — Data Saat Ini</div>', unsafe_allow_html=True)

st.markdown(f"""
<div class="kpi-grid">
  <div class="kpi-card">
    <div class="kpi-label">Total Usaha</div>
    <div class="kpi-value">{total_usaha:,}</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Rata-rata / Kecamatan</div>
    <div class="kpi-value">{base_per_kec:.0f}</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Rata-rata / Kelurahan</div>
    <div class="kpi-value">{base_per_kel:.0f}</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">% Zona Padat</div>
    <div class="kpi-value">{pct_padat:.1f}%</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Skenario Input ────────────────────────────────────────────────────────────
st.markdown('<div class="sec-header">Atur Skenario Simulasi</div>', unsafe_allow_html=True)

col_s1, col_s2 = st.columns(2)

with col_s1:
    st.markdown('<div class="param-label">Parameter Pertumbuhan</div>', unsafe_allow_html=True)
    growth_rate = st.slider("Pertumbuhan Usaha (%/tahun)", 0, 30, 5)
    investasi   = st.slider("Pengaruh Investasi (%)", 0, 30, 7)
    tahun_proj  = st.slider("Tahun Proyeksi", 1, 10, 5)

with col_s2:
    st.markdown('<div class="param-label">Parameter Wilayah</div>', unsafe_allow_html=True)
    ekspansi_wil = st.slider("Ekspansi Wilayah Baru (%)", 0, 50, 10)
    migrasi      = st.slider("Faktor Migrasi / Urbanisasi (%)", 0, 20, 5)

# ── Hitung Proyeksi ───────────────────────────────────────────────────────────
tahun_list    = list(range(1, tahun_proj + 1))
proyeksi_list = []

for t in tahun_list:
    proj = total_usaha
    proj *= (1 + growth_rate  / 100) ** t
    proj *= (1 + investasi    / 100)
    proj *= (1 + migrasi      / 100 * t / tahun_proj)
    proj *= (1 + ekspansi_wil / 100 * t / tahun_proj)
    proyeksi_list.append(proj)

proyeksi_akhir = proyeksi_list[-1]
delta          = proyeksi_akhir - total_usaha
pct_naik       = delta / total_usaha * 100
proj_per_kec   = proyeksi_akhir / jml_kec

# ── Hasil Proyeksi ────────────────────────────────────────────────────────────
st.markdown('<div class="sec-header" style="margin-top:8px">Hasil Proyeksi</div>', unsafe_allow_html=True)

st.markdown(f"""
<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:16px">
  <div class="kpi-card">
    <div class="kpi-label">Proyeksi Total Usaha</div>
    <div class="kpi-value">{proyeksi_akhir:,.0f}</div>
    <div class="kpi-delta">+{delta:,.0f} dari baseline</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Proyeksi / Kecamatan</div>
    <div class="kpi-value">{proj_per_kec:.0f}</div>
    <div class="kpi-delta">+{proj_per_kec - base_per_kec:.0f} dari baseline</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Kenaikan</div>
    <div class="kpi-value" style="color:#86EFAC">{pct_naik:.1f}%</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Horizon</div>
    <div class="kpi-value">{tahun_proj}</div>
    <div class="kpi-delta">tahun</div>
  </div>
</div>
""", unsafe_allow_html=True)

if proj_per_kec > base_per_kec * 1.5:
    st.markdown('<div class="alert-padat">Ekspansi Tinggi — Proyeksi menunjukkan kepadatan signifikan, butuh perencanaan infrastruktur tambahan</div>', unsafe_allow_html=True)
elif proj_per_kec > base_per_kec * 1.2:
    st.markdown('<div class="alert-sedang">Pertumbuhan Menengah — Pertumbuhan terkendali, pantau terus perkembangan wilayah</div>', unsafe_allow_html=True)
else:
    st.markdown('<div class="alert-jarang">Pertumbuhan Stabil — Proyeksi dalam batas wajar berdasarkan parameter yang diatur</div>', unsafe_allow_html=True)

# ── Grafik Tren ───────────────────────────────────────────────────────────────
st.markdown('<div class="sec-header" style="margin-top:32px">Tren Proyeksi Kumulatif</div>', unsafe_allow_html=True)

proj_df = pd.DataFrame({
    "Tahun ke-": tahun_list,
    "Proyeksi":  proyeksi_list,
    "Baseline":  [total_usaha] * len(tahun_list)
})

fig_proj = go.Figure()
fig_proj.add_trace(go.Scatter(
    x=proj_df["Tahun ke-"], y=proj_df["Proyeksi"],
    mode="lines+markers",
    name="Proyeksi",
    line=dict(color="#2563EB", width=3),
    marker=dict(size=7),
    fill="tozeroy",
    fillcolor="rgba(37,99,235,0.08)"
))
fig_proj.add_trace(go.Scatter(
    x=proj_df["Tahun ke-"], y=proj_df["Baseline"],
    mode="lines",
    name="Baseline",
    line=dict(color="#94A3B8", width=2, dash="dash")
))
fig_proj.update_layout(
    **PLOTLY_BASE,
    xaxis_title="Tahun ke-",
    yaxis_title="Jumlah Usaha (Proyeksi)",
    legend=dict(orientation="h", yanchor="bottom", y=1.02,
                bgcolor="rgba(0,0,0,0)", font=dict(color=PLOTLY_TEXT)),
    margin=dict(t=30, b=0, l=0, r=0),
    height=340,
    xaxis=dict(tickfont=dict(color=PLOTLY_TEXT), gridcolor=PLOTLY_GRID),
    yaxis=dict(tickfont=dict(color=PLOTLY_TEXT), gridcolor=PLOTLY_GRID),
)
st.plotly_chart(fig_proj, use_container_width=True)

# ── Komparasi Skenario ────────────────────────────────────────────────────────
st.markdown('<div class="sec-header">Komparasi Skenario Otomatis</div>', unsafe_allow_html=True)
st.markdown('<p style="font-family:\'DM Sans\',sans-serif;font-size:12px;color:rgba(255,255,255,0.35);margin:-8px 0 16px">Perbandingan skenario pesimis, moderat (sesuai slider), dan optimis</p>', unsafe_allow_html=True)

def hitung_proyeksi(total, g, inv, mig, eks, t):
    p = total
    p *= (1 + g   / 100) ** t
    p *= (1 + inv  / 100)
    p *= (1 + mig  / 100)
    p *= (1 + eks  / 100)
    return p

scenarios = {
    "Pesimis": {"g": max(0, growth_rate-3), "inv": max(0, investasi-3),  "mig": max(0, migrasi-2),  "eks": max(0, ekspansi_wil-5)},
    "Moderat": {"g": growth_rate,           "inv": investasi,             "mig": migrasi,             "eks": ekspansi_wil},
    "Optimis": {"g": growth_rate+3,         "inv": investasi+3,           "mig": migrasi+2,           "eks": ekspansi_wil+5},
}

skenario_rows = []
for nama, p in scenarios.items():
    proj = hitung_proyeksi(total_usaha, p["g"], p["inv"], p["mig"], p["eks"], tahun_proj)
    skenario_rows.append({"Skenario": nama, "Proyeksi Usaha": proj, "Delta": proj - total_usaha})

skenario_df = pd.DataFrame(skenario_rows)

fig_sken = px.bar(
    skenario_df,
    x="Skenario", y="Proyeksi Usaha",
    color="Skenario",
    text=skenario_df["Proyeksi Usaha"].apply(lambda x: f"{x:,.0f}"),
    color_discrete_map={"Pesimis": "#94A3B8", "Moderat": "#2563EB", "Optimis": "#22C55E"}
)
fig_sken.add_hline(
    y=total_usaha, line_dash="dash", line_color="#EF4444",
    annotation_text=f"Baseline: {total_usaha:,}",
    annotation_position="top left",
    annotation_font_color=PLOTLY_TEXT
)
fig_sken.update_traces(textposition="outside", textfont_color=PLOTLY_TEXT)
fig_sken.update_layout(
    **PLOTLY_BASE,
    showlegend=False,
    margin=dict(t=40, b=0, l=0, r=0),
    height=320,
    xaxis=dict(tickfont=dict(color=PLOTLY_TEXT)),
    yaxis=dict(tickfont=dict(color=PLOTLY_TEXT), gridcolor=PLOTLY_GRID),
)
st.plotly_chart(fig_sken, use_container_width=True)

st.dataframe(
    skenario_df.rename(columns={"Delta": "Penambahan Usaha"})
    .style.format({"Proyeksi Usaha": "{:,.0f}", "Penambahan Usaha": "+{:,.0f}"}),
    use_container_width=True,
    hide_index=True
)