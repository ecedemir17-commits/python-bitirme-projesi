from datetime import date

import pytest

from src import database
from src.repository import (
    KategoriKullanimdaError,
    islem_ekle,
    islem_getir,
    islem_guncelle,
    islem_sil,
    islemleri_listele,
    kategori_ekle,
    kategori_getir,
    kategori_guncelle,
    kategori_sil,
    kategorileri_listele,
)


@pytest.fixture
def gecici_db(tmp_path, monkeypatch):
    """Her teste izole geçici SQLite DB sağlar."""
    db_yolu = tmp_path / "test_cuzdanim.db"
    monkeypatch.setattr(database, "DB_PATH", db_yolu)
    database.init_db()
    yield db_yolu


def test_seed_kategorileri_yuklendi(gecici_db):
    kategoriler = kategorileri_listele()
    assert len(kategoriler) == 11
    adlar = {k.ad for k in kategoriler}
    assert "Maaş" in adlar
    assert "Market" in adlar


def test_kategori_ekle_ve_listele(gecici_db):
    yeni_id = kategori_ekle("Abonelikler", "gider", "#ff00aa")
    assert isinstance(yeni_id, int) and yeni_id > 0
    kategori = kategori_getir(yeni_id)
    assert kategori is not None
    assert kategori.ad == "Abonelikler"
    assert kategori.tip == "gider"
    assert kategori.renk == "#ff00aa"


def test_kategori_listele_tip_filtreli(gecici_db):
    gelirler = kategorileri_listele(tip="gelir")
    giderler = kategorileri_listele(tip="gider")
    assert len(gelirler) == 2
    assert len(giderler) == 9
    assert all(k.tip == "gelir" for k in gelirler)
    assert all(k.tip == "gider" for k in giderler)


def test_kategori_guncelle(gecici_db):
    yeni_id = kategori_ekle("Test", "gider")
    kategori_guncelle(yeni_id, "Test Guncel", "#123456")
    kategori = kategori_getir(yeni_id)
    assert kategori.ad == "Test Guncel"
    assert kategori.renk == "#123456"


def test_kategori_sil_bos_kategori_basarili(gecici_db):
    yeni_id = kategori_ekle("SilinecekBos", "gider")
    kategori_sil(yeni_id)
    assert kategori_getir(yeni_id) is None


def test_kategori_sil_kullanimda_hata(gecici_db):
    market = next(k for k in kategorileri_listele() if k.ad == "Market")
    islem_ekle(date.today(), 100.0, "gider", market.id, "alışveriş")
    with pytest.raises(KategoriKullanimdaError) as exc_info:
        kategori_sil(market.id)
    assert exc_info.value.kategori_adi == "Market"
    assert exc_info.value.islem_sayisi == 1
    assert "Market" in str(exc_info.value)


def test_islem_ekle_ve_getir(gecici_db):
    market = next(k for k in kategorileri_listele() if k.ad == "Market")
    yeni_id = islem_ekle(date(2026, 4, 10), 250.75, "gider", market.id, "haftalik")
    kayit = islem_getir(yeni_id)
    assert kayit is not None
    assert kayit["tutar"] == 250.75
    assert kayit["tip"] == "gider"
    assert kayit["kategori_ad"] == "Market"
    assert kayit["aciklama"] == "haftalik"


def test_islem_listele_filtre(gecici_db):
    maas = next(k for k in kategorileri_listele() if k.ad == "Maaş")
    market = next(k for k in kategorileri_listele() if k.ad == "Market")
    islem_ekle(date(2026, 3, 1), 10000.0, "gelir", maas.id, "mart maas")
    islem_ekle(date(2026, 4, 1), 10000.0, "gelir", maas.id, "nisan maas")
    islem_ekle(date(2026, 4, 5), 500.0, "gider", market.id, "market")

    nisan_hepsi = islemleri_listele(baslangic=date(2026, 4, 1), bitis=date(2026, 4, 30))
    assert len(nisan_hepsi) == 2

    sadece_gider = islemleri_listele(tip="gider")
    assert len(sadece_gider) == 1
    assert sadece_gider[0]["kategori_ad"] == "Market"

    arama = islemleri_listele(arama="maas")
    assert len(arama) == 2


def test_islem_guncelle_ve_sil(gecici_db):
    market = next(k for k in kategorileri_listele() if k.ad == "Market")
    yeni_id = islem_ekle(date(2026, 4, 10), 100.0, "gider", market.id, "a")

    islem_guncelle(yeni_id, date(2026, 4, 11), 150.0, "gider", market.id, "b")
    kayit = islem_getir(yeni_id)
    assert kayit["tutar"] == 150.0
    assert kayit["aciklama"] == "b"

    islem_sil(yeni_id)
    assert islem_getir(yeni_id) is None


def test_kategori_unique_kisit(gecici_db):
    import sqlite3

    kategori_ekle("BenzersizAd", "gider")
    with pytest.raises(sqlite3.IntegrityError):
        kategori_ekle("BenzersizAd", "gider")
