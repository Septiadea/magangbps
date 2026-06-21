import streamlit as st
import pandas as pd
import numpy as np
import folium
from streamlit_folium import st_folium
import plotly.express as px
import plotly.graph_objects as go
import sys, os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import get_data
from config import APP_NAME, PRIMARY_COLOR
from utils import ensure_data, apply_sidebar_filter, inject_css

st.set_page_config(
    page_title=APP_NAME,
    layout="wide",
    initial_sidebar_state="expanded"
)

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
    display: grid; grid-template-columns: repeat(5, 1fr); gap: 12px;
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
.sub-label {
    font-family: 'DM Sans', sans-serif; font-size: 12px;
    color: rgba(255,255,255,0.35); text-transform: uppercase;
    letter-spacing: 0.07em; margin-bottom: 8px;
}
.alert-padat  { background:rgba(239,68,68,0.12);  border:0.5px solid rgba(239,68,68,0.3);  color:#FCA5A5; border-radius:10px; padding:12px 16px; font-family:'DM Sans',sans-serif; font-size:13px; margin-top:12px; }
.alert-sedang { background:rgba(245,158,11,0.12); border:0.5px solid rgba(245,158,11,0.3); color:#FCD34D; border-radius:10px; padding:12px 16px; font-family:'DM Sans',sans-serif; font-size:13px; margin-top:12px; }
.alert-jarang { background:rgba(34,197,94,0.12);  border:0.5px solid rgba(34,197,94,0.3);  color:#86EFAC; border-radius:10px; padding:12px 16px; font-family:'DM Sans',sans-serif; font-size:13px; margin-top:12px; }
</style>
""", unsafe_allow_html=True)

# ── Data ──────────────────────────────────────────────────────────────────────
_, df = ensure_data()

if df.empty:
    st.warning("Data tidak tersedia. Periksa koneksi database.")
    st.stop()

filtered = apply_sidebar_filter(df)
st.session_state["data_filtered"] = filtered
st.session_state["data_full"]     = df

PLOTLY_FONT = "DM Sans, sans-serif"
PLOTLY_TEXT = "rgba(255,255,255,0.6)"
PLOTLY_GRID = "rgba(255,255,255,0.04)"
PLOTLY_BASE = dict(
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(family=PLOTLY_FONT, color=PLOTLY_TEXT),
)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="page-eyebrow">Berbasis Data BPS Kota Surabaya</div>
<div class="page-title">Executive Dashboard</div>
<div class="page-caption">Analisis persebaran usaha, wilayah, dan simulasi kebijakan — {APP_NAME}</div>
""", unsafe_allow_html=True)

# ── KPI ───────────────────────────────────────────────────────────────────────
jumlah_usaha    = len(filtered)
kec_aktif       = filtered["kecamatan"].nunique()
kel_aktif       = filtered["kelurahan"].nunique()
jumlah_kategori = filtered["nama_kategori"].nunique()
usaha_per_kec   = filtered.groupby("kecamatan").size()
kec_padat = filtered[filtered["zona_kepadatan"] == "Padat"]["kecamatan"].nunique()

st.markdown(f"""
<div class="kpi-grid">
  <div class="kpi-card">
    <div class="kpi-label">Jumlah Usaha</div>
    <div class="kpi-value">{jumlah_usaha:,}</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Kecamatan Aktif</div>
    <div class="kpi-value">{kec_aktif}</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Kelurahan Aktif</div>
    <div class="kpi-value">{kel_aktif}</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Kecamatan Padat</div>
    <div class="kpi-value">{kec_padat}</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Kategori Usaha</div>
    <div class="kpi-value">{jumlah_kategori}</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Top 10 Kecamatan ──────────────────────────────────────────────────────────
st.markdown('<div class="sec-header">Top 10 Kecamatan dengan Usaha Terbanyak</div>', unsafe_allow_html=True)

top10 = (filtered.groupby("kecamatan").size()
         .reset_index(name="jumlah_usaha")
         .sort_values("jumlah_usaha", ascending=False).head(10))

fig_top10 = px.bar(top10, x="kecamatan", y="jumlah_usaha",
                   color="jumlah_usaha", color_continuous_scale="Blues",
                   labels={"kecamatan": "Kecamatan", "jumlah_usaha": "Jumlah Usaha"},
                   text="jumlah_usaha")
fig_top10.update_traces(textposition="outside", textfont_color=PLOTLY_TEXT)
fig_top10.update_layout(
    **PLOTLY_BASE,
    coloraxis_showscale=False, height=340,
    margin=dict(t=8, b=8, l=0, r=0),
    xaxis=dict(tickfont=dict(color=PLOTLY_TEXT), gridcolor=PLOTLY_GRID),
    yaxis=dict(tickfont=dict(color=PLOTLY_TEXT), gridcolor=PLOTLY_GRID),
)
st.plotly_chart(fig_top10, use_container_width=True)

# ── Distribusi ────────────────────────────────────────────────────────────────
st.markdown('<div class="sec-header">Distribusi Usaha</div>', unsafe_allow_html=True)

col_a, col_b = st.columns(2)

with col_a:
    st.markdown('<div class="sub-label">Per Wilayah Surabaya</div>', unsafe_allow_html=True)
    dist_wil = (filtered.groupby("wilayah_surabaya").size()
                .reset_index(name="jumlah").sort_values("jumlah", ascending=False))
    fig_wil = px.pie(dist_wil, names="wilayah_surabaya", values="jumlah",
                     color_discrete_sequence=px.colors.sequential.Blues_r, hole=0.45)
    fig_wil.update_layout(
        **PLOTLY_BASE, height=280, margin=dict(t=8, b=8, l=0, r=0),
        legend=dict(font=dict(color=PLOTLY_TEXT)),
    )
    st.plotly_chart(fig_wil, use_container_width=True)

with col_b:
    st.markdown('<div class="sub-label">Kategori Usaha</div>', unsafe_allow_html=True)
    dist_kat = (filtered.groupby("nama_kategori").size()
                .reset_index(name="jumlah").sort_values("jumlah", ascending=False))
    fig_kat = px.bar(dist_kat, x="jumlah", y="nama_kategori", orientation="h",
                     color="jumlah", color_continuous_scale="Blues",
                     labels={"nama_kategori": "Kategori", "jumlah": "Jumlah"})
    fig_kat.update_layout(
        **PLOTLY_BASE, coloraxis_showscale=False, height=280,
        margin=dict(t=8, b=8, l=0, r=0),
        yaxis=dict(categoryorder="total ascending", tickfont=dict(color=PLOTLY_TEXT)),
        xaxis=dict(tickfont=dict(color=PLOTLY_TEXT), gridcolor=PLOTLY_GRID),
    )
    st.plotly_chart(fig_kat, use_container_width=True)

# ── Zona Kepadatan ────────────────────────────────────────────────────────────
st.markdown('<div class="sec-header">Kepadatan Usaha per Zona</div>', unsafe_allow_html=True)

zona_count     = filtered.groupby("zona_kepadatan").size().reset_index(name="jumlah")
zona_color_map = {"Padat": "#EF4444", "Sedang": "#F59E0B", "Jarang": "#22C55E"}

fig_zona = px.bar(zona_count, x="zona_kepadatan", y="jumlah",
                  color="zona_kepadatan", color_discrete_map=zona_color_map,
                  text="jumlah", labels={"zona_kepadatan": "Zona", "jumlah": "Jumlah Usaha"})
fig_zona.update_traces(textposition="outside", textfont_color=PLOTLY_TEXT)
fig_zona.update_layout(
    **PLOTLY_BASE, showlegend=False, height=280,
    margin=dict(t=8, b=8, l=0, r=0),
    xaxis=dict(tickfont=dict(color=PLOTLY_TEXT)),
    yaxis=dict(tickfont=dict(color=PLOTLY_TEXT), gridcolor=PLOTLY_GRID),
)
st.plotly_chart(fig_zona, use_container_width=True)

# ── Kategori per Kecamatan ────────────────────────────────────────────────────
st.markdown('<div class="sec-header">Kategori Usaha per Kecamatan — Top 15</div>', unsafe_allow_html=True)

top15_kec = (filtered.groupby("kecamatan").size()
             .reset_index(name="total").sort_values("total", ascending=False)
             .head(15)["kecamatan"].tolist())
pivot_df = (filtered[filtered["kecamatan"].isin(top15_kec)]
            .groupby(["kecamatan", "nama_kategori"]).size().reset_index(name="jumlah"))
fig_pivot = px.bar(pivot_df, x="kecamatan", y="jumlah", color="nama_kategori",
                   barmode="stack",
                   labels={"kecamatan": "Kecamatan", "jumlah": "Jumlah Usaha", "nama_kategori": "Kategori"},
                   color_discrete_sequence=px.colors.qualitative.Set2)
fig_pivot.update_layout(
    **PLOTLY_BASE,
    legend=dict(orientation="h", yanchor="bottom", y=1.02,
                bgcolor="rgba(0,0,0,0)", font=dict(color=PLOTLY_TEXT)),
    margin=dict(t=40, b=8, l=0, r=0), height=380,
    xaxis=dict(tickangle=-35, tickfont=dict(color=PLOTLY_TEXT)),
    yaxis=dict(tickfont=dict(color=PLOTLY_TEXT), gridcolor=PLOTLY_GRID),
)
st.plotly_chart(fig_pivot, use_container_width=True)

with st.expander("Lihat Tabel Pivot"):
    tbl = (filtered[filtered["kecamatan"].isin(top15_kec)]
           .pivot_table(index="kecamatan", columns="nama_kategori",
                        values="nama_usaha", aggfunc="count").fillna(0).astype(int))
    st.dataframe(tbl, use_container_width=True)

# ── Scatter Kelurahan ─────────────────────────────────────────────────────────
st.markdown('<div class="sec-header">Jumlah Usaha vs Densitas Kelurahan</div>', unsafe_allow_html=True)

scatter_df = (filtered.groupby(["kelurahan", "zona_kepadatan"])
              .agg(jumlah_usaha=("nama_usaha", "count")).reset_index())
fig_sc = px.scatter(scatter_df, x="kelurahan", y="jumlah_usaha",
                    color="zona_kepadatan", color_discrete_map=zona_color_map,
                    size="jumlah_usaha", hover_name="kelurahan", size_max=40,
                    labels={"kelurahan": "Kelurahan", "jumlah_usaha": "Jumlah Usaha", "zona_kepadatan": "Zona"})
fig_sc.update_layout(
    **PLOTLY_BASE,
    legend=dict(font=dict(color=PLOTLY_TEXT), bgcolor="rgba(0,0,0,0)"),
    xaxis=dict(tickangle=-45, tickfont=dict(color=PLOTLY_TEXT)),
    yaxis=dict(tickfont=dict(color=PLOTLY_TEXT), gridcolor=PLOTLY_GRID),
    margin=dict(t=8, b=60, l=0, r=0), height=360,
)
st.plotly_chart(fig_sc, use_container_width=True)

# ── Peta ──────────────────────────────────────────────────────────────────────
st.markdown('<div class="sec-header">Peta Interaktif Zona Kepadatan Usaha</div>', unsafe_allow_html=True)

ZONA_CFG = {"Padat": {"hex": "#EF4444"}, "Sedang": {"hex": "#F59E0B"}, "Jarang": {"hex": "#22C55E"}}

# ── Agregasi koordinat dari database (rata-rata lat/lon per kecamatan) ─────────
agg_kec = (filtered.groupby("kecamatan")
           .agg(jumlah_usaha=("nama_usaha", "count"),
                zona_dominan=("zona_kepadatan", lambda x: x.value_counts().idxmax()),
                kategori_list=("nama_kategori", lambda x: ", ".join(x.value_counts().head(3).index.tolist())),
                wilayah=("wilayah_surabaya", "first"),
                latitude=("latitude", "mean"),
                longitude=("longitude", "mean"))
           .reset_index())
agg_kec = agg_kec.dropna(subset=["latitude", "longitude"])

m = folium.Map(location=[-7.28, 112.74], zoom_start=12, tiles="CartoDB dark_matter")

for zona_name, cfg in ZONA_CFG.items():
    rows = agg_kec[agg_kec["zona_dominan"] == zona_name]
    if rows.empty:
        continue
    for _, r in rows.iterrows():
        radius = max(10, min(40, r["jumlah_usaha"] / 5))
        folium.CircleMarker(
            location=[r["latitude"], r["longitude"]],
            radius=radius, color=cfg["hex"], fill=True, fill_color=cfg["hex"],
            fill_opacity=0.6, weight=2,
            popup=folium.Popup(
                f'<div style="font-family:\'DM Sans\',sans-serif;min-width:200px;background:#1E2130;color:#F1F5F9;padding:10px;border-radius:8px">'
                f'<b style="font-size:13px;font-family:\'Syne\',sans-serif">{r["kecamatan"]}</b>'
                f'<hr style="margin:6px 0;border-color:rgba(255,255,255,0.1)">'
                f'<span style="color:rgba(255,255,255,0.5);font-size:11px">Wilayah</span><br>'
                f'<span style="font-size:12px">{r["wilayah"]}</span><br><br>'
                f'<span style="color:rgba(255,255,255,0.5);font-size:11px">Jumlah Usaha</span><br>'
                f'<span style="font-size:12px">{r["jumlah_usaha"]:,}</span><br><br>'
                f'<span style="color:rgba(255,255,255,0.5);font-size:11px">Top Kategori</span><br>'
                f'<span style="font-size:12px">{r["kategori_list"]}</span><br><br>'
                f'<span style="display:inline-block;background:{cfg["hex"]};color:white;'
                f'padding:2px 10px;border-radius:12px;font-size:11px;font-weight:600">'
                f'Zona {zona_name}</span></div>', max_width=260),
            tooltip=f'{r["kecamatan"]} — {r["jumlah_usaha"]:,} usaha ({zona_name})'
        ).add_to(m)
        folium.Marker(
            location=[r["latitude"], r["longitude"]],
            icon=folium.DivIcon(
                html=f'<div style="font-size:10px;font-weight:600;color:#F1F5F9;'
                     f'white-space:nowrap;text-shadow:0 0 4px #000,0 0 4px #000">'
                     f'{r["kecamatan"]}</div>',
                icon_size=(120, 20), icon_anchor=(60, -8))
        ).add_to(m)

legend_html = """
<div style="position:fixed;bottom:40px;left:40px;z-index:1000;
    background:#1E2130;border-radius:12px;padding:14px 18px;
    border:1px solid rgba(255,255,255,0.1);
    font-family:'DM Sans',sans-serif;font-size:13px;min-width:190px;">
  <div style="font-family:'Syne',sans-serif;font-weight:700;font-size:14px;
              margin-bottom:12px;color:#FFFFFF">Zona Kepadatan</div>
  <div style="display:flex;align-items:center;margin-bottom:8px">
    <span style="width:12px;height:12px;border-radius:50%;background:#EF4444;
                 display:inline-block;margin-right:10px"></span>
    <span style="color:#F1F5F9">Padat</span>
  </div>
  <div style="display:flex;align-items:center;margin-bottom:8px">
    <span style="width:12px;height:12px;border-radius:50%;background:#F59E0B;
                 display:inline-block;margin-right:10px"></span>
    <span style="color:#F1F5F9">Sedang</span>
  </div>
  <div style="display:flex;align-items:center;margin-bottom:8px">
    <span style="width:12px;height:12px;border-radius:50%;background:#22C55E;
                 display:inline-block;margin-right:10px"></span>
    <span style="color:#F1F5F9">Jarang</span>
  </div>
  <div style="margin-top:10px;color:rgba(255,255,255,0.35);font-size:11px">
    Ukuran lingkaran = jumlah usaha
  </div>
</div>
"""
m.get_root().html.add_child(folium.Element(legend_html))
st_folium(m, use_container_width=True, height=520)

# ── What-If ───────────────────────────────────────────────────────────────────
st.markdown('<div class="sec-header" style="margin-top:8px">What-If Simulation</div>', unsafe_allow_html=True)
st.markdown('<p style="font-family:\'DM Sans\',sans-serif;font-size:12px;color:rgba(255,255,255,0.35);margin:-8px 0 16px">Simulasikan dampak pertumbuhan usaha dan investasi terhadap proyeksi kepadatan</p>', unsafe_allow_html=True)

base_usaha = len(filtered) / max(filtered["kecamatan"].nunique(), 1)

wc1, wc2 = st.columns(2)
with wc1:
    growth_rate = st.slider("Pertumbuhan Usaha (%)", 0, 30, 5)
with wc2:
    investasi = st.slider("Pengaruh Investasi (%)", 0, 30, 7)

proyeksi = base_usaha * (1 + growth_rate / 100) * (1 + investasi / 100)

st.markdown(f"""
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:16px 0 20px">
  <div class="kpi-card">
    <div class="kpi-label">Baseline / Kecamatan</div>
    <div class="kpi-value">{base_usaha:.0f}</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Proyeksi / Kecamatan</div>
    <div class="kpi-value">{proyeksi:.0f}</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Kenaikan</div>
    <div class="kpi-value" style="color:#86EFAC">+{proyeksi - base_usaha:.0f}</div>
  </div>
</div>
""", unsafe_allow_html=True)

if proyeksi > base_usaha * 1.5:
    st.markdown('<div class="alert-padat">Zona Ekspansi Tinggi — Butuh perencanaan infrastruktur tambahan</div>', unsafe_allow_html=True)
elif proyeksi > base_usaha * 1.2:
    st.markdown('<div class="alert-sedang">Zona Menengah — Pertumbuhan terkendali, pantau terus</div>', unsafe_allow_html=True)
else:
    st.markdown('<div class="alert-jarang">Zona Stabil — Pertumbuhan wajar</div>', unsafe_allow_html=True)

# ── Drill-down ────────────────────────────────────────────────────────────────
st.markdown('<div class="sec-header" style="margin-top:32px">Drill Down — Detail Data Usaha</div>', unsafe_allow_html=True)

show_cols = [c for c in ["nama_usaha", "nama_kategori", "kelurahan", "kecamatan",
                          "wilayah_surabaya", "zona_kepadatan", "address_full"]
             if c in filtered.columns]
drill_display = filtered[show_cols].reset_index(drop=True)
drill_display.insert(0, "No", range(1, len(drill_display) + 1))
st.dataframe(drill_display, use_container_width=True, height=380, hide_index=True)
st.markdown(f'<p style="font-family:\'DM Sans\',sans-serif;font-size:11px;color:rgba(255,255,255,0.25);margin-top:8px">Menampilkan {len(filtered):,} dari {len(df):,} total data usaha</p>', unsafe_allow_html=True)