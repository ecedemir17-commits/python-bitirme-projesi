from __future__ import annotations

import sqlite3
import time
from datetime import date, timedelta

import pytest

from src import analytics, database, utils, validators
from src.repository import (
    islem_ekle,
    islemleri_listele,
    kategori_ekle,
    kategorileri_listele,
)


@pytest.fixture
def gecici_db(tmp_path, monkeypatch):
    db_yolu = tmp_path / "edge_cuzdanim.db"
    monkeypatch.setattr(database, "DB_PATH", db_yolu)
    database.init_db()
    yield db_yolu


def test_case01_tutar_sifir_reddedilir():
    with pytest.raises(ValueError, match="sıfırdan büyük"):
        validators.tutari_dogrula(0)


def test_case02_tutar_negatif_reddedilir():
    with pytest.raises(ValueError, match="sıfırdan büyük"):
        validators.tutari_dogrula(-50)


def test_case03_tutar_metin_reddedilir():
    with pytest.raises(ValueError, match="sayısal"):
        validators.tutari_dogrula("abc")


def test_case04_tutar_nan_ve_inf_reddedilir():
    with pytest.raises(ValueError, match="geçerli"):
        validators.tutari_dogrula(float("nan"))
    with pytest.raises(ValueError, match="geçerli"):
        validators.tutari_dogrula(float("inf"))
    with pytest.raises(ValueError, match="geçerli"):
        validators.tutari_dogrula(float("-inf"))




def test_case05_gelecek_tarih_reddedilir():
    yarin = date.today() + timedelta(days=1)
    with pytest.raises(ValueError, match="Gelecek tarih"):
        validators.tarihi_dogrula(yarin)




def test_case06_aciklama_201_karakter_reddedilir():
    with pytest.raises(ValueError, match="200"):
        validators.aciklamayi_dogrula("x" * 201)


def test_case06b_aciklama_200_karakter_kabul():
    metin = "a" * 200
    assert validators.aciklamayi_dogrula(metin) == metin



def test_case07_kategori_adi_bos_reddedilir():
    with pytest.raises(ValueError, match="boş"):
        validators.kategori_adini_dogrula("   ")



def test_case08_kategori_adi_41_karakter_reddedilir():
    with pytest.raises(ValueError, match="40"):
        validators.kategori_adini_dogrula("x" * 41)


def test_case09_ayni_isimde_iki_kategori_integrity_error(gecici_db):
    kategori_ekle("BenzersizTest", "gider")
    with pytest.raises(sqlite3.IntegrityError):
        kategori_ekle("BenzersizTest", "gider")


def test_case10_ay_13_reddedilir():
    with pytest.raises(ValueError, match="YYYY-MM"):
        validators.ayi_dogrula("2026-13")


def test_case10b_ay_tek_basamak_reddedilir():
    with pytest.raises(ValueError, match="YYYY-MM"):
        validators.ayi_dogrula("2026-4")


def test_case11_bos_db_dashboard_sifir_deger_doner(gecici_db):
    bu_ay = utils.bu_ay()
    ozet = analytics.aylik_ozet(bu_ay)
    assert ozet["toplam_gelir"] == 0
    assert ozet["toplam_gider"] == 0
    assert ozet["net"] == 0
    assert ozet["islem_sayisi"] == 0
    assert analytics.son_islemler(limit=5) == []


def test_case11b_para_formatla_sifir_turkce_format():
    assert utils.para_formatla(0) == "0,00 \u20ba"



def test_case12_500_islem_filtreleme_hizli(gecici_db):
    market_id = next(k.id for k in kategorileri_listele() if k.ad == "Market")
    bugun = date.today()
    for i in range(500):
        islem_ekle(
            tarih=bugun - timedelta(days=i % 100),
            tutar=100.0 + (i % 50),
            tip="gider",
            kategori_id=market_id,
            aciklama=f"demo-{i}",
        )

    basla = time.perf_counter()
    sonuc = islemleri_listele(
        baslangic=bugun - timedelta(days=30),
        bitis=bugun,
        tip="gider",
        kategori_id=market_id,
    )
    sure = time.perf_counter() - basla

    assert len(sonuc) >= 100
    assert sure < 1.0, f"Filtreleme çok yavaş: {sure:.3f}s"


def test_case13_kalicilik_yeni_baglanti_ayni_veri(gecici_db):
    market_id = next(k.id for k in kategorileri_listele() if k.ad == "Market")
    islem_ekle(
        tarih=date(2026, 4, 10),
        tutar=123.45,
        tip="gider",
        kategori_id=market_id,
        aciklama="kalicilik-testi",
    )
    sonuc = islemleri_listele(arama="kalicilik-testi")
    assert len(sonuc) == 1
    assert sonuc[0]["tutar"] == 123.45



def test_case14_db_silinince_init_yeniden_olusturur(tmp_path, monkeypatch):
    import gc

    db_yolu = tmp_path / "silinecek.db"
    monkeypatch.setattr(database, "DB_PATH", db_yolu)
    database.init_db()
    assert db_yolu.exists()

    gc.collect()

    db_yolu.unlink()
    assert not db_yolu.exists()
    
    database.init_db()
    assert db_yolu.exists()
    kategoriler = kategorileri_listele()
    assert len(kategoriler) == 11
    adlar = {k.ad for k in kategoriler}
    assert "Maaş" in adlar
    assert "Market" in adlar
