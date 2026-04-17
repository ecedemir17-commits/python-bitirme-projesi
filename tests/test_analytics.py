from datetime import date

import pytest

from src import database
from src.analytics import (
    aylik_ozet,
    aylik_trend,
    kategori_dagilimi,
    kumulatif_bakiye,
    son_islemler,
)
from src.repository import islem_ekle, kategorileri_listele


@pytest.fixture
def gecici_db(tmp_path, monkeypatch):
    db_yolu = tmp_path / "test_cuzdanim.db"
    monkeypatch.setattr(database, "DB_PATH", db_yolu)
    database.init_db()
    yield db_yolu


def _kat(ad: str) -> int:
    return next(k.id for k in kategorileri_listele() if k.ad == ad)


def test_aylik_ozet_bos_db(gecici_db):
    ozet = aylik_ozet("2026-04")
    assert ozet == {
        "toplam_gelir": 0,
        "toplam_gider": 0,
        "net": 0,
        "islem_sayisi": 0,
    }


def test_aylik_ozet_karma(gecici_db):
    islem_ekle(date(2026, 4, 1), 10000.0, "gelir", _kat("Maaş"), None)
    islem_ekle(date(2026, 4, 5), 500.0, "gider", _kat("Market"), None)
    islem_ekle(date(2026, 4, 10), 1500.0, "gider", _kat("Kira"), None)
    islem_ekle(date(2026, 3, 20), 800.0, "gider", _kat("Market"), None)

    ozet = aylik_ozet("2026-04")
    assert ozet["toplam_gelir"] == 10000.0
    assert ozet["toplam_gider"] == 2000.0
    assert ozet["net"] == 8000.0
    assert ozet["islem_sayisi"] == 3


def test_kategori_dagilimi_gider(gecici_db):
    islem_ekle(date(2026, 4, 5), 500.0, "gider", _kat("Market"), None)
    islem_ekle(date(2026, 4, 6), 300.0, "gider", _kat("Market"), None)
    islem_ekle(date(2026, 4, 10), 1500.0, "gider", _kat("Kira"), None)
    islem_ekle(date(2026, 4, 15), 10000.0, "gelir", _kat("Maaş"), None)

    dagilim = kategori_dagilimi("2026-04", tip="gider")
    assert len(dagilim) == 2
    assert dagilim[0]["kategori_ad"] == "Kira"
    assert dagilim[0]["toplam"] == 1500.0
    assert dagilim[1]["kategori_ad"] == "Market"
    assert dagilim[1]["toplam"] == 800.0


def test_aylik_trend(gecici_db):
    islem_ekle(date(2026, 2, 10), 5000.0, "gelir", _kat("Maaş"), None)
    islem_ekle(date(2026, 3, 10), 7000.0, "gelir", _kat("Maaş"), None)
    islem_ekle(date(2026, 3, 15), 2000.0, "gider", _kat("Market"), None)
    islem_ekle(date(2026, 4, 1), 10000.0, "gelir", _kat("Maaş"), None)

    trend = aylik_trend("2026-02", "2026-04")
    assert len(trend) == 3
    assert trend[0]["ay"] == "2026-02"
    assert trend[0]["gelir"] == 5000.0
    assert trend[0]["gider"] == 0
    assert trend[1]["ay"] == "2026-03"
    assert trend[1]["net"] == 5000.0
    assert trend[2]["ay"] == "2026-04"
    assert trend[2]["gelir"] == 10000.0


def test_aylik_trend_bos_aylari_sifir_doldurur(gecici_db):
    islem_ekle(date(2026, 4, 1), 1000.0, "gelir", _kat("Maaş"), None)
    trend = aylik_trend("2026-01", "2026-04")
    assert len(trend) == 4
    assert trend[0]["gelir"] == 0 and trend[0]["gider"] == 0
    assert trend[3]["gelir"] == 1000.0


def test_kumulatif_bakiye(gecici_db):
    islem_ekle(date(2026, 4, 1), 1000.0, "gelir", _kat("Maaş"), None)
    islem_ekle(date(2026, 4, 2), 200.0, "gider", _kat("Market"), None)
    islem_ekle(date(2026, 4, 3), 100.0, "gider", _kat("Market"), None)

    seri = kumulatif_bakiye(date(2026, 4, 1), date(2026, 4, 3))
    assert len(seri) == 3
    assert seri[0]["bakiye"] == 1000.0
    assert seri[1]["bakiye"] == 800.0
    assert seri[2]["bakiye"] == 700.0


def test_son_islemler_limit(gecici_db):
    for gun in range(1, 8):
        islem_ekle(date(2026, 4, gun), 100.0, "gider", _kat("Market"), f"g{gun}")
    sonuc = son_islemler(limit=3)
    assert len(sonuc) == 3
    assert sonuc[0]["aciklama"] == "g7"
