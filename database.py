import pandas as pd
from sqlalchemy import create_engine
from config import DB_CONFIG

def get_engine():
    host     = DB_CONFIG["host"]
    user     = DB_CONFIG["user"]
    password = DB_CONFIG["password"]
    database = DB_CONFIG["database"]
    return create_engine(f"mysql+mysqlconnector://{user}:{password}@{host}/{database}")


def get_data():
    engine = get_engine()
    query = """
    SELECT
        u.id_usaha,
        u.nama_usaha,
        k.nama_kategori,
        w.kelurahan,
        w.kecamatan,
        w.wilayah_surabaya,
        u.zona_kepadatan,
        u.address_full,
        u.latitude,
        u.longitude
    FROM usaha u
    JOIN kategori k ON u.id_kategori = k.id_kategori
    JOIN wilayah w  ON u.id_wilayah  = w.id_wilayah
    """
    df = pd.read_sql(query, engine)
    return df


def get_forecast():
    engine = get_engine()
    query = """
    SELECT kategori, growth_rate, tahun, jumlah_usaha
    FROM forecast
    ORDER BY kategori, tahun
    """
    df = pd.read_sql(query, engine)
    return df