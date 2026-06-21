# geocoding.py — integrasi Nominatim (OpenStreetMap) sebagai Web-GIS API
import math
import re
import requests
import pandas as pd
import streamlit as st

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
USER_AGENT = "SurabayaDataValidation/1.0 (research)"

# Batas wajar koordinat Kota Surabaya & sekitarnya
SURABAYA_LAT_RANGE = (-7.45, -7.05)
SURABAYA_LON_RANGE = (112.55, 112.95)


# ══════════════════════════════════════════════════════════════════════════════
# BAGIAN 1 — Nominatim API
# ══════════════════════════════════════════════════════════════════════════════

@st.cache_data(ttl=3600, show_spinner=False)
def geocode_address(query: str):
    """Teks alamat → koordinat (lat, lon) lewat Nominatim. Di-cache 1 jam."""
    if not query or not query.strip():
        return None
    params = {
        "q": f"{query}, Surabaya, Jawa Timur, Indonesia",
        "format": "json",
        "limit": 1,
        "addressdetails": 1,
        "viewbox": "112.60,-7.15,112.85,-7.40",
    }
    headers = {"User-Agent": USER_AGENT}
    try:
        resp = requests.get(NOMINATIM_URL, params=params, headers=headers, timeout=10)
        resp.raise_for_status()
        results = resp.json()
    except requests.exceptions.RequestException:
        return None
    if not results:
        return None
    r = results[0]
    return {
        "lat": float(r["lat"]),
        "lon": float(r["lon"]),
        "display_name": r.get("display_name", query),
    }


@st.cache_data(ttl=3600, show_spinner=False)
def reverse_geocode(lat: float, lon: float):
    """Koordinat (lat, lon) → nama alamat lewat Nominatim Reverse Geocoding."""
    url = "https://nominatim.openstreetmap.org/reverse"
    params = {"lat": lat, "lon": lon, "format": "json", "zoom": 18, "addressdetails": 1}
    headers = {"User-Agent": USER_AGENT}
    try:
        resp = requests.get(url, params=params, headers=headers, timeout=10)
        resp.raise_for_status()
        data = resp.json()
    except requests.exceptions.RequestException:
        return None
    if not data or "lat" not in data:
        return None
    return {
        "lat": float(data["lat"]),
        "lon": float(data["lon"]),
        "display_name": data.get("display_name", f"{lat}, {lon}"),
    }


# ══════════════════════════════════════════════════════════════════════════════
# BAGIAN 2 — Parsing & pencarian database
# ══════════════════════════════════════════════════════════════════════════════

def parse_coordinates(text: str):
    """
    Deteksi apakah teks berupa "lat, lon" atau "lat lon".
    Kembalikan tuple (lat, lon) jika cocok, atau None.
    """
    if not text:
        return None
    text = text.strip()
    pattern = r"^\s*(-?\d{1,2}(?:\.\d+)?)\s*[, ]\s*(-?\d{1,3}(?:\.\d+)?)\s*$"
    match = re.match(pattern, text)
    if not match:
        return None
    lat, lon = float(match.group(1)), float(match.group(2))
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return None
    return lat, lon


def find_exact_match_in_db(query: str, df, coord_tolerance: float = 1e-6):
    """
    Cari kecocokan di dataframe usaha sebelum memanggil Nominatim.
    - Koordinat  → cocokkan PERSIS ke kolom latitude/longitude.
    - Teks       → cocokkan SUBSTRING ke nama_usaha ATAU address_full.
    Kembalikan dict hasil atau None.
    """
    if df is None or df.empty or not query or not query.strip():
        return None
    coords = parse_coordinates(query)
    if coords is not None:
        lat, lon = coords
        matched = df[
            (df["latitude"].sub(lat).abs() <= coord_tolerance) &
            (df["longitude"].sub(lon).abs() <= coord_tolerance)
        ]
    else:
        q = query.strip().lower()
        matched = df[
            df["nama_usaha"].str.lower().str.contains(q, regex=False, na=False) |
            df["address_full"].str.lower().str.contains(q, regex=False, na=False)
        ]
    if matched.empty:
        return None
    center_lat = float(matched["latitude"].mean())
    center_lon = float(matched["longitude"].mean())
    first = matched.iloc[0]
    display_name = (
        f'{first["nama_usaha"]} — {first["address_full"]}'
        if len(matched) == 1
        else f'{len(matched)} usaha ditemukan untuk "{query.strip()}"'
    )
    return {
        "lat": center_lat,
        "lon": center_lon,
        "display_name": display_name,
        "source": "database",
        "matched_rows": matched,
    }


def resolve_location(query: str, df=None):
    """
    Fungsi terpadu pencarian lokasi. Urutan:
      1. Cek database (find_exact_match_in_db).
      2. Fallback ke Nominatim (reverse_geocode jika koordinat, geocode_address jika teks).
    Kembalikan dict {"lat","lon","display_name","source",...} atau None.
    """
    if not query or not query.strip():
        return None
    db_result = find_exact_match_in_db(query, df)
    if db_result is not None:
        return db_result
    coords = parse_coordinates(query)
    if coords is not None:
        lat, lon = coords
        result = reverse_geocode(lat, lon)
        if result is not None:
            result["source"] = "nominatim"
            return result
        return {"lat": lat, "lon": lon, "display_name": f"Koordinat {lat}, {lon}", "source": "nominatim"}
    result = geocode_address(query)
    if result is not None:
        result["source"] = "nominatim"
    return result


def refilter_matched_rows(matched_rows, filtered):
    """
    Saring ulang matched_rows terhadap dataframe filtered terbaru
    berdasarkan kombinasi nama_usaha + address_full.
    """
    if matched_rows is None or matched_rows.empty:
        return matched_rows
    kunci_lama = matched_rows[["nama_usaha", "address_full"]].drop_duplicates()
    return filtered.merge(kunci_lama, on=["nama_usaha", "address_full"], how="inner")


# ══════════════════════════════════════════════════════════════════════════════
# BAGIAN 3 — Kalkulasi jarak & kecamatan
# ══════════════════════════════════════════════════════════════════════════════

def haversine_km(lat1, lon1, lat2, lon2):
    """Jarak antara dua titik koordinat (km), formula Haversine."""
    R = 6371
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi    = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def nearest_kecamatan(lat, lon, agg_kec, max_jarak_km=None):
    """
    Cari baris kecamatan terdekat dari (lat, lon) di agg_kec.
    Jika max_jarak_km diisi dan jarak > nilai itu, kembalikan None.
    """
    tmp = agg_kec.copy()
    tmp["_jarak_km"] = tmp.apply(
        lambda row: haversine_km(lat, lon, row["latitude"], row["longitude"]), axis=1
    )
    nearest = tmp.loc[tmp["_jarak_km"].idxmin()]
    if max_jarak_km is not None and nearest["_jarak_km"] > max_jarak_km:
        return None
    return nearest


def kecamatan_within_radius(lat, lon, agg_kec, radius_km):
    """
    Daftar kecamatan dalam radius_km dari (lat, lon), diurutkan terdekat.
    Kembalikan dataframe agg_kec + kolom "jarak_km".
    """
    tmp = agg_kec.copy()
    tmp["jarak_km"] = tmp.apply(
        lambda row: haversine_km(lat, lon, row["latitude"], row["longitude"]), axis=1
    )
    return tmp[tmp["jarak_km"] <= radius_km].sort_values("jarak_km")


def resolve_info_kec(click_result_kec, geocode_result, agg_kec):
    """
    Tentukan baris kecamatan (dari agg_kec) yang relevan untuk card
    "Info Kecamatan" dan key session_state yang harus dihapus saat reset.

    Prioritas:
      1. click_result_kec  (klik bulatan kecamatan di peta)
      2. geocode_result source="database"  (kecamatan terbanyak di matched_rows)
      3. geocode_result source="nominatim" (kecamatan terdekat dari titik geocode)

    Kembalikan (info_kec: Series | None, reset_key: str | None).
    """
    if click_result_kec:
        df_match = agg_kec[agg_kec["kecamatan"] == click_result_kec["kecamatan"]]
        return (df_match.iloc[0] if not df_match.empty else None), "click_result_kec"

    if geocode_result:
        if geocode_result.get("source") == "database":
            mr = geocode_result.get("matched_rows")
            info_kec = None
            if mr is not None and not mr.empty:
                kec_terpilih = mr["kecamatan"].value_counts().idxmax()
                df_match = agg_kec[agg_kec["kecamatan"] == kec_terpilih]
                info_kec = df_match.iloc[0] if not df_match.empty else None
        else:
            info_kec = nearest_kecamatan(geocode_result["lat"], geocode_result["lon"], agg_kec)
        return info_kec, "geocode_result"

    return None, None


# ══════════════════════════════════════════════════════════════════════════════
# BAGIAN 4 — Helper yang dipindah dari Peta_Interaktif.py
# ══════════════════════════════════════════════════════════════════════════════

def build_agg_kecamatan(filtered: pd.DataFrame) -> pd.DataFrame:
    """
    Agregasi dataframe usaha per kecamatan.

    Menghasilkan satu baris per kecamatan dengan kolom:
      kecamatan, jumlah_usaha, zona_dominan, kategori_list,
      wilayah, latitude (rata-rata), longitude (rata-rata).

    Baris dengan latitude/longitude NaN (kecamatan tanpa koordinat) dibuang
    agar tidak menyebabkan error saat diplot ke peta.
    """
    return (
        filtered.groupby("kecamatan")
        .agg(
            jumlah_usaha=("nama_usaha",      "count"),
            zona_dominan=("zona_kepadatan",  lambda x: x.value_counts().idxmax()),
            kategori_list=("nama_kategori",  lambda x: ", ".join(x.value_counts().head(3).index.tolist())),
            wilayah=("wilayah_surabaya",     "first"),
            latitude=("latitude",            "mean"),
            longitude=("longitude",          "mean"),
        )
        .reset_index()
        .dropna(subset=["latitude", "longitude"])
    )


def resolve_map_view(geocode_result, click_result,
                     default_center=None, default_zoom=12):
    """
    Tentukan center & zoom peta berdasarkan state aktif.

    Prioritas (tertinggi → terendah):
      1. click_result        (klik area kosong / reverse geocode)
      2. geocode_result      (hasil form pencarian)
      3. default_center      (fallback: pusat Surabaya [-7.28, 112.74])

    Kembalikan tuple (center: [lat, lon], zoom: int).
    """
    if default_center is None:
        default_center = [-7.28, 112.74]

    center, zoom = default_center, default_zoom

    if geocode_result:
        center = [geocode_result["lat"], geocode_result["lon"]]
        zoom   = 16

    if click_result:
        center = [click_result["lat"], click_result["lon"]]
        zoom   = 16

    return center, zoom


def detect_kecamatan_click(raw_object_click, agg_kec, max_jarak_km=0.6):
    """
    Deteksi apakah event last_object_clicked dari st_folium merupakan klik
    baru pada bulatan kecamatan (CircleMarker).

    Cara kerja:
      - Bandingkan koordinat klik dengan penanda terakhir yang disimpan di
        session_state["last_obj_click"]. Jika SAMA → klik lama, abaikan.
      - Jika BEDA → update penanda, cari kecamatan terdekat dengan
        nearest_kecamatan() (ambang max_jarak_km).
      - Jika kecamatan ditemukan → perbarui session_state dan kembalikan
        nama kecamatan. Jika tidak → kembalikan None.

    Penanda last_obj_click SENGAJA tidak pernah dihapus oleh tombol reset,
    supaya klik lama yang masih "nyangkut" di map_data tidak diproses ulang
    setelah st.rerun().

    Kembalikan nama kecamatan (str) jika ini klik baru pada bulatan
    kecamatan, atau None jika bukan / klik duplikat / kecamatan terlalu jauh.
    """
    if not raw_object_click or not isinstance(raw_object_click, dict):
        return None

    obj_lat = raw_object_click.get("lat")
    obj_lon = raw_object_click.get("lng")
    if obj_lat is None or obj_lon is None:
        return None

    prev     = st.session_state.get("last_obj_click")
    prev_lat = prev["lat"] if prev else None
    prev_lon = prev["lon"] if prev else None

    # Klik duplikat — koordinat sama dengan sebelumnya, abaikan
    if obj_lat == prev_lat and obj_lon == prev_lon:
        return None

    # Simpan sebagai penanda klik terbaru
    st.session_state["last_obj_click"] = {"lat": obj_lat, "lon": obj_lon}

    nearest = nearest_kecamatan(obj_lat, obj_lon, agg_kec, max_jarak_km=max_jarak_km)
    if nearest is None:
        return None

    # Perbarui session_state dengan kecamatan yang diklik
    st.session_state["click_result_kec"] = {
        "kecamatan": nearest["kecamatan"],
        "lat":       float(nearest["latitude"]),
        "lon":       float(nearest["longitude"]),
    }
    st.session_state.pop("click_result",   None)
    st.session_state.pop("geocode_result", None)
    st.session_state.pop("geocode_query",  None)
    st.session_state["scroll_to_table"] = True

    return nearest["kecamatan"]


def detect_empty_click(raw_click, spinner_label="Reverse geocoding titik yang diklik..."):
    """
    Deteksi klik di area kosong peta (bukan pada marker/circlemarker)
    dan lakukan reverse geocode via Nominatim.

    Cara kerja:
      - Bandingkan koordinat klik dengan penanda session_state["last_empty_click"].
        Jika SAMA → klik duplikat, abaikan.
      - Jika BEDA → update penanda, panggil reverse_geocode().
      - Perbarui session_state["click_result"] dan hapus state kecamatan/geocode
        agar tidak tumpang tindih.

    Kembalikan True jika ini klik baru (st.rerun() harus dipanggil caller),
    False jika klik duplikat / tidak ada klik.
    """
    if not raw_click or not isinstance(raw_click, dict):
        return False

    click_lat = raw_click.get("lat")
    click_lon = raw_click.get("lng")
    if not click_lat or not click_lon:
        return False

    prev     = st.session_state.get("last_empty_click")
    prev_lat = prev["lat"] if prev else None
    prev_lon = prev["lon"] if prev else None

    # Klik duplikat
    if click_lat == prev_lat and click_lon == prev_lon:
        return False

    # Simpan penanda klik kosong terbaru
    st.session_state["last_empty_click"] = {"lat": click_lat, "lon": click_lon}

    with st.spinner(spinner_label):
        rev = reverse_geocode(click_lat, click_lon)

    if rev:
        st.session_state["click_result"] = {
            "lat": rev["lat"], "lon": rev["lon"],
            "display_name": rev["display_name"], "source": "nominatim",
        }
    else:
        st.session_state["click_result"] = {
            "lat": click_lat, "lon": click_lon,
            "display_name": f"{click_lat:.6f}, {click_lon:.6f}", "source": "nominatim",
        }

    st.session_state.pop("click_result_kec", None)
    st.session_state.pop("geocode_result",   None)
    st.session_state.pop("geocode_query",    None)
    return True