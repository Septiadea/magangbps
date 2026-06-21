import streamlit as st
import pandas as pd
import plotly.express as px
import sys, os

st.set_page_config(page_title="Analisis Kategori", layout="wide",
                   initial_sidebar_state="expanded")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import inject_css, apply_sidebar_filter, ensure_data, ZONA_COLOR_MAP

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
.kpi-value-sm {
    font-family: 'Syne', sans-serif; font-size: 1.2rem; font-weight: 700;
    color: #FFFFFF; line-height: 1.2;
}
</style>
""", unsafe_allow_html=True)

# ── Data ──────────────────────────────────────────────────────────────────────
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
<div class="page-title">Analisis Kategori Usaha</div>
<div class="page-caption">Distribusi, perbandingan, dan persebaran kategori usaha per wilayah</div>
""", unsafe_allow_html=True)

# ── KPI ───────────────────────────────────────────────────────────────────────
jml_kategori = filtered["nama_kategori"].nunique()
top_kategori = filtered["nama_kategori"].value_counts().idxmax() if len(filtered) > 0 else "-"
top_jumlah   = filtered["nama_kategori"].value_counts().max() if len(filtered) > 0 else 0
rata_per_kat = int(len(filtered) / jml_kategori) if jml_kategori > 0 else 0

st.markdown(f"""
<div class="kpi-grid">
  <div class="kpi-card">
    <div class="kpi-label">Total Kategori</div>
    <div class="kpi-value">{jml_kategori}</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Kategori Terbanyak</div>
    <div class="kpi-value-sm">{top_kategori}</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Usaha di Top Kategori</div>
    <div class="kpi-value">{top_jumlah:,}</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Rata-rata per Kategori</div>
    <div class="kpi-value">{rata_per_kat:,}</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Distribusi Kategori ───────────────────────────────────────────────────────
st.markdown('<div class="sec-header">Distribusi Jumlah Usaha per Kategori</div>', unsafe_allow_html=True)

dist_kat = (
    filtered.groupby("nama_kategori")
    .size()
    .reset_index(name="jumlah")
    .sort_values("jumlah", ascending=False)
)

col_l, col_r = st.columns([3, 2])

with col_l:
    fig_bar = px.bar(
        dist_kat,
        x="nama_kategori", y="jumlah",
        color="jumlah",
        color_continuous_scale="Blues",
        text="jumlah",
        labels={"nama_kategori": "Kategori", "jumlah": "Jumlah Usaha"}
    )
    fig_bar.update_traces(textposition="outside", textfont_color=PLOTLY_TEXT)
    fig_bar.update_layout(
        **PLOTLY_BASE,
        coloraxis_showscale=False,
        margin=dict(t=20, b=0, l=0, r=0), height=320,
        xaxis=dict(tickfont=dict(color=PLOTLY_TEXT), gridcolor=PLOTLY_GRID),
        yaxis=dict(tickfont=dict(color=PLOTLY_TEXT), gridcolor=PLOTLY_GRID),
    )
    st.plotly_chart(fig_bar, use_container_width=True)

with col_r:
    fig_pie = px.pie(
        dist_kat,
        names="nama_kategori", values="jumlah",
        color_discrete_sequence=px.colors.qualitative.Set2,
        hole=0.4
    )
    fig_pie.update_layout(
        **PLOTLY_BASE,
        margin=dict(t=20, b=0, l=0, r=0), height=320,
        legend=dict(font=dict(color=PLOTLY_TEXT)),
    )
    st.plotly_chart(fig_pie, use_container_width=True)

# ── Kategori per Wilayah ──────────────────────────────────────────────────────
st.markdown('<div class="sec-header">Kategori Usaha per Wilayah Surabaya</div>', unsafe_allow_html=True)

kat_wil = (
    filtered.groupby(["wilayah_surabaya", "nama_kategori"])
    .size()
    .reset_index(name="jumlah")
)

fig_wil = px.bar(
    kat_wil,
    x="wilayah_surabaya", y="jumlah",
    color="nama_kategori",
    barmode="group",
    text="jumlah",
    labels={"wilayah_surabaya": "Wilayah", "jumlah": "Jumlah Usaha", "nama_kategori": "Kategori"},
    color_discrete_sequence=px.colors.qualitative.Set2
)
fig_wil.update_traces(textposition="outside", textfont_color=PLOTLY_TEXT)
fig_wil.update_layout(
    **PLOTLY_BASE,
    legend=dict(orientation="h", yanchor="bottom", y=1.02,
                bgcolor="rgba(0,0,0,0)", font=dict(color=PLOTLY_TEXT)),
    margin=dict(t=40, b=0, l=0, r=0), height=380,
    xaxis=dict(tickfont=dict(color=PLOTLY_TEXT)),
    yaxis=dict(tickfont=dict(color=PLOTLY_TEXT), gridcolor=PLOTLY_GRID),
)
st.plotly_chart(fig_wil, use_container_width=True)

# ── Kategori per Zona ─────────────────────────────────────────────────────────
st.markdown('<div class="sec-header">Kategori Usaha per Zona Kepadatan</div>', unsafe_allow_html=True)

kat_zona = (
    filtered.groupby(["zona_kepadatan", "nama_kategori"])
    .size()
    .reset_index(name="jumlah")
)

fig_zona = px.bar(
    kat_zona,
    x="zona_kepadatan", y="jumlah",
    color="nama_kategori",
    barmode="stack",
    labels={"zona_kepadatan": "Zona", "jumlah": "Jumlah Usaha", "nama_kategori": "Kategori"},
    color_discrete_sequence=px.colors.qualitative.Set2,
    category_orders={"zona_kepadatan": ["Padat", "Sedang", "Jarang"]}
)
fig_zona.update_layout(
    **PLOTLY_BASE,
    legend=dict(orientation="h", yanchor="bottom", y=1.02,
                bgcolor="rgba(0,0,0,0)", font=dict(color=PLOTLY_TEXT)),
    margin=dict(t=40, b=0, l=0, r=0), height=360,
    xaxis=dict(tickfont=dict(color=PLOTLY_TEXT)),
    yaxis=dict(tickfont=dict(color=PLOTLY_TEXT), gridcolor=PLOTLY_GRID),
)
st.plotly_chart(fig_zona, use_container_width=True)

# ── Heatmap ───────────────────────────────────────────────────────────────────
st.markdown('<div class="sec-header">Heatmap Kategori — Kecamatan</div>', unsafe_allow_html=True)

heat_df = (
    filtered.groupby(["kecamatan", "nama_kategori"])
    .size()
    .reset_index(name="jumlah")
)

heat_pivot = heat_df.pivot(index="kecamatan", columns="nama_kategori", values="jumlah").fillna(0)

fig_heat = px.imshow(
    heat_pivot,
    color_continuous_scale="Blues",
    aspect="auto",
    labels={"color": "Jumlah Usaha", "x": "Kategori", "y": "Kecamatan"}
)
fig_heat.update_layout(
    **PLOTLY_BASE,
    margin=dict(t=20, b=0, l=0, r=0),
    height=max(300, len(heat_pivot) * 22),
    xaxis=dict(tickfont=dict(color=PLOTLY_TEXT)),
    yaxis=dict(tickfont=dict(color=PLOTLY_TEXT)),
)
st.plotly_chart(fig_heat, use_container_width=True)

# ── Tabel Kategori ────────────────────────────────────────────────────────────
st.markdown('<div class="sec-header">Tabel Ringkasan per Kategori</div>', unsafe_allow_html=True)

tbl_kat = (
    filtered.groupby("nama_kategori")
    .agg(
        jumlah_usaha      = ("nama_usaha",     "count"),
        jumlah_kecamatan  = ("kecamatan",      "nunique"),
        jumlah_kelurahan  = ("kelurahan",      "nunique"),
        zona_dominan      = ("zona_kepadatan", lambda x: x.value_counts().idxmax() if len(x) > 0 else "-")
    )
    .reset_index()
    .sort_values("jumlah_usaha", ascending=False)
    .rename(columns={
        "nama_kategori":    "Kategori",
        "jumlah_usaha":     "Jumlah Usaha",
        "jumlah_kecamatan": "Kecamatan",
        "jumlah_kelurahan": "Kelurahan",
        "zona_dominan":     "Zona Dominan"
    })
)

st.dataframe(tbl_kat, use_container_width=True, height=360)
st.markdown(f'<p style="font-family:\'DM Sans\',sans-serif;font-size:11px;color:rgba(255,255,255,0.25);margin-top:8px">Menampilkan {len(filtered):,} dari {len(df):,} total data usaha</p>', unsafe_allow_html=True)