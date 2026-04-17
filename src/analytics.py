from datetime import date, timedelta
from typing import Optional

from src.database import get_connection
from src.repository import islemleri_listele


def aylik_ozet(ay: str) -> dict:
    """`ay` = 'YYYY-MM'. {'toplam_gelir','toplam_gider','net','islem_sayisi'} döner."""
    sql = (
        "SELECT "
        "COALESCE(SUM(CASE WHEN tip='gelir' THEN tutar END), 0) AS toplam_gelir, "
        "COALESCE(SUM(CASE WHEN tip='gider' THEN tutar END), 0) AS toplam_gider, "
        "COUNT(*) AS islem_sayisi "
        "FROM islemler WHERE substr(tarih, 1, 7) = ?"
    )
    with get_connection() as conn:
        cur = conn.execute(sql, (ay,))
        row = cur.fetchone()
    gelir = round(float(row["toplam_gelir"] or 0), 2)
    gider = round(float(row["toplam_gider"] or 0), 2)
    return {
        "toplam_gelir": gelir,
        "toplam_gider": gider,
        "net": round(gelir - gider, 2),
        "islem_sayisi": int(row["islem_sayisi"] or 0),
    }


def kategori_dagilimi(ay: str, tip: str = "gider") -> list[dict]:
    """Bir ayda belirli tipteki kategori toplamlarını döner (büyükten küçüğe)."""
    sql = (
        "SELECT k.ad AS kategori_ad, k.renk AS renk, "
        "COALESCE(SUM(i.tutar), 0) AS toplam "
        "FROM islemler i JOIN kategoriler k ON i.kategori_id = k.id "
        "WHERE substr(i.tarih, 1, 7) = ? AND i.tip = ? "
        "GROUP BY i.kategori_id, k.ad, k.renk "
        "HAVING SUM(i.tutar) > 0 "
        "ORDER BY toplam DESC"
    )
    with get_connection() as conn:
        cur = conn.execute(sql, (ay, tip))
        return [
            {
                "kategori_ad": row["kategori_ad"],
                "renk": row["renk"],
                "toplam": round(float(row["toplam"] or 0), 2),
            }
            for row in cur.fetchall()
        ]


def aylik_trend(baslangic_ay: str, bitis_ay: str) -> list[dict]:
    """Verilen ay aralığı için ay ay gelir/gider/net listesi (küçükten büyüğe)."""
    sql = (
        "SELECT substr(tarih, 1, 7) AS ay, "
        "COALESCE(SUM(CASE WHEN tip='gelir' THEN tutar END), 0) AS gelir, "
        "COALESCE(SUM(CASE WHEN tip='gider' THEN tutar END), 0) AS gider "
        "FROM islemler "
        "WHERE substr(tarih, 1, 7) BETWEEN ? AND ? "
        "GROUP BY substr(tarih, 1, 7) "
        "ORDER BY ay ASC"
    )
    with get_connection() as conn:
        cur = conn.execute(sql, (baslangic_ay, bitis_ay))
        rows = cur.fetchall()
    aylar = _ay_araligi(baslangic_ay, bitis_ay)
    verisi = {
        row["ay"]: (
            round(float(row["gelir"] or 0), 2),
            round(float(row["gider"] or 0), 2),
        )
        for row in rows
    }
    sonuc: list[dict] = []
    for ay in aylar:
        gelir, gider = verisi.get(ay, (0.0, 0.0))
        sonuc.append(
            {
                "ay": ay,
                "gelir": gelir,
                "gider": gider,
                "net": round(gelir - gider, 2),
            }
        )
    return sonuc


def kumulatif_bakiye(baslangic: date, bitis: date) -> list[dict]:
    """Belirli aralıkta günlük kümülatif bakiye (gelir-gider toplamı) döner."""
    sql = (
        "SELECT tarih, "
        "SUM(CASE WHEN tip='gelir' THEN tutar ELSE -tutar END) AS net "
        "FROM islemler WHERE tarih <= ? "
        "GROUP BY tarih ORDER BY tarih ASC"
    )
    with get_connection() as conn:
        cur = conn.execute(sql, (bitis.isoformat(),))
        rows = cur.fetchall()

    gunluk: dict[str, float] = {r["tarih"]: float(r["net"] or 0) for r in rows}
    kumulatif = 0.0
    for t, deger in sorted(gunluk.items()):
        if t < baslangic.isoformat():
            kumulatif += deger

    sonuc: list[dict] = []
    gun = baslangic
    while gun <= bitis:
        iso = gun.isoformat()
        if iso in gunluk and iso >= baslangic.isoformat():
            kumulatif += gunluk[iso]
        sonuc.append({"tarih": iso, "bakiye": round(kumulatif, 2)})
        gun += timedelta(days=1)
    return sonuc


def son_islemler(limit: int = 5) -> list[dict]:
    """En son eklenen/tarihlenen N işlemi JOIN'li dict listesi olarak döner."""
    return islemleri_listele(limit=limit)


def _ay_araligi(baslangic_ay: str, bitis_ay: str) -> list[str]:
    """'YYYY-MM' iki sınır arası ay listesini üretir (dahil)."""
    y1, m1 = int(baslangic_ay[:4]), int(baslangic_ay[5:7])
    y2, m2 = int(bitis_ay[:4]), int(bitis_ay[5:7])
    aylar: list[str] = []
    yil, ay = y1, m1
    while (yil, ay) <= (y2, m2):
        aylar.append(f"{yil:04d}-{ay:02d}")
        ay += 1
        if ay == 13:
            ay = 1
            yil += 1
    return aylar
