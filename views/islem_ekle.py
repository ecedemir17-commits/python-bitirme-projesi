from __future__ import annotations

from datetime import date
from typing import Optional

import streamlit as st

from src import utils, validators
from src.models import Kategori
from src.repository import islem_ekle as islem_ekle_repo
from src.repository import kategorileri_listele


def _tip_etiketinden_deger(etiket: str) -> str:
    return "gelir" if etiket == "Gelir" else "gider"


def _kategori_listele_guvenli(tip: str) -> list[Kategori]:
    try:
        return list(kategorileri_listele(tip=tip) or [])
    except Exception as hata:
        st.error(f"Kategoriler yüklenemedi: {hata}")
        return []


def _kategori_label(kategori: Optional[Kategori]) -> str:
    if kategori is None:
        return "—"
    return kategori.ad


def render() -> None:
    st.title("Yeni İşlem Ekle")
    st.caption("Gelir ve gider hareketlerinizi bu formdan ekleyebilirsiniz.")

    tip_etiketi = st.radio(
        "Tip",
        options=["Gelir", "Gider"],
        horizontal=True,
        key="islem_ekle_tip",
    )
    tip_deger = _tip_etiketinden_deger(tip_etiketi)

    kategoriler = _kategori_listele_guvenli(tip_deger)

    if not kategoriler:
        st.warning(
            "Bu tipte kategori bulunmuyor. Önce 'Kategoriler' sayfasından ekleyin."
        )
        st.button(
            "Kaydet",
            disabled=True,
            use_container_width=True,
            key="islem_ekle_submit_disabled",
        )
        return

    with st.form("islem_ekle_form", clear_on_submit=True):
        tarih_degeri = st.date_input(
            "Tarih",
            value=date.today(),
            max_value=date.today(),
            format="DD.MM.YYYY",
            key="islem_ekle_tarih",
        )
        tutar_degeri = st.number_input(
            "Tutar (₺)",
            min_value=0.01,
            step=1.0,
            format="%.2f",
            key="islem_ekle_tutar",
        )
        secilen_kategori = st.selectbox(
            "Kategori",
            options=kategoriler,
            format_func=_kategori_label,
            key="islem_ekle_kategori",
        )
        aciklama_degeri = st.text_area(
            "Açıklama (isteğe bağlı)",
            max_chars=200,
            placeholder="Örn. market alışverişi",
            key="islem_ekle_aciklama",
        )
        gonderildi = st.form_submit_button(
            "Kaydet",
            use_container_width=True,
            type="primary",
        )

    if not gonderildi:
        return

    try:
        tutar_norm = validators.tutari_dogrula(tutar_degeri)
        tarih_norm = validators.tarihi_dogrula(tarih_degeri)
        tip_norm = validators.tipi_dogrula(tip_deger)
        aciklama_norm = validators.aciklamayi_dogrula(aciklama_degeri)
    except ValueError as hata:
        st.error(str(hata))
        return
    except Exception as hata:
        st.error(f"Doğrulama sırasında hata oluştu: {hata}")
        return

    if secilen_kategori is None or secilen_kategori.id is None:
        st.error("Kategori seçimi zorunludur.")
        return

    try:
        islem_ekle_repo(
            tarih=tarih_norm,
            tutar=tutar_norm,
            tip=tip_norm,
            kategori_id=secilen_kategori.id,
            aciklama=aciklama_norm,
        )
    except Exception as hata:
        st.error(f"İşlem kaydedilemedi: {hata}")
        return

    st.success(f"İşlem kaydedildi. ({utils.para_formatla(tutar_norm)})")
    st.rerun()
