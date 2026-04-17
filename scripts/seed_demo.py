from __future__ import annotations

import argparse
import random
from datetime import date, timedelta

from src.database import get_connection, init_db
from src.repository import islem_ekle, kategorileri_listele

TUTAR_ARALIKLARI: dict[str, tuple[float, float]] = {
    "Maaş": (15000.0, 30000.0),
    "Ek Gelir": (500.0, 5000.0),
    "Market": (50.0, 2000.0),
    "Kira": (6000.0, 15000.0),
    "Faturalar": (200.0, 3000.0),
    "Ulaşım": (25.0, 500.0),
    "Yemek": (50.0, 700.0),
    "Eğlence": (100.0, 1500.0),
    "Sağlık": (50.0, 2500.0),
    "Eğitim": (200.0, 4000.0),
    "Diğer": (50.0, 1500.0),
}


ACIKLAMALAR: dict[str, list[str]] = {
    "Maaş": ["Aylık maaş", "Maaş yatışı", "Net maaş"],
    "Ek Gelir": ["Freelance iş", "Prim", "Satış geliri", "Hediye"],
    "Market": ["Haftalık alışveriş", "Meyve sebze", "Temizlik", "Kahvaltılık"],
    "Kira": ["Ev kirası", "Kira ödemesi"],
    "Faturalar": ["Elektrik", "Su", "Doğalgaz", "İnternet", "Telefon"],
    "Ulaşım": ["Akbil", "Benzin", "Taksi", "Otobüs"],
    "Yemek": ["Dışarda yemek", "Kafe", "Öğle yemeği", "Akşam yemeği"],
    "Eğlence": ["Sinema", "Konser", "Tiyatro", "Maç bileti"],
    "Sağlık": ["Eczane", "Doktor muayenesi", "Vitamin"],
    "Eğitim": ["Kurs ücreti", "Kitap", "Online eğitim"],
    "Diğer": ["Muhtelif harcama", "Beklenmeyen gider"],
}


def _rastgele_tarih(gun_sayisi: int = 180) -> date:
    """Bugünden geriye son `gun_sayisi` gün içinde rastgele bir tarih üretir."""
    offset = random.randint(0, gun_sayisi)
    return date.today() - timedelta(days=offset)


def _rastgele_tutar(kategori_adi: str) -> float:
    dusuk, yuksek = TUTAR_ARALIKLARI.get(kategori_adi, (50.0, 1000.0))
    return round(random.uniform(dusuk, yuksek), 2)


def _rastgele_aciklama(kategori_adi: str) -> str:
    secenekler = ACIKLAMALAR.get(kategori_adi)
    if not secenekler:
        return "Örnek işlem"
    return random.choice(secenekler)


def _temizle_islem_ve_butce() -> None:
    """Tüm işlem ve bütçe kayıtlarını siler; kategorileri korur."""
    with get_connection() as conn:
        conn.execute("DELETE FROM islemler")
        conn.execute("DELETE FROM butceler")


def seed_demo(adet: int = 75, temizle: bool = False, tohum: int | None = None) -> int:
    """
    Demo işlemlerini üretir ve DB'ye yazar.

    Parametreler:
        adet: Üretilecek işlem sayısı (50-100 önerilir).
        temizle: True ise mevcut işlemleri ve bütçeleri temizler (kategoriler kalır).
        tohum: Tekrarlanabilir sonuç için random.seed değeri.

    Dönüş:
        Eklenen işlem sayısı.
    """
    if tohum is not None:
        random.seed(tohum)

    init_db()

    if temizle:
        _temizle_islem_ve_butce()

    kategoriler = kategorileri_listele()
    if not kategoriler:
        raise RuntimeError(
            "Kategori bulunamadı. init_db() seed kategorilerini yükleyememiş olabilir."
        )

    gelir_kategorileri = [k for k in kategoriler if k.tip == "gelir"]
    gider_kategorileri = [k for k in kategoriler if k.tip == "gider"]

    if not gelir_kategorileri or not gider_kategorileri:
        raise RuntimeError("Gelir veya gider kategorisi eksik; seed tamamlanamadı.")

    eklenen = 0
    for _ in range(adet):
        if random.random() < 0.2:
            kategori = random.choice(gelir_kategorileri)
            tip = "gelir"
        else:
            kategori = random.choice(gider_kategorileri)
            tip = "gider"

        if kategori.id is None:
            continue

        tarih = _rastgele_tarih(180)
        tutar = _rastgele_tutar(kategori.ad)
        aciklama = _rastgele_aciklama(kategori.ad)

        islem_ekle(
            tarih=tarih,
            tutar=tutar,
            tip=tip,
            kategori_id=kategori.id,
            aciklama=aciklama,
        )
        eklenen += 1

    return eklenen


def _cli() -> None:
    parser = argparse.ArgumentParser(
        description="Cüzdanım için demo işlem verisi üretir."
    )
    parser.add_argument(
        "--adet",
        type=int,
        default=75,
        help="Üretilecek işlem sayısı (varsayılan 75).",
    )
    parser.add_argument(
        "--temizle",
        action="store_true",
        help="Mevcut işlem ve bütçeleri silip yeniden seed eder.",
    )
    parser.add_argument(
        "--tohum",
        type=int,
        default=None,
        help="Tekrarlanabilir sonuç için random seed.",
    )
    args = parser.parse_args()

    eklenen = seed_demo(adet=args.adet, temizle=args.temizle, tohum=args.tohum)
    mesaj = f"Demo verisi yuklendi. Toplam {eklenen} islem eklendi."
    try:
        print(mesaj)
    except UnicodeEncodeError:
        import sys

        sys.stdout.buffer.write(mesaj.encode("utf-8", errors="replace") + b"\n")


if __name__ == "__main__":
    _cli()
