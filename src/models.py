from dataclasses import dataclass
from datetime import date, datetime
from typing import Literal, Optional

Tip = Literal["gelir", "gider"]


@dataclass
class Kategori:
    """Kategori tablosu satır karşılığı."""

    id: Optional[int]
    ad: str
    tip: Tip
    renk: str = "#3498db"
    olusturma_tarihi: Optional[datetime] = None


@dataclass
class Islem:
    """Islem tablosu satır karşılığı."""

    id: Optional[int]
    tarih: date
    tutar: float
    tip: Tip
    kategori_id: int
    aciklama: Optional[str] = None
    olusturma_tarihi: Optional[datetime] = None


@dataclass
class Butce:
    """Butce tablosu satır karşılığı (stretch özellik)."""

    id: Optional[int]
    kategori_id: int
    ay: str  # YYYY-MM
    limit_tutar: float


def _parse_tarih(deger) -> date:
    """SQLite string -> date dönüşümü."""
    if isinstance(deger, date):
        return deger
    return date.fromisoformat(str(deger))


def _parse_datetime(deger) -> Optional[datetime]:
    """SQLite timestamp string -> datetime dönüşümü."""
    if deger is None:
        return None
    if isinstance(deger, datetime):
        return deger
    try:
        return datetime.fromisoformat(str(deger).replace(" ", "T"))
    except ValueError:
        return None


def kategori_from_row(row) -> Kategori:
    """sqlite3.Row -> Kategori."""
    return Kategori(
        id=row["id"],
        ad=row["ad"],
        tip=row["tip"],
        renk=row["renk"],
        olusturma_tarihi=(
            _parse_datetime(row["olusturma_tarihi"])
            if "olusturma_tarihi" in row.keys()
            else None
        ),
    )


def islem_from_row(row) -> Islem:
    """sqlite3.Row -> Islem."""
    return Islem(
        id=row["id"],
        tarih=_parse_tarih(row["tarih"]),
        tutar=float(row["tutar"]),
        tip=row["tip"],
        kategori_id=row["kategori_id"],
        aciklama=row["aciklama"],
        olusturma_tarihi=(
            _parse_datetime(row["olusturma_tarihi"])
            if "olusturma_tarihi" in row.keys()
            else None
        ),
    )


def butce_from_row(row) -> Butce:
    """sqlite3.Row -> Butce."""
    return Butce(
        id=row["id"],
        kategori_id=row["kategori_id"],
        ay=row["ay"],
        limit_tutar=float(row["limit_tutar"]),
    )
