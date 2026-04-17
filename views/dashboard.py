from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from src import analytics, utils


def _ay_formatla(ay: str) -> str:
    return utils.ay_formatla(ay) or ay


def _kpi_degeri(ozet: dict[str, Any] | None, anahtar: str) -> float:
    if not ozet:
        return 0.0
    deger = ozet.get(anahtar, 0) or 0
    try:
        return float(deger)
    except (TypeError, ValueError):
        return 0.0


def _tarih_metni(ham: Any) -> str:
    if hasattr(ham, "strftime"):
        return ham.strftime("%d.%m.%Y")
    metin = str(ham)
    try:
        return pd.to_datetime(metin).strftime("%d.%m.%Y")
    except Exception:
        return metin


def render() -> None:
    st.title("Cüzdanım — Ana Sayfa")
    st.caption("Bu ayki finansal durumunuzun özeti ve son hareketler.")

    aylar = utils.son_n_ay_listesi(12) or [utils.bu_ay()]
    aylar_yeni_onde = list(reversed(aylar))

    secili_ay = st.selectbox(
        "Ay",
        options=aylar_yeni_onde,
        format_func=_ay_formatla,
        index=0,
        key="dashboard_secili_ay",
    )

    try:
        ozet = analytics.aylik_ozet(secili_ay)
    except Exception as hata:
        st.error(f"Özet hesaplanamadı: {hata}")
        ozet = None

    toplam_gelir = _kpi_degeri(ozet, "toplam_gelir")
    toplam_gider = _kpi_degeri(ozet, "toplam_gider")
    net_bakiye = _kpi_degeri(ozet, "net")

    k1, k2, k3 = st.columns(3)
    k1.metric("Toplam Gelir", utils.para_formatla(toplam_gelir))
    k2.metric("Toplam Gider", utils.para_formatla(toplam_gider))
    k3.metric("Net Bakiye", utils.para_formatla(net_bakiye))

    st.divider()
    st.subheader("Son 5 İşlem")

    try:
        son_islemler = analytics.son_islemler(limit=5) or []
    except Exception as hata:
        st.error(f"İşlemler yüklenemedi: {hata}")
        son_islemler = []

    if not son_islemler:
        st.info("Henüz işlem kaydı yok. Sol menüden 'İşlem Ekle' diyerek başlayın.")
        return

    satirlar = []
    for islem in son_islemler:
        satirlar.append(
            {
                "Tarih": _tarih_metni(islem.get("tarih")),
                "Kategori": islem.get("kategori_ad") or "—",
                "Tip": "Gelir" if islem.get("tip") == "gelir" else "Gider",
                "Tutar": utils.para_formatla(float(islem.get("tutar") or 0)),
                "Açıklama": islem.get("aciklama") or "",
            }
        )

    df = pd.DataFrame(satirlar)
    st.dataframe(
        df,
        hide_index=True,
        use_container_width=True,
        key="dashboard_son_islemler_tablo",
    )
