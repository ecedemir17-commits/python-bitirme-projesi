from datetime import date
from typing import Optional

from src.database import get_connection
from src.models import Kategori, islem_from_row, kategori_from_row


class KategoriKullanimdaError(Exception):
    """Silinmek istenen kategori işlemlerde kullanılıyorsa fırlatılır."""

    def __init__(self, kategori_adi: str, islem_sayisi: int) -> None:
        self.kategori_adi = kategori_adi
        self.islem_sayisi = islem_sayisi
        super().__init__(self.__str__())

    def __str__(self) -> str:
        return (
            f"'{self.kategori_adi}' kategorisinde {self.islem_sayisi} adet "
            f"işlem kayıtlı. Silmek için önce bu işlemleri silin veya başka "
            f"bir kategoriye taşıyın."
        )


# ---------- Kategori ----------
def kategorileri_listele(tip: Optional[str] = None) -> list[Kategori]:
    """Kategorileri ada göre sıralı döner; tip verilirse filtreler."""
    with get_connection() as conn:
        if tip is None:
            cur = conn.execute(
                "SELECT id, ad, tip, renk, olusturma_tarihi "
                "FROM kategoriler ORDER BY ad COLLATE NOCASE"
            )
        else:
            cur = conn.execute(
                "SELECT id, ad, tip, renk, olusturma_tarihi "
                "FROM kategoriler WHERE tip = ? ORDER BY ad COLLATE NOCASE",
                (tip,),
            )
        return [kategori_from_row(r) for r in cur.fetchall()]


def kategori_getir(kategori_id: int) -> Optional[Kategori]:
    """ID ile tek kategori döner; yoksa None."""
    with get_connection() as conn:
        cur = conn.execute(
            "SELECT id, ad, tip, renk, olusturma_tarihi FROM kategoriler WHERE id = ?",
            (kategori_id,),
        )
        row = cur.fetchone()
        return kategori_from_row(row) if row else None


def kategori_ekle(ad: str, tip: str, renk: str = "#3498db") -> int:
    """Yeni kategori ekler, yeni satırın id'sini döner."""
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO kategoriler (ad, tip, renk) VALUES (?, ?, ?)",
            (ad, tip, renk),
        )
        return int(cur.lastrowid)


def kategori_guncelle(kategori_id: int, ad: str, renk: str) -> None:
    """Kategorinin ad ve renk alanlarını günceller (tip değiştirilmez)."""
    with get_connection() as conn:
        conn.execute(
            "UPDATE kategoriler SET ad = ?, renk = ? WHERE id = ?",
            (ad, renk, kategori_id),
        )


def kategori_sil(kategori_id: int) -> None:
    """Kategoriyi siler; içinde işlem varsa KategoriKullanimdaError fırlatır."""
    with get_connection() as conn:
        cur = conn.execute(
            "SELECT COUNT(*) FROM islemler WHERE kategori_id = ?",
            (kategori_id,),
        )
        sayi = cur.fetchone()[0]
        if sayi > 0:
            ad_cur = conn.execute(
                "SELECT ad FROM kategoriler WHERE id = ?", (kategori_id,)
            )
            row = ad_cur.fetchone()
            ad = row["ad"] if row else f"#{kategori_id}"
            raise KategoriKullanimdaError(ad, int(sayi))
        conn.execute("DELETE FROM kategoriler WHERE id = ?", (kategori_id,))


# ---------- Islem ----------
def islem_ekle(
    tarih: date,
    tutar: float,
    tip: str,
    kategori_id: int,
    aciklama: Optional[str] = None,
) -> int:
    """Yeni işlem ekler, yeni satırın id'sini döner."""
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO islemler (tarih, tutar, tip, kategori_id, aciklama) "
            "VALUES (?, ?, ?, ?, ?)",
            (tarih.isoformat(), round(float(tutar), 2), tip, kategori_id, aciklama),
        )
        return int(cur.lastrowid)


def islem_guncelle(
    islem_id: int,
    tarih: date,
    tutar: float,
    tip: str,
    kategori_id: int,
    aciklama: Optional[str],
) -> None:
    """Var olan bir işlemi günceller."""
    with get_connection() as conn:
        conn.execute(
            "UPDATE islemler SET tarih = ?, tutar = ?, tip = ?, "
            "kategori_id = ?, aciklama = ? WHERE id = ?",
            (
                tarih.isoformat(),
                round(float(tutar), 2),
                tip,
                kategori_id,
                aciklama,
                islem_id,
            ),
        )


def islem_sil(islem_id: int) -> None:
    """Bir işlemi siler."""
    with get_connection() as conn:
        conn.execute("DELETE FROM islemler WHERE id = ?", (islem_id,))


def islemleri_listele(
    *,
    baslangic: Optional[date] = None,
    bitis: Optional[date] = None,
    tip: Optional[str] = None,
    kategori_id: Optional[int] = None,
    arama: Optional[str] = None,
    limit: Optional[int] = None,
) -> list[dict]:
    """İşlemleri filtreli listeler; JOIN ile kategori ad/renk döner."""
    sql = (
        "SELECT i.id, i.tarih, i.tutar, i.tip, i.kategori_id, i.aciklama, "
        "i.olusturma_tarihi, k.ad AS kategori_ad, k.renk AS kategori_renk "
        "FROM islemler i JOIN kategoriler k ON i.kategori_id = k.id"
    )
    kosullar: list[str] = []
    parametreler: list = []

    if baslangic is not None:
        kosullar.append("i.tarih >= ?")
        parametreler.append(baslangic.isoformat())
    if bitis is not None:
        kosullar.append("i.tarih <= ?")
        parametreler.append(bitis.isoformat())
    if tip is not None:
        kosullar.append("i.tip = ?")
        parametreler.append(tip)
    if kategori_id is not None:
        kosullar.append("i.kategori_id = ?")
        parametreler.append(kategori_id)
    if arama:
        kosullar.append("i.aciklama LIKE ?")
        parametreler.append(f"%{arama}%")

    if kosullar:
        sql += " WHERE " + " AND ".join(kosullar)
    sql += " ORDER BY i.tarih DESC, i.id DESC"
    if limit is not None:
        sql += " LIMIT ?"
        parametreler.append(int(limit))

    with get_connection() as conn:
        cur = conn.execute(sql, parametreler)
        return [dict(row) for row in cur.fetchall()]


def islem_getir(islem_id: int) -> Optional[dict]:
    """Tek işlemi kategori bilgileriyle dict olarak döner."""
    with get_connection() as conn:
        cur = conn.execute(
            "SELECT i.id, i.tarih, i.tutar, i.tip, i.kategori_id, i.aciklama, "
            "i.olusturma_tarihi, k.ad AS kategori_ad, k.renk AS kategori_renk "
            "FROM islemler i JOIN kategoriler k ON i.kategori_id = k.id "
            "WHERE i.id = ?",
            (islem_id,),
        )
        row = cur.fetchone()
        return dict(row) if row else None


def islem_nesnesi_getir(islem_id: int):
    """Tek işlemi Islem dataclass olarak döner (opsiyonel yardımcı)."""
    with get_connection() as conn:
        cur = conn.execute(
            "SELECT id, tarih, tutar, tip, kategori_id, aciklama, olusturma_tarihi "
            "FROM islemler WHERE id = ?",
            (islem_id,),
        )
        row = cur.fetchone()
        return islem_from_row(row) if row else None


# ---------- Butce (stretch) ----------
def butce_belirle(kategori_id: int, ay: str, limit_tutar: float) -> None:
    """Kategori+ay için bütçe limiti belirler; varsa günceller (UPSERT)."""
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO butceler (kategori_id, ay, limit_tutar) VALUES (?, ?, ?) "
            "ON CONFLICT(kategori_id, ay) DO UPDATE SET limit_tutar = excluded.limit_tutar",
            (kategori_id, ay, round(float(limit_tutar), 2)),
        )


def butce_sil(kategori_id: int, ay: str) -> None:
    """Belirtilen kategori+ay için bütçe kaydını siler."""
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM butceler WHERE kategori_id = ? AND ay = ?",
            (kategori_id, ay),
        )


def butceleri_listele(ay: str) -> list[dict]:
    """Bir aya ait tüm bütçe kayıtlarını kategori bilgileriyle döner."""
    with get_connection() as conn:
        cur = conn.execute(
            "SELECT b.id, b.kategori_id, b.ay, b.limit_tutar, "
            "k.ad AS kategori_ad, k.renk AS kategori_renk, k.tip AS kategori_tip "
            "FROM butceler b JOIN kategoriler k ON b.kategori_id = k.id "
            "WHERE b.ay = ? ORDER BY k.ad COLLATE NOCASE",
            (ay,),
        )
        return [dict(row) for row in cur.fetchall()]
