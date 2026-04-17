import sqlite3
from pathlib import Path

DB_PATH: Path = Path(__file__).resolve().parent.parent / "cuzdanim.db"


SCHEMA_SQL: str = """
CREATE TABLE IF NOT EXISTS kategoriler (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ad TEXT NOT NULL UNIQUE,
    tip TEXT NOT NULL CHECK(tip IN ('gelir','gider')),
    renk TEXT NOT NULL DEFAULT '#3498db',
    olusturma_tarihi TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS islemler (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tarih TEXT NOT NULL,
    tutar REAL NOT NULL CHECK(tutar > 0),
    tip TEXT NOT NULL CHECK(tip IN ('gelir','gider')),
    kategori_id INTEGER NOT NULL,
    aciklama TEXT,
    olusturma_tarihi TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (kategori_id) REFERENCES kategoriler(id)
);

CREATE TABLE IF NOT EXISTS butceler (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kategori_id INTEGER NOT NULL,
    ay TEXT NOT NULL,
    limit_tutar REAL NOT NULL CHECK(limit_tutar > 0),
    UNIQUE(kategori_id, ay),
    FOREIGN KEY (kategori_id) REFERENCES kategoriler(id)
);

CREATE INDEX IF NOT EXISTS idx_islemler_tarih ON islemler(tarih);
CREATE INDEX IF NOT EXISTS idx_islemler_kategori ON islemler(kategori_id);
CREATE INDEX IF NOT EXISTS idx_islemler_tip ON islemler(tip);
"""


# (ad, tip, renk)
SEED_KATEGORILER: list[tuple[str, str, str]] = [
    ("Maaş", "gelir", "#27ae60"),
    ("Ek Gelir", "gelir", "#2ecc71"),
    ("Market", "gider", "#e67e22"),
    ("Kira", "gider", "#c0392b"),
    ("Faturalar", "gider", "#e74c3c"),
    ("Ulaşım", "gider", "#3498db"),
    ("Yemek", "gider", "#f39c12"),
    ("Eğlence", "gider", "#9b59b6"),
    ("Sağlık", "gider", "#1abc9c"),
    ("Eğitim", "gider", "#34495e"),
    ("Diğer", "gider", "#95a5a6"),
]


def get_connection() -> sqlite3.Connection:
    """Yeni bir SQLite bağlantısı döner; FK pragma'sı ve Row factory açıktır."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    """Şemayı oluşturur ve tablolar boşsa seed kategorileri yükler (idempotent)."""
    with get_connection() as conn:
        conn.executescript(SCHEMA_SQL)
        _seed_kategoriler(conn)


def _seed_kategoriler(conn: sqlite3.Connection) -> None:
    """Kategori tablosu boşsa varsayılan kategorileri ekler."""
    cur = conn.execute("SELECT COUNT(*) FROM kategoriler")
    sayi = cur.fetchone()[0]
    if sayi == 0:
        conn.executemany(
            "INSERT INTO kategoriler (ad, tip, renk) VALUES (?, ?, ?)",
            SEED_KATEGORILER,
        )
