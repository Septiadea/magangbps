import streamlit as st
import pandas as pd
import plotly.express as px
import sys, os

st.set_page_config(page_title="Analisis Wilayah", layout="wide",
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
<div class="page-title">Analisis Wilayah</div>
<div class="page-caption">Drill-down persebaran usaha berdasarkan wilayah, kecamatan, dan kelurahan</div>
""", unsafe_allow_html=True)

# ── KPI ───────────────────────────────────────────────────────────────────────
jml_wilayah = filtered["wilayah_surabaya"].nunique()
jml_kec     = filtered["kecamatan"].nunique()
jml_kel     = filtered["kelurahan"].nunique()
usaha_kec   = filtered.groupby("kecamatan").size()
kec_padat   = filtered[filtered["zona_kepadatan"] == "Padat"]["kecamatan"].nunique()

st.markdown(f"""
<div class="kpi-grid">
  <div class="kpi-card">
    <div class="kpi-label">Wilayah</div>
    <div class="kpi-value">{jml_wilayah}</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Kecamatan</div>
    <div class="kpi-value">{jml_kec}</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Kelurahan</div>
    <div class="kpi-value">{jml_kel}</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Kecamatan Padat</div>
    <div class="kpi-value">{kec_padat}</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Treemap ───────────────────────────────────────────────────────────────────
st.markdown('<div class="sec-header">Hierarki Wilayah — Kecamatan — Kelurahan</div>', unsafe_allow_html=True)

tree_df = (
    filtered.groupby(["wilayah_surabaya", "kecamatan", "kelurahan"])
    .size()
    .reset_index(name="jumlah")
)

fig_tree = px.treemap(
    tree_df,
    path=["wilayah_surabaya", "kecamatan", "kelurahan"],
    values="jumlah",
    color="jumlah",
    color_continuous_scale="Blues",
    labels={"jumlah": "Jumlah Usaha"}
)
fig_tree.update_layout(
    **PLOTLY_BASE,
    margin=dict(t=10, b=0), height=420,
)
st.plotly_chart(fig_tree, use_container_width=True)

# ── Persebaran per Kecamatan ──────────────────────────────────────────────────
st.markdown('<div class="sec-header">Persebaran Usaha per Kecamatan</div>', unsafe_allow_html=True)

dist_kec = (
    filtered.groupby(["kecamatan", "wilayah_surabaya"])
    .size()
    .reset_index(name="jumlah")
    .sort_values("jumlah", ascending=True)
)

fig_kec = px.bar(
    dist_kec,
    x="jumlah", y="kecamatan",
    color="wilayah_surabaya",
    orientation="h",
    text="jumlah",
    labels={"kecamatan": "Kecamatan", "jumlah": "Jumlah Usaha", "wilayah_surabaya": "Wilayah"},
    color_discrete_sequence=px.colors.qualitative.Set2
)
fig_kec.update_traces(textposition="outside", textfont_color=PLOTLY_TEXT)
fig_kec.update_layout(
    **PLOTLY_BASE,
    legend=dict(orientation="h", yanchor="bottom", y=1.02,
                bgcolor="rgba(0,0,0,0)", font=dict(color=PLOTLY_TEXT)),
    margin=dict(t=40, b=0, l=0, r=0),
    height=max(300, len(dist_kec) * 28),
    xaxis=dict(tickfont=dict(color=PLOTLY_TEXT), gridcolor=PLOTLY_GRID),
    yaxis=dict(tickfont=dict(color=PLOTLY_TEXT)),
)
st.plotly_chart(fig_kec, use_container_width=True)

# ── Zona per Kecamatan ────────────────────────────────────────────────────────
st.markdown('<div class="sec-header">Zona Kepadatan per Kecamatan</div>', unsafe_allow_html=True)

zona_kec = (
    filtered.groupby(["kecamatan", "zona_kepadatan"])
    .size()
    .reset_index(name="jumlah")
)

fig_zona = px.bar(
    zona_kec,
    x="kecamatan", y="jumlah",
    color="zona_kepadatan",
    barmode="stack",
    color_discrete_map=ZONA_COLOR_MAP,
    labels={"kecamatan": "Kecamatan", "jumlah": "Jumlah Usaha", "zona_kepadatan": "Zona"}
)
fig_zona.update_layout(
    **PLOTLY_BASE,
    xaxis_tickangle=-35,
    legend=dict(orientation="h", yanchor="bottom", y=1.02,
                bgcolor="rgba(0,0,0,0)", font=dict(color=PLOTLY_TEXT)),
    margin=dict(t=40, b=0, l=0, r=0),
    height=360,
    xaxis=dict(tickfont=dict(color=PLOTLY_TEXT)),
    yaxis=dict(tickfont=dict(color=PLOTLY_TEXT), gridcolor=PLOTLY_GRID),
)
st.plotly_chart(fig_zona, use_container_width=True)

# ── Tabel Ringkasan ───────────────────────────────────────────────────────────
st.markdown('<div class="sec-header">Tabel Ringkasan per Kecamatan</div>', unsafe_allow_html=True)

summary = (
    filtered.groupby(["wilayah_surabaya", "kecamatan"])
    .agg(
        jumlah_usaha     = ("nama_usaha",     "count"),
        jumlah_kelurahan = ("kelurahan",      "nunique"),
        jumlah_kategori  = ("nama_kategori",  "nunique"),
        zona_dominan     = ("zona_kepadatan", lambda x: x.value_counts().idxmax() if len(x) > 0 else "-")
    )
    .reset_index()
    .sort_values("jumlah_usaha", ascending=False)
    .rename(columns={
        "wilayah_surabaya": "Wilayah",
        "kecamatan":        "Kecamatan",
        "jumlah_usaha":     "Jumlah Usaha",
        "jumlah_kelurahan": "Kelurahan",
        "jumlah_kategori":  "Kategori",
        "zona_dominan":     "Zona Dominan"
    })
)

st.dataframe(summary, use_container_width=True, height=400)
st.markdown(f'<p style="font-family:\'DM Sans\',sans-serif;font-size:11px;color:rgba(255,255,255,0.25);margin-top:8px">Menampilkan {len(filtered):,} dari {len(df):,} total data usaha</p>', unsafe_allow_html=True)