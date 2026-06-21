# utils.py  —  satu tempat untuk CSS, filter sidebar, dan helper chart
import streamlit as st
from database import get_data

# ─────────────────────────────────────────────
#  DESIGN TOKENS
# ─────────────────────────────────────────────
ZONA_COLOR_MAP = {
    "Padat":  "#EF4444",
    "Sedang": "#F59E0B",
    "Jarang": "#22C55E",
    "Tinggi": "#EF4444",
    "Rendah": "#22C55E",
}

ZONA_ORDER = ["Padat", "Sedang", "Jarang"]

# ─────────────────────────────────────────────
#  FONT LINK  (inject via <link>, bukan @import)
# ─────────────────────────────────────────────
FONT_LINK = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@400;700;800&family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;0,9..40,700&display=swap" rel="stylesheet">
"""

# ─────────────────────────────────────────────
#  GLOBAL CSS
# ─────────────────────────────────────────────
GLOBAL_CSS = """
<style>
:root {
  --font:         'DM Sans', sans-serif;
  --font-display: 'Syne', sans-serif;
  --accent:       #3B82F6;
  --accent-soft:  rgba(59,130,246,0.12);
  --red:          #EF4444;
  --red-soft:     rgba(239,68,68,0.13);
  --amber:        #F59E0B;
  --amber-soft:   rgba(245,158,11,0.13);
  --green:        #22C55E;
  --green-soft:   rgba(34,197,94,0.13);
  --radius:       12px;
  --bg:           #0F1117;
  --surface:      #1A1D27;
  --surface2:     #1E2130;
  --border:       rgba(255,255,255,0.09);
  --text:         #F1F5F9;
  --text-muted:   #94A3B8;
  --text-label:   #64748B;
  --shadow:       0 2px 8px rgba(0,0,0,0.35);
}
html, body, [class*="css"] {
  font-family: 'DM Sans', sans-serif !important;
  color: var(--text) !important;
}
.stApp, [data-testid="stAppViewContainer"] {
  background-color: var(--bg) !important;
}
[data-testid="stMainBlockContainer"] {
    padding-top: 0 !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
}
[data-testid="stMain"], [data-testid="stMainBlockContainer"] {
  background-color: var(--bg) !important;
}
section[data-testid="stMain"] > div {
  background-color: var(--bg) !important;
}
[data-testid="stSidebarCollapseButton"] button {
  background: transparent !important;
  border: none !important;
  color: #64748B !important;
  font-family: "Material Symbols Rounded" !important;
  font-size: 1.5rem !important;
  line-height: 1 !important;
  width: 2rem !important;
  height: 2rem !important;
  padding: 0 !important;
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  cursor: pointer !important;
  transition: color 0.2s !important;
}
[data-testid="stSidebarCollapseButton"] button:hover { color: #F1F5F9 !important; }
[data-testid="stSidebarCollapseButton"] button span {
  font-family: "Material Symbols Rounded" !important;
  font-size: 1.5rem !important;
  color: inherit !important;
  line-height: 1 !important;
}
[data-testid="stSidebar"] {
  background: #0F1117 !important;
  border-right: 1px solid rgba(255,255,255,0.07) !important;
  font-family: 'DM Sans', sans-serif !important;
}
[data-testid="stSidebar"] * { color: #CBD5E1 !important; font-family: 'DM Sans', sans-serif !important; }
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] strong {
  color: #F1F5F9 !important;
  font-family: 'Syne', sans-serif !important;
  font-weight: 700 !important;
}
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stMultiSelect label,
[data-testid="stSidebar"] .stTextInput label {
  color: #94A3B8 !important; font-size: 0.76rem !important; font-weight: 600 !important;
  text-transform: uppercase; letter-spacing: 0.06em; font-family: 'DM Sans', sans-serif !important;
}
[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.08) !important; }
[data-testid="stSidebar"] [data-testid="stTextInput"] input {
  background: rgba(255,255,255,0.06) !important;
  border: 1px solid rgba(255,255,255,0.14) !important;
  border-radius: 8px !important; color: #F1F5F9 !important;
  font-size: 0.88rem !important; font-family: 'DM Sans', sans-serif !important;
}
[data-testid="stSidebar"] [data-testid="stTextInput"] input::placeholder {
  color: #64748B !important; font-family: 'DM Sans', sans-serif !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] > div {
  background: rgba(255,255,255,0.06) !important;
  border: 1px solid rgba(255,255,255,0.14) !important; border-radius: 8px !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] span {
  color: #F1F5F9 !important; font-family: 'DM Sans', sans-serif !important;
}
[data-testid="stSidebar"] [data-testid="stCaption"] p,
[data-testid="stSidebar"] .stCaption {
  color: #64748B !important; font-size: 0.75rem !important; font-family: 'DM Sans', sans-serif !important;
}
[data-testid="stSidebar"] [data-testid="stSelectbox"] label p,
[data-testid="stSidebar"] [data-testid="stSelectbox"] label {
  font-family: 'DM Sans', sans-serif !important; font-size: 0.76rem !important;
  font-weight: 600 !important; color: #94A3B8 !important;
  text-transform: uppercase !important; letter-spacing: 0.06em !important;
}
.search-result-card {
  background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.09);
  border-radius: 8px; padding: 10px 12px; margin-bottom: 8px; font-family: 'DM Sans', sans-serif;
}
.search-result-card .sn { font-size: 0.82rem; font-weight: 700; color: #F1F5F9; font-family: 'Syne', sans-serif; }
.search-result-card .sl { font-size: 0.73rem; color: #94A3B8; margin-top: 2px; font-family: 'DM Sans', sans-serif; }
[data-testid="metric-container"] {
  background: var(--surface) !important; border: 1px solid var(--border) !important;
  border-radius: var(--radius) !important; padding: 18px 22px !important;
  box-shadow: var(--shadow) !important; transition: box-shadow .2s;
}
[data-testid="metric-container"]:hover { box-shadow: 0 4px 20px rgba(59,130,246,0.18) !important; }
[data-testid="metric-container"] label {
  font-size: 0.70rem !important; color: var(--text-muted) !important; font-weight: 700 !important;
  text-transform: uppercase !important; letter-spacing: 0.08em !important; font-family: 'DM Sans', sans-serif !important;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
  font-size: 1.85rem !important; font-weight: 800 !important;
  color: var(--text) !important; font-family: 'Syne', sans-serif !important;
}
[data-testid="metric-container"] [data-testid="stMetricDelta"] {
  font-size: 0.78rem !important; color: var(--text-muted) !important; font-family: 'DM Sans', sans-serif !important;
}
h1, h2, h3, h4, h5, h6 { color: var(--text) !important; font-family: 'Syne', sans-serif !important; }
p, li, span, div { color: var(--text); font-family: 'DM Sans', sans-serif; }
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] strong,
[data-testid="stMarkdownContainer"] em { color: var(--text) !important; font-family: 'DM Sans', sans-serif !important; }
.section-header {
  display: inline-block; font-size: 0.95rem; font-weight: 700; color: var(--text) !important;
  padding-bottom: 8px; border-bottom: 3px solid var(--accent); margin-bottom: 16px;
  letter-spacing: -0.01em; font-family: 'Syne', sans-serif !important;
}
.alert-padat {
  background: var(--red-soft); border-left: 4px solid var(--red); color: #FCA5A5 !important;
  padding: 14px 18px; border-radius: var(--radius); font-weight: 600; font-size: 0.9rem;
  margin-top: 8px; font-family: 'DM Sans', sans-serif;
}
.alert-sedang {
  background: var(--amber-soft); border-left: 4px solid var(--amber); color: #FCD34D !important;
  padding: 14px 18px; border-radius: var(--radius); font-weight: 600; font-size: 0.9rem;
  margin-top: 8px; font-family: 'DM Sans', sans-serif;
}
.alert-jarang {
  background: var(--green-soft); border-left: 4px solid var(--green); color: #86EFAC !important;
  padding: 14px 18px; border-radius: var(--radius); font-weight: 600; font-size: 0.9rem;
  margin-top: 8px; font-family: 'DM Sans', sans-serif;
}
.zona-card {
  padding: 14px 18px; border-radius: var(--radius); font-weight: 600; font-size: 0.9rem;
  border-left: 4px solid; margin-bottom: 8px; font-family: 'DM Sans', sans-serif;
}
.zona-tinggi, .zona-padat { background:var(--red-soft);   color:#FCA5A5 !important; border-color:var(--red); }
.zona-sedang               { background:var(--amber-soft); color:#FCD34D !important; border-color:var(--amber); }
.zona-rendah, .zona-jarang { background:var(--green-soft); color:#86EFAC !important; border-color:var(--green); }
.zona-stat-card { background: var(--surface2); border-left: 5px solid; border-radius: var(--radius); padding: 18px 22px; }
.zona-stat-card .zs-label {
  font-size: 0.68rem; font-weight: 700; text-transform: uppercase; letter-spacing: .08em;
  color: rgba(255,255,255,0.5); margin-bottom: 6px; font-family: 'DM Sans', sans-serif;
}
.zona-stat-card .zs-number {
  font-size: 2rem; font-weight: 800; line-height: 1.1; margin-bottom: 4px; font-family: 'Syne', sans-serif;
}
.zona-stat-card .zs-sub { font-size: 0.8rem; color: rgba(255,255,255,0.55); font-family: 'DM Sans', sans-serif; }
hr { border: none !important; border-top: 1px solid rgba(255,255,255,0.07) !important; margin: 22px 0 !important; }
[data-testid="stDataFrame"] { border: 1px solid var(--border) !important; border-radius: var(--radius) !important; overflow: hidden; }
[data-testid="stDataFrame"] * { color: var(--text) !important; font-family: 'DM Sans', sans-serif !important; }
[data-testid="stExpander"] {
  border: 1px solid var(--border) !important; border-radius: var(--radius) !important; background: var(--surface) !important;
}
[data-testid="stExpander"] summary { color: var(--text) !important; font-family: 'DM Sans', sans-serif !important; }
.stCaption, [data-testid="stCaptionContainer"] p {
  color: var(--text-muted) !important; font-size: 0.78rem !important; font-family: 'DM Sans', sans-serif !important;
}
[data-baseweb="select"] > div { background: var(--surface) !important; border-color: var(--border) !important; }
[data-baseweb="select"] span { color: var(--text) !important; font-family: 'DM Sans', sans-serif !important; }
[data-testid="stSlider"] > div > div { color: var(--text) !important; }
[data-testid="stSlider"] p { color: var(--text) !important; font-family: 'DM Sans', sans-serif !important; }
.js-plotly-plot { border-radius: var(--radius); }
[data-testid="stAlert"] { background: var(--surface) !important; border-color: var(--border) !important; color: var(--text) !important; }
[data-testid="stAlert"] * { color: var(--text) !important; font-family: 'DM Sans', sans-serif !important; }
</style>
"""

# ─────────────────────────────────────────────
#  PUBLIC HELPERS
# ─────────────────────────────────────────────

def inject_css():
    st.markdown(FONT_LINK, unsafe_allow_html=True)
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


def section(title: str):
    st.markdown(f'<span class="section-header">{title}</span>', unsafe_allow_html=True)


def page_header(title: str, subtitle: str = ""):
    st.markdown(f"## {title}")
    if subtitle:
        st.caption(subtitle)
    st.divider()


def chart_layout(fig, height: int = 340):
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans, sans-serif", size=12, color="#CBD5E1"),
        margin=dict(t=30, b=10, l=10, r=10),
        height=height,
        legend=dict(orientation="h", yanchor="bottom", y=1.02,
                    bgcolor="rgba(0,0,0,0)", font=dict(size=11, color="#CBD5E1")),
    )
    fig.update_xaxes(showgrid=False, tickfont=dict(size=11, color="#94A3B8"))
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.05)", tickfont=dict(size=11, color="#94A3B8"))
    return fig


# ─────────────────────────────────────────────
#  DATA LOADING
# ─────────────────────────────────────────────

@st.cache_data(ttl=300, show_spinner="Memuat data...")
def load_data():
    try:
        return get_data()
    except Exception as e:
        st.error(f"Gagal terhubung ke database: {e}")
        return None


def ensure_data():
    if "data_full" not in st.session_state:
        df = load_data()
        if df is None or df.empty:
            st.warning("Data tidak tersedia. Periksa koneksi database.")
            st.stop()
        st.session_state["data_full"]     = df
        st.session_state["data_filtered"] = df
    return st.session_state["data_filtered"], st.session_state["data_full"]


# ─────────────────────────────────────────────
#  SIDEBAR FILTER
# ─────────────────────────────────────────────

def apply_sidebar_filter(df):
    with st.sidebar:
        st.markdown("""
        <div style="padding:18px 4px 2px;">
          <div style="font-size:1.1rem;font-weight:800;color:#F1F5F9;letter-spacing:-0.02em;font-family:'Syne',sans-serif;">
            Dashboard Surabaya
          </div>
          <div style="font-size:0.72rem;color:#64748B;margin-top:2px;font-family:'DM Sans',sans-serif;">
            Analitik Ekonomi · BPS
          </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("---")

        st.markdown("**Cari Nama Usaha**")
        search_query = st.text_input(
            label="search",
            label_visibility="collapsed",
            placeholder="Ketik nama usaha...",
            value=st.session_state.get("filter_search", ""),  # ← FIX: persist search query
            key="search_usaha_sidebar"
        )

        st.markdown("---")
        st.markdown("**Filter Data**")

        # ── Ambil nilai filter yang tersimpan dari halaman sebelumnya ──
        default_wil  = st.session_state.get("filter_wilayah",   "Semua")
        default_kec  = st.session_state.get("filter_kecamatan", "Semua")
        default_kat  = st.session_state.get("filter_kategori",  "Semua")
        default_zona = st.session_state.get("filter_zona",      "Semua")

        wil_opts = ["Semua"] + sorted(df["wilayah_surabaya"].dropna().unique().tolist())
        sel_wil  = st.selectbox(
            "Wilayah Surabaya", wil_opts,
            index=wil_opts.index(default_wil) if default_wil in wil_opts else 0,
            key="sb_wilayah"
        )

        kec_pool = (df[df["wilayah_surabaya"] == sel_wil] if sel_wil != "Semua" else df)["kecamatan"].dropna().unique()
        kec_opts = ["Semua"] + sorted(kec_pool.tolist())
        sel_kec  = st.selectbox(
            "Kecamatan", kec_opts,
            index=kec_opts.index(default_kec) if default_kec in kec_opts else 0,
            key="sb_kecamatan"
        )

        kat_opts = ["Semua"] + sorted(df["nama_kategori"].dropna().unique().tolist())
        sel_kat  = st.selectbox(
            "Kategori Usaha", kat_opts,
            index=kat_opts.index(default_kat) if default_kat in kat_opts else 0,
            key="sb_kategori"
        )

        zona_opts = ["Semua"] + sorted(df["zona_kepadatan"].dropna().unique().tolist())
        sel_zona  = st.selectbox(
            "Zona Kepadatan", zona_opts,
            index=zona_opts.index(default_zona) if default_zona in zona_opts else 0,
            key="sb_zona"
        )

        st.markdown("---")
        st.caption(f"Total record: **{len(df):,}** usaha")

    # ── Simpan pilihan ke session_state agar terbawa ke halaman lain ──
    st.session_state["filter_wilayah"]   = sel_wil
    st.session_state["filter_kecamatan"] = sel_kec
    st.session_state["filter_kategori"]  = sel_kat
    st.session_state["filter_zona"]      = sel_zona
    st.session_state["filter_search"]    = search_query  # ← FIX: simpan search query

    # ── Terapkan filter ke data ──
    filtered = df.copy()
    if search_query:
        filtered = filtered[filtered["nama_usaha"].str.contains(search_query, case=False, na=False)]
    if sel_wil  != "Semua": filtered = filtered[filtered["wilayah_surabaya"] == sel_wil]
    if sel_kec  != "Semua": filtered = filtered[filtered["kecamatan"]        == sel_kec]
    if sel_kat  != "Semua": filtered = filtered[filtered["nama_kategori"]    == sel_kat]
    if sel_zona != "Semua": filtered = filtered[filtered["zona_kepadatan"]   == sel_zona]

    if search_query:
        with st.sidebar:
            st.markdown("---")
            if len(filtered) == 0:
                st.warning("Usaha tidak ditemukan.")
            else:
                st.success(f"**{len(filtered):,}** usaha ditemukan")
                for _, row in filtered.head(8).iterrows():
                    st.markdown(
                        f'<div class="search-result-card">'
                        f'<div class="sn">{row["nama_usaha"]}</div>'
                        f'<div class="sl">{row["kelurahan"]}, {row["kecamatan"]}</div>'
                        f'<div class="sl">{row["nama_kategori"]}</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
                if len(filtered) > 8:
                    st.caption(f"...dan {len(filtered) - 8} lainnya")

    st.session_state["data_filtered"] = filtered
    return filtered