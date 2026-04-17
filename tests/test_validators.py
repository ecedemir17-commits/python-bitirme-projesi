from datetime import date, timedelta

import pytest

from src.validators import (
    aciklamayi_dogrula,
    ayi_dogrula,
    kategori_adini_dogrula,
    tarihi_dogrula,
    tipi_dogrula,
    tutari_dogrula,
)


def test_tutar_pozitif_kabul():
    assert tutari_dogrula(123.456) == 123.46


def test_tutar_sifir_reddet():
    with pytest.raises(ValueError, match="sıfırdan büyük"):
        tutari_dogrula(0)


def test_tutar_negatif_reddet():
    with pytest.raises(ValueError, match="sıfırdan büyük"):
        tutari_dogrula(-10)


def test_tutar_gecersiz_metin_reddet():
    with pytest.raises(ValueError, match="sayısal"):
        tutari_dogrula("abc")


def test_tutar_sonsuz_reddet():
    with pytest.raises(ValueError, match="geçerli"):
        tutari_dogrula(float("inf"))


def test_tarih_bugun_kabul():
    bugun = date.today()
    assert tarihi_dogrula(bugun) == bugun


def test_tarih_iso_string_kabul():
    assert tarihi_dogrula("2026-01-15") == date(2026, 1, 15)


def test_tarih_gelecek_reddet():
    yarin = date.today() + timedelta(days=1)
    with pytest.raises(ValueError, match="Gelecek tarih"):
        tarihi_dogrula(yarin)


def test_tip_bos_reddet():
    with pytest.raises(ValueError):
        tipi_dogrula("")


def test_tip_gecersiz_reddet():
    with pytest.raises(ValueError, match="gelir"):
        tipi_dogrula("bilinmeyen")


def test_tip_gelir_kabul():
    assert tipi_dogrula("GELIR".lower()) == "gelir"


def test_aciklama_none_none_dondurur():
    assert aciklamayi_dogrula(None) is None


def test_aciklama_bos_none_dondurur():
    assert aciklamayi_dogrula("   ") is None


def test_aciklama_200_kabul():
    metin = "a" * 200
    assert aciklamayi_dogrula(metin) == metin


def test_aciklama_201_reddet():
    with pytest.raises(ValueError, match="200"):
        aciklamayi_dogrula("a" * 201)


def test_kategori_adi_bos_reddet():
    with pytest.raises(ValueError, match="boş"):
        kategori_adini_dogrula("   ")


def test_kategori_adi_uzun_reddet():
    with pytest.raises(ValueError, match="40"):
        kategori_adini_dogrula("x" * 41)


def test_kategori_adi_trim():
    assert kategori_adini_dogrula("  Market  ") == "Market"


def test_ay_gecerli_kabul():
    assert ayi_dogrula("2026-04") == "2026-04"


def test_ay_gecersiz_reddet():
    with pytest.raises(ValueError, match="YYYY-MM"):
        ayi_dogrula("2026-4")


def test_ay_ay_sinir_reddet():
    with pytest.raises(ValueError):
        ayi_dogrula("2026-13")
