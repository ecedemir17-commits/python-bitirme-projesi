from __future__ import annotations

from typing import Optional

import streamlit as st

from src import analytics, utils, validators
from src.models import Kategori
from src.repository import (
    butce_belirle,
    butce_sil,
    butceleri_listele,
    kategorileri_listele,
)


def _ay_formatla_etiket(ay: str) -> str:
    return utils.ay_formatla(ay) or ay


def _gider_kategorileri() -> list[Kategori]:
    try:
        return list(kategorileri_listele(tip="gider") or [])
    except Exception as hata:
        st.error(f"Kategoriler yüklenemedi: {hata}")
        return []


def _ay_harcama_haritasi(ay: str) -> dict[int, float]:
    """Belirli ayın kategori bazlı gider toplamlarını id->toplam dict döner."""
    try:
        veri = analytics.kategori_dagilimi(ay, "gider") or []
    except Exception as hata:
        st.error(f"Harcama verisi alınamadı: {hata}")
        return {}
    try:
        tum_kategoriler = kategorileri_listele() or []
    except Exception:
        tum_kategoriler = []
    ad_to_id = {k.ad: int(k.id) for k in tum_kategoriler if k.id is not None}
    harita: dict[int, float] = {}
    for kayit in veri:
        kat_ad = kayit.get("kategori_ad")
        if kat_ad in ad_to_id:
            harita[ad_to_id[kat_ad]] = float(kayit.get("toplam") or 0)
    return harita


def _limit_ekle_formu(gider_kategorileri: list[Kategori], varsayilan_ay: str) -> None:
    st.subheader("Yeni Limit Belirle")
    with st.form("butce_ekle_form", clear_on_submit=True):
        kategori = st.selectbox(
            "Kategori (Gider)",
            options=gider_kategorileri,
            format_func=lambda k: k.ad,
            key="butce_kategori",
        )
        ay_degeri = st.text_input(
            "Ay (YYYY-AA)",
            value=varsayilan_ay,
            max_chars=7,
            help="Örn. 2026-04",
            key="butce_ay",
        )
        limit_tutari = st.number_input(
            "Limit Tutarı (₺)",
            min_value=0.01,
            step=10.0,
            format="%.2f",
            key="butce_limit_tutar",
        )
        gonder = st.form_submit_button(
            "Kaydet", type="primary", use_container_width=True
        )

    if not gonder:
        return

    try:
        tutar_norm = validators.tutari_dogrula(limit_tutari)
        ay_norm = validators.ayi_dogrula(ay_degeri)
    except ValueError as hata:
        st.error(str(hata))
        return
    except Exception as hata:
        st.error(f"Doğrulama hatası: {hata}")
        return

    if kategori is None or kategori.id is None:
        st.error("Kategori seçimi zorunludur.")
        return

    try:
        butce_belirle(
            kategori_id=kategori.id,
            ay=ay_norm,
            limit_tutar=tutar_norm,
        )
    except Exception as hata:
        st.error(f"Bütçe kaydedilemedi: {hata}")
        return

    st.success("Bütçe limiti kaydedildi.")
    st.rerun()


def _limit_tablosu(ay: str, gider_kategorileri: list[Kategori]) -> None:
    try:
        limitler = butceleri_listele(ay=ay) or []
    except Exception as hata:
        st.error(f"Bütçe listesi alınamadı: {hata}")
        limitler = []

    if not limitler:
        st.info("Bu ay için tanımlı bütçe limiti yok.")
        return

    harcama_haritasi = _ay_harcama_haritasi(ay)

    for butce in limitler:
        kategori_id: Optional[int] = butce.get("kategori_id")
        if kategori_id is None:
            continue
        kategori_adi = butce.get("kategori_ad") or f"#{kategori_id}"
        limit = float(butce.get("limit_tutar") or 0)
        harcama = float(harcama_haritasi.get(int(kategori_id), 0.0))
        kalan = limit - harcama
        oran = min(max(harcama / limit if limit > 0 else 0.0, 0.0), 1.0)

        with st.container(border=True):
            st.markdown(f"**{kategori_adi}**")
            sut1, sut2, sut3 = st.columns(3)
            sut1.metric("Limit", utils.para_formatla(limit))
            sut2.metric("Harcama", utils.para_formatla(harcama))
            sut3.metric("Kalan", utils.para_formatla(kalan))
            st.progress(oran, text=f"Doluluk: %{int(oran * 100)}")

            if harcama > limit:
                st.error(
                    f"Limit aşıldı. {utils.para_formatla(harcama - limit)} "
                    "fazla harcama var."
                )

            if st.button(
                "Sil",
                key=f"butce_sil_{kategori_id}_{ay}",
            ):
                try:
                    butce_sil(kategori_id=int(kategori_id), ay=ay)
                except Exception as hata:
                    st.error(f"Bütçe silinemedi: {hata}")
                else:
                    st.success("Bütçe silindi.")
                    st.rerun()


def render() -> None:
    st.title("Bütçe Limitleri")
    st.caption("Kategori başına aylık harcama limiti belirleyin ve takip edin.")

    aylar = utils.son_n_ay_listesi(12) or [utils.bu_ay()]
    aylar_yeni_onde = list(reversed(aylar))
    secili_ay = st.selectbox(
        "Ay",
        options=aylar_yeni_onde,
        format_func=_ay_formatla_etiket,
        index=0,
        key="butce_secili_ay",
    )

    gider_kategorileri = _gider_kategorileri()

    if not gider_kategorileri:
        st.warning(
            "Bütçe limiti için önce 'Kategoriler' sayfasından gider kategorisi eklemelisiniz."
        )
        return

    _limit_tablosu(secili_ay, gider_kategorileri)
    st.divider()
    _limit_ekle_formu(gider_kategorileri, secili_ay)
