import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import folium
from streamlit_folium import st_folium
import sys, os

st.set_page_config(page_title="Peta Interaktif", layout="wide",
                   initial_sidebar_state="expanded")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import inject_css, apply_sidebar_filter, ensure_data, ZONA_COLOR_MAP
from geocoding import (
    resolve_location, reverse_geocode, refilter_matched_rows,
    kecamatan_within_radius, resolve_info_kec,
    # ↓ 4 fungsi baru yang dipindah dari halaman ini ke geocoding.py
    build_agg_kecamatan, resolve_map_view,
    detect_kecamatan_click, detect_empty_click,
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
.kpi-label {
    font-family: 'DM Sans', sans-serif; font-size: 11px; font-weight: 500;
    letter-spacing: 0.06em; text-transform: uppercase;
    color: rgba(255,255,255,0.38); margin-bottom: 6px;
}
.meta-bar {
    font-family: 'DM Sans', sans-serif; font-size: 13px;
    color: rgba(255,255,255,0.4); font-weight: 300; margin: -24px 0 24px;
}
.meta-bar strong { color: rgba(255,255,255,0.75); font-weight: 500; }
.search-hint {
    font-family: 'DM Sans', sans-serif; font-size: 11.5px;
    color: rgba(255,255,255,0.32); font-weight: 300; margin: -8px 0 18px;
}
</style>
""", unsafe_allow_html=True)

_, df = ensure_data()
filtered = apply_sidebar_filter(df)

# ── Agregasi per kecamatan (dipindah ke geocoding.build_agg_kecamatan) ────────
agg_kec = build_agg_kecamatan(filtered)

ZONA_CFG = {
    "Padat":  {"hex": "#EF4444"},
    "Sedang": {"hex": "#F59E0B"},
    "Jarang": {"hex": "#22C55E"},
}

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("---")
    tile_style = st.selectbox(
        "Gaya Peta",
        ["CartoDB dark_matter", "CartoDB positron", "OpenStreetMap"],
        key="tile_style_peta"
    )

    active_kec = st.session_state.get("click_result_kec") or st.session_state.get("geocode_result")
    if active_kec:
        st.markdown("---")
        if st.session_state.get("click_result_kec"):
            kec_aktif_nama = st.session_state["click_result_kec"]["kecamatan"]
        else:
            geo = st.session_state.get("geocode_result", {})
            kec_aktif_nama = geo.get("display_name", "—")[:40]

        st.markdown(
            f'<div style="font-family:\'DM Sans\',sans-serif;font-size:11px;'
            f'color:rgba(255,255,255,0.4);margin-bottom:8px;">'
            f'Filter aktif: <b style="color:rgba(255,255,255,0.75)">{kec_aktif_nama}</b></div>',
            unsafe_allow_html=True
        )
        if st.button("✕ Tampilkan Semua Kecamatan", key="btn_reset_sidebar", use_container_width=True):
            st.session_state.pop("click_result_kec", None)
            st.session_state.pop("geocode_result",   None)
            st.session_state.pop("click_result",     None)
            st.rerun()

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="page-eyebrow">Berbasis Data BPS Kota Surabaya</div>
<div class="page-title">Peta Interaktif Zona Kepadatan Usaha</div>
<div class="page-caption">Sebaran usaha per kecamatan berdasarkan zona kepadatan di Kota Surabaya</div>
""", unsafe_allow_html=True)

st.markdown(
    f'<div class="meta-bar"><strong>{agg_kec["kecamatan"].nunique()}</strong> kecamatan &nbsp;·&nbsp; '
    f'<strong>{len(filtered):,}</strong> usaha ditampilkan</div>',
    unsafe_allow_html=True
)

# ── Pencarian Alamat / Koordinat ──────────────────────────────────────────────
st.markdown('<div class="sec-header">Cari Alamat atau Koordinat di Peta</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="search-hint">Ketik alamat (contoh: Jl. Tunjungan, Surabaya) atau koordinat '
    '(contoh: -7.3308, 112.7582), lalu tekan Enter.</div>',
    unsafe_allow_html=True
)

with st.form(key="search_form", clear_on_submit=False):
    address_query = st.text_input(
        "Cari Alamat", label_visibility="collapsed",
        placeholder="Contoh: Jl. Tunjungan, Surabaya  —  atau  —  -7.3308, 112.7582",
        key="address_search_input"
    )
    st.markdown("<style>div[data-testid='stFormSubmitButton']{display:none;}</style>", unsafe_allow_html=True)
    search_clicked = st.form_submit_button("Cari Lokasi")

if search_clicked:
    if address_query.strip():
        with st.spinner("Mencari di database dan Nominatim..."):
            result = resolve_location(address_query, filtered)
        st.session_state["geocode_result"] = result
        st.session_state["geocode_query"]  = address_query.strip()
        st.session_state.pop("click_result",     None)
        st.session_state.pop("click_result_kec", None)
        st.session_state["scroll_to_table"] = True
        if result is None:
            st.warning("Lokasi tidak ditemukan. Coba kata kunci alamat lain atau format koordinat 'lat, lon'.")
    else:
        st.session_state["geocode_result"] = None
        st.session_state.pop("geocode_query", None)

geocode_result = st.session_state.get("geocode_result")

# Re-filter matched_rows terhadap filter sidebar terbaru
if geocode_result and geocode_result.get("source") == "database":
    geocode_result = dict(geocode_result)
    geocode_result["matched_rows"] = refilter_matched_rows(
        geocode_result.get("matched_rows"), filtered
    )

if geocode_result:
    label = "Ditemukan di database" if geocode_result.get("source") == "database" else "Lokasi ditemukan"
    st.success(f"{label}: {geocode_result['display_name']}")

# ── Peta ──────────────────────────────────────────────────────────────────────
click_result = st.session_state.get("click_result")

# Center & zoom ditentukan oleh geocoding.resolve_map_view()
map_center, map_zoom = resolve_map_view(geocode_result, click_result)

m = folium.Map(location=map_center, zoom_start=map_zoom, tiles=tile_style)

# Marker lingkaran kecamatan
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
                f'<div style="font-family:\'DM Sans\',sans-serif;min-width:200px;'
                f'background:#1E2130;color:#F1F5F9;padding:10px;border-radius:8px">'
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
            tooltip=f'{r["kecamatan"]} — {r["jumlah_usaha"]:,} usaha ({zona_name}) — klik untuk lihat daftar usaha'
        ).add_to(m)
        folium.Marker(
            location=[r["latitude"], r["longitude"]],
            icon=folium.DivIcon(
                html=f'<div style="font-size:10px;font-weight:600;color:#F1F5F9;'
                     f'white-space:nowrap;text-shadow:0 0 4px #000,0 0 4px #000">'
                     f'{r["kecamatan"]}</div>',
                icon_size=(120, 20), icon_anchor=(60, -8))
        ).add_to(m)

# Marker hasil pencarian form
if geocode_result:
    folium.Marker(
        location=[geocode_result["lat"], geocode_result["lon"]],
        icon=folium.Icon(color="blue", icon="map-pin", prefix="fa"),
        popup=folium.Popup(
            f'<div style="font-family:\'DM Sans\',sans-serif;min-width:220px;'
            f'background:#1E2130;color:#F1F5F9;padding:10px;border-radius:8px">'
            f'<b style="font-size:13px;font-family:\'Syne\',sans-serif">Hasil Pencarian</b>'
            f'<hr style="margin:6px 0;border-color:rgba(255,255,255,0.1)">'
            f'<span style="font-size:12px">{geocode_result["display_name"]}</span></div>',
            max_width=280
        ),
        tooltip="Lokasi hasil pencarian alamat"
    ).add_to(m)

    matched_rows_for_map = geocode_result.get("matched_rows")
    if matched_rows_for_map is not None and not matched_rows_for_map.empty:
        for _, ur in matched_rows_for_map.iterrows():
            zona_name_u = ur.get("zona_kepadatan", "Sedang")
            cfg_u = ZONA_CFG.get(zona_name_u, {"hex": "#94A3B8"})
            folium.CircleMarker(
                location=[ur["latitude"], ur["longitude"]],
                radius=8, color=cfg_u["hex"], fill=True, fill_color=cfg_u["hex"],
                fill_opacity=0.9, weight=2,
                popup=folium.Popup(
                    f'<div style="font-family:\'DM Sans\',sans-serif;min-width:200px;'
                    f'background:#1E2130;color:#F1F5F9;padding:10px;border-radius:8px">'
                    f'<b style="font-size:13px;font-family:\'Syne\',sans-serif">{ur["nama_usaha"]}</b>'
                    f'<hr style="margin:6px 0;border-color:rgba(255,255,255,0.1)">'
                    f'<span style="color:rgba(255,255,255,0.5);font-size:11px">Kategori</span><br>'
                    f'<span style="font-size:12px">{ur["nama_kategori"]}</span><br><br>'
                    f'<span style="color:rgba(255,255,255,0.5);font-size:11px">Alamat</span><br>'
                    f'<span style="font-size:12px">{ur["address_full"]}</span><br><br>'
                    f'<span style="display:inline-block;background:{cfg_u["hex"]};color:white;'
                    f'padding:2px 10px;border-radius:12px;font-size:11px;font-weight:600">'
                    f'Zona {zona_name_u}</span></div>', max_width=260),
                tooltip=f'{ur["nama_usaha"]} ({zona_name_u})'
            ).add_to(m)

# Marker titik klik kosong
if click_result and click_result.get("source") == "nominatim":
    folium.Marker(
        location=[click_result["lat"], click_result["lon"]],
        icon=folium.Icon(color="red", icon="map-marker", prefix="fa"),
        popup=folium.Popup(
            f'<div style="font-family:\'DM Sans\',sans-serif;min-width:220px;'
            f'background:#1E2130;color:#F1F5F9;padding:10px;border-radius:8px">'
            f'<b style="font-size:13px;font-family:\'Syne\',sans-serif">📍 Titik Diklik</b>'
            f'<hr style="margin:6px 0;border-color:rgba(255,255,255,0.1)">'
            f'<span style="font-size:12px">{click_result["display_name"]}</span></div>',
            max_width=280
        ),
        tooltip="📍 Titik yang diklik"
    ).add_to(m)

legend_html = """
<div style="position:fixed;bottom:40px;left:40px;z-index:1000;
    background:#1E2130;border-radius:12px;padding:14px 18px;
    border:1px solid rgba(255,255,255,0.1);
    box-shadow:0 4px 20px rgba(0,0,0,0.4);
    font-family:'DM Sans',sans-serif;font-size:13px;min-width:190px;">
  <div style="font-family:'Syne',sans-serif;font-weight:700;font-size:14px;
              margin-bottom:12px;color:#FFFFFF">Zona Kepadatan</div>
  <div style="display:flex;align-items:center;margin-bottom:8px">
    <span style="width:12px;height:12px;border-radius:50%;background:#EF4444;
                 display:inline-block;margin-right:10px;flex-shrink:0"></span>
    <span style="color:#F1F5F9">Padat</span>
  </div>
  <div style="display:flex;align-items:center;margin-bottom:8px">
    <span style="width:12px;height:12px;border-radius:50%;background:#F59E0B;
                 display:inline-block;margin-right:10px;flex-shrink:0"></span>
    <span style="color:#F1F5F9">Sedang</span>
  </div>
  <div style="display:flex;align-items:center;margin-bottom:8px">
    <span style="width:12px;height:12px;border-radius:50%;background:#22C55E;
                 display:inline-block;margin-right:10px;flex-shrink:0"></span>
    <span style="color:#F1F5F9">Jarang</span>
  </div>
  <div style="margin-top:10px;color:rgba(255,255,255,0.35);font-size:11px">
    Ukuran lingkaran = jumlah usaha · Klik lingkaran kecamatan untuk lihat daftar usaha
  </div>
</div>
"""
m.get_root().html.add_child(folium.Element(legend_html))

if geocode_result and geocode_result.get("source") == "database":
    mr = geocode_result.get("matched_rows")
    if mr is not None and len(mr) > 1:
        bounds = [[mr["latitude"].min(), mr["longitude"].min()],
                  [mr["latitude"].max(), mr["longitude"].max()]]
        m.fit_bounds(bounds, padding=(40, 40))

map_data = st_folium(
    m, use_container_width=True, height=580, key="peta_interaktif",
    returned_objects=["last_clicked", "last_object_clicked"]
)

# ── Deteksi klik peta (dipindah ke geocoding.detect_*) ───────────────────────
raw_object_click = map_data.get("last_object_clicked") if map_data else None
raw_click        = map_data.get("last_clicked")        if map_data else None

# Klik pada bulatan kecamatan
kec_diklik = detect_kecamatan_click(raw_object_click, agg_kec)
if kec_diklik:
    st.rerun()

# Klik di area kosong (hanya jika bukan klik kecamatan)
if not kec_diklik:
    if detect_empty_click(raw_click):
        st.rerun()

click_result_kec = st.session_state.get("click_result_kec")

# ── Hasil klik area kosong — usaha terdekat ───────────────────────────────────
if click_result:
    st.markdown('<div class="sec-header" style="margin-top:28px">Usaha Terdekat dari Titik Diklik</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div style="background:rgba(239,68,68,0.08);border-left:3px solid #EF4444;'
        f'border-radius:10px;padding:10px 16px;margin-bottom:14px;'
        f'font-family:\'DM Sans\',sans-serif;font-size:12px;color:#FCA5A5">'
        f'📍 <b>{click_result["display_name"][:150]}{"..." if len(click_result["display_name"]) > 150 else ""}</b>'
        f'</div>', unsafe_allow_html=True
    )

    radius_click_km = st.slider("Radius pencarian (km)", 0.5, 5.0, 1.0, 0.5, key="radius_click")

    kec_dist_click = kecamatan_within_radius(
        click_result["lat"], click_result["lon"], agg_kec, radius_click_km
    )
    nearby_click = filtered.merge(
        kec_dist_click[["kecamatan", "jarak_km"]], on="kecamatan", how="inner"
    ).sort_values("jarak_km")

    if nearby_click.empty:
        st.info("Tidak ada usaha dalam radius tersebut.")
    else:
        display_click = (
            nearby_click[["nama_usaha", "nama_kategori", "kecamatan", "zona_kepadatan", "jarak_km"]]
            .assign(**{"jarak ke kecamatan (km)": lambda d: d["jarak_km"].round(2)})
            .drop(columns=["jarak_km"])
            .reset_index(drop=True)
        )
        st.dataframe(display_click, use_container_width=True, height=340, hide_index=True)

    if st.button("✕ Reset Titik Klik", key="btn_reset_click"):
        st.session_state.pop("click_result", None)
        st.rerun()

# ── Hasil pencarian form ───────────────────────────────────────────────────────
if geocode_result and geocode_result.get("source") == "database":
    matched_rows = geocode_result.get("matched_rows")
    st.markdown('<div class="sec-header">Usaha Ditemukan di Lokasi Ini</div>', unsafe_allow_html=True)
    if matched_rows is not None and not matched_rows.empty:
        st.markdown(
            f'<div class="meta-bar" style="margin:-8px 0 14px">'
            f'<strong>{len(matched_rows):,}</strong> usaha ditemukan (sesuai filter sidebar aktif)</div>',
            unsafe_allow_html=True
        )
        st.dataframe(
            matched_rows[["nama_usaha", "nama_kategori", "kecamatan", "zona_kepadatan", "address_full"]]
            .reset_index(drop=True),
            use_container_width=True, hide_index=True
        )
    else:
        st.info("Tidak ada usaha yang cocok dengan filter sidebar saat ini.")

# ── Info Kecamatan ─────────────────────────────────────────────────────────────
info_kec, info_kec_reset_key = resolve_info_kec(click_result_kec, geocode_result, agg_kec)

st.markdown('<div style="margin-top:32px"></div>', unsafe_allow_html=True)

ringkasan_judul = (
    f'Info Kecamatan — {info_kec["kecamatan"]}' if info_kec is not None
    else "Ringkasan Zona dari Data Ditampilkan"
)
st.markdown(f'<div class="sec-header">{ringkasan_judul}</div>', unsafe_allow_html=True)

if info_kec is not None:
    if st.button("✕ Tampilkan Semua Kecamatan", key="btn_reset_main", use_container_width=True):
        st.session_state.pop(info_kec_reset_key, None)
        st.session_state.pop("geocode_query",    None)
        st.rerun()

# ── KPI Cards ──────────────────────────────────────────────────────────────────
if info_kec is not None:
    zona_cfg_info = ZONA_CFG.get(info_kec["zona_dominan"], {"hex": "#94A3B8"})
    col1, col2, col3 = st.columns(3)
    col1.markdown(
        f'<div style="background:rgba(255,255,255,0.04);border:0.5px solid rgba(255,255,255,0.09);'
        f'border-left:3px solid #60A5FA;border-radius:14px;padding:18px 20px;">'
        f'  <div class="kpi-label">Wilayah</div>'
        f'  <div style="font-family:\'Syne\',sans-serif;font-size:1.4rem;font-weight:800;'
        f'color:#FFFFFF;line-height:1.15;margin-bottom:6px;">{info_kec["kecamatan"]}</div>'
        f'  <div style="font-family:\'DM Sans\',sans-serif;font-size:12px;color:rgba(255,255,255,0.4);">'
        f'{info_kec["wilayah"]}</div>'
        f'</div>', unsafe_allow_html=True
    )
    col2.markdown(
        f'<div style="background:rgba(255,255,255,0.04);border:0.5px solid rgba(255,255,255,0.09);'
        f'border-left:3px solid {zona_cfg_info["hex"]};border-radius:14px;padding:18px 20px;">'
        f'  <div class="kpi-label">Total Usaha</div>'
        f'  <div style="font-family:\'Syne\',sans-serif;font-size:1.9rem;font-weight:800;'
        f'color:{zona_cfg_info["hex"]};line-height:1;margin-bottom:6px;">{info_kec["jumlah_usaha"]:,}</div>'
        f'  <div style="font-family:\'DM Sans\',sans-serif;font-size:12px;color:rgba(255,255,255,0.4);">'
        f'Zona {info_kec["zona_dominan"]} (dominan)</div>'
        f'</div>', unsafe_allow_html=True
    )
    col3.markdown(
        f'<div style="background:rgba(255,255,255,0.04);border:0.5px solid rgba(255,255,255,0.09);'
        f'border-left:3px solid #A78BFA;border-radius:14px;padding:18px 20px;">'
        f'  <div class="kpi-label">Top Kategori</div>'
        f'  <div style="font-family:\'Syne\',sans-serif;font-size:1.05rem;font-weight:700;'
        f'color:#FFFFFF;line-height:1.3;margin-bottom:6px;">{info_kec["kategori_list"]}</div>'
        f'  <div style="font-family:\'DM Sans\',sans-serif;font-size:12px;color:rgba(255,255,255,0.4);">'
        f'berdasarkan jumlah usaha</div>'
        f'</div>', unsafe_allow_html=True
    )
else:
    zona_summary = (
        filtered.groupby("zona_kepadatan")
        .agg(jumlah=("nama_usaha", "count"), kecamatan=("kecamatan", "nunique"))
        .reset_index()
        .rename(columns={"zona_kepadatan": "Zona", "jumlah": "Jumlah Usaha", "kecamatan": "Kecamatan"})
    )
    zona_summary = (
        pd.DataFrame({"Zona": ["Padat", "Sedang", "Jarang"]})
        .merge(zona_summary, on="Zona", how="left")
        .fillna({"Jumlah Usaha": 0, "Kecamatan": 0})
    )
    zona_summary["Jumlah Usaha"] = zona_summary["Jumlah Usaha"].astype(int)
    zona_summary["Kecamatan"]    = zona_summary["Kecamatan"].astype(int)

    col1, col2, col3 = st.columns(3)
    for i, (_, row) in enumerate(zona_summary.iterrows()):
        cfg = ZONA_CFG.get(row["Zona"], {"hex": "#94A3B8"})
        [col1, col2, col3][i].markdown(
            f'<div style="background:rgba(255,255,255,0.04);border:0.5px solid rgba(255,255,255,0.09);'
            f'border-left:3px solid {cfg["hex"]};border-radius:14px;padding:18px 20px;">'
            f'  <div class="kpi-label">Zona {row["Zona"]}</div>'
            f'  <div style="font-family:\'Syne\',sans-serif;font-size:1.9rem;font-weight:800;'
            f'color:{cfg["hex"]};line-height:1;margin-bottom:6px;">{row["Jumlah Usaha"]:,}</div>'
            f'  <div style="font-family:\'DM Sans\',sans-serif;font-size:12px;color:rgba(255,255,255,0.4);">'
            f'{row["Kecamatan"]} kecamatan</div>'
            f'</div>', unsafe_allow_html=True
        )

# ── Tabel Seluruh Usaha ────────────────────────────────────────────────────────
st.markdown('<div id="tabel-detail-usaha"></div>', unsafe_allow_html=True)

if info_kec is not None:
    tabel_judul  = f'Daftar Usaha — Kecamatan {info_kec["kecamatan"]}'
    tabel_sumber = filtered[filtered["kecamatan"] == info_kec["kecamatan"]]
else:
    tabel_judul  = "Daftar Seluruh Usaha (Sesuai Filter)"
    tabel_sumber = filtered

st.markdown(f'<div class="sec-header" style="margin-top:32px">{tabel_judul}</div>', unsafe_allow_html=True)

if info_kec is not None:
    st.markdown(
        f'<div class="meta-bar" style="margin:-8px 0 14px">'
        f'<strong>{len(tabel_sumber):,}</strong> usaha ditampilkan (sesuai filter aktif)</div>',
        unsafe_allow_html=True
    )
else:
    st.markdown(
        f'<div class="meta-bar" style="margin:-8px 0 14px">'
        f'Menampilkan <strong>{len(tabel_sumber):,}</strong> usaha sesuai filter yang aktif di sidebar '
        f'&nbsp;·&nbsp; klik bulatan kecamatan di peta untuk memfilter tabel ini</div>',
        unsafe_allow_html=True
    )

kolom_tabel_penuh = [c for c in
    ["nama_usaha", "nama_kategori", "kecamatan", "wilayah_surabaya", "zona_kepadatan", "address_full"]
    if c in tabel_sumber.columns
]

if tabel_sumber.empty:
    st.info("Tidak ada usaha untuk ditampilkan dengan filter saat ini.")
else:
    st.dataframe(
        tabel_sumber[kolom_tabel_penuh].reset_index(drop=True),
        use_container_width=True, height=420, hide_index=True
    )

# ── Auto-scroll ke tabel ───────────────────────────────────────────────────────
if st.session_state.get("scroll_to_table"):
    st.session_state["scroll_to_table"] = False
    components.html(
        """
        <script>
            (function() {
                let attempts = 0;
                const maxAttempts = 20;
                const tryScroll = () => {
                    const target = window.parent.document.getElementById("tabel-detail-usaha");
                    if (target) {
                        target.scrollIntoView({behavior: "smooth", block: "start"});
                    } else if (attempts < maxAttempts) {
                        attempts++;
                        setTimeout(tryScroll, 100);
                    }
                };
                tryScroll();
            })();
        </script>
        """,
        height=0,
    )