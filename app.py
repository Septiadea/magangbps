import streamlit as st

st.set_page_config(
    page_title="Dashboard Analitik Ekonomi Surabaya",
    layout="wide",
    initial_sidebar_state="expanded"
)

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import inject_css
inject_css()

st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@400;700;800&family=DM+Sans:wght@300;400;500&display=swap" rel="stylesheet">
<link href="https://cdn.jsdelivr.net/npm/@tabler/icons-webfont@latest/tabler-icons.min.css" rel="stylesheet">

<style>
.landing-wrap {
    padding: 72px 0px;
}
.eyebrow {
    font-family: 'DM Sans', sans-serif; font-size: 11px; font-weight: 500;
    letter-spacing: 0.12em; text-transform: uppercase; color: rgba(255,255,255,0.45);
    display: flex; align-items: center; gap: 8px; margin-bottom: 24px;
}
.eyebrow::before {
    content: ''; display: inline-block; width: 28px; height: 1px;
    background: rgba(255,255,255,0.3);
}
.main-title {
    font-family: 'Syne', sans-serif; font-size: 3.6rem; font-weight: 800;
    line-height: 1.06; letter-spacing: -0.04em; color: #FFFFFF; margin: 0 0 20px;
}
.subtitle {
    font-family: 'DM Sans', sans-serif; font-size: 1.05rem;
    color: rgba(255,255,255,0.5); font-weight: 300; margin: 0 0 48px; line-height: 1.7;
}
.divider {
    width: 48px; height: 3px; background: rgba(255,255,255,0.12);
    margin-bottom: 48px; border-radius: 2px;
}
.menu-grid {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 12px;
}
.menu-card {
    background: rgba(255,255,255,0.05); border: 0.5px solid rgba(255,255,255,0.1);
    border-radius: 14px; padding: 20px 16px;
    transition: background 0.15s, border-color 0.15s;
}
.menu-card:hover { background: rgba(255,255,255,0.09); border-color: rgba(255,255,255,0.2); }
.menu-card .icon { font-size: 20px; color: rgba(255,255,255,0.4); margin-bottom: 14px; }
.menu-card .label {
    font-family: 'DM Sans', sans-serif; font-size: 13px;
    font-weight: 500; color: #FFFFFF; line-height: 1.35;
}
.menu-card .desc {
    font-family: 'DM Sans', sans-serif; font-size: 11px;
    color: rgba(255,255,255,0.4); margin-top: 4px; line-height: 1.5;
}
.hint {
    margin-top: 32px; font-family: 'DM Sans', sans-serif; font-size: 12px;
    color: rgba(255,255,255,0.3); display: flex; align-items: center; gap: 6px;
}
</style>

<div class="landing-wrap">
  <div class="eyebrow">Berbasis Data BPS Kota Surabaya</div>
  <div class="main-title">Dashboard<br>Analitik<br>Ekonomi</div>
  <div class="subtitle">Eksplorasi data ekonomi Kota Surabaya<br>secara interaktif dan terstruktur.</div>
  <div class="divider"></div>
  <div class="menu-grid">
    <div class="menu-card">
      <div class="icon"><i class="ti ti-layout-dashboard"></i></div>
      <div class="label">Executive Dashboard</div>
      <div class="desc">Ringkasan indikator utama</div>
    </div>
    <div class="menu-card">
      <div class="icon"><i class="ti ti-map-pin"></i></div>
      <div class="label">Analisis Wilayah</div>
      <div class="desc">Perbandingan antar kecamatan</div>
    </div>
    <div class="menu-card">
      <div class="icon"><i class="ti ti-chart-pie"></i></div>
      <div class="label">Analisis Kategori</div>
      <div class="desc">Breakdown per sektor</div>
    </div>
    <div class="menu-card">
      <div class="icon"><i class="ti ti-map-2"></i></div>
      <div class="label">Peta Interaktif</div>
      <div class="desc">Visualisasi spasial data</div>
    </div>
    <div class="menu-card">
      <div class="icon"><i class="ti ti-adjustments-horizontal"></i></div>
      <div class="label">What-If Analysis</div>
      <div class="desc">Simulasi skenario ekonomi</div>
    </div>
  </div>
  <div class="hint">
    <i class="ti ti-arrow-left"></i>
    Pilih menu di sidebar untuk memulai
  </div>
</div>
""", unsafe_allow_html=True)