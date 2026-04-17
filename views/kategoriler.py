from __future__ import annotations

import pandas as pd
import streamlit as st

from src import validators
from src.models import Kategori
from src.repository import (
    KategoriKullanimdaError,
    islemleri_listele,
    kategori_ekle,
    kategori_guncelle,
    kategori_sil,
    kategorileri_listele,
)


def _kategori_islem_sayilari() -> dict[int, int]:
    try:
        tum_islemler = islemleri_listele() or []
    except Exception:
        return {}
    sayac: dict[int, int] = {}
    for islem in tum_islemler:
        kid = islem.get("kategori_id")
        if kid is None:
            continue
        sayac[int(kid)] = sayac.get(int(kid), 0) + 1
    return sayac


def _kategori_listesi(tip: str) -> list[Kategori]:
    try:
        return list(kategorileri_listele(tip=tip) or [])
    except Exception as hata:
        st.error(f"Kategoriler yüklenemedi: {hata}")
        return []


def _kategori_silme_akisi(kategori: Kategori) -> None:
    onay_key = f"kategori_sil_onay_{kategori.id}"
    onay = st.checkbox(
        f"'{kategori.ad}' kategorisini silmek istediğime eminim.",
        key=onay_key,
    )
    if not st.button(
        "Sil",
        type="primary",
        disabled=not onay,
        key=f"kategori_sil_uygula_{kategori.id}",
        use_container_width=True,
    ):
        return

    if kategori.id is None:
        st.error("Geçersiz kategori kimliği.")
        return

    try:
        kategori_sil(kategori_id=kategori.id)
    except KategoriKullanimdaError as hata:
        kategori_adi = getattr(hata, "kategori_adi", kategori.ad) or kategori.ad
        islem_sayisi = getattr(hata, "islem_sayisi", 0) or 0
        st.error(
            f"'{kategori_adi}' kategorisinde {islem_sayisi} adet işlem kayıtlı. "
            "Önce bu işlemleri silin veya başka kategoriye taşıyın."
        )
        return
    except Exception as hata:
        st.error(f"Kategori silinemedi: {hata}")
        return

    st.success("Kategori silindi.")
    st.session_state["kategoriler_silinecek_id"] = None
    st.rerun()


def _kategori_duzenleme_formu(kategori: Kategori) -> None:
    with st.form(f"kategori_duzenle_form_{kategori.id}"):
        yeni_ad = st.text_input(
            "Ad",
            value=kategori.ad,
            max_chars=40,
            key=f"kategori_duzenle_ad_{kategori.id}",
        )
        yeni_renk = st.color_picker(
            "Renk",
            value=kategori.renk or "#3498db",
            key=f"kategori_duzenle_renk_{kategori.id}",
        )
        sut1, sut2 = st.columns(2)
        kaydet = sut1.form_submit_button(
            "Güncelle", type="primary", use_container_width=True
        )
        vazgec = sut2.form_submit_button("Vazgeç", use_container_width=True)

    if vazgec:
        st.session_state["kategoriler_duzenlenen_id"] = None
        st.rerun()
        return

    if not kaydet:
        return

    try:
        ad_norm = validators.kategori_adini_dogrula(yeni_ad)
    except ValueError as hata:
        st.error(str(hata))
        return
    except Exception as hata:
        st.error(f"Doğrulama hatası: {hata}")
        return

    if kategori.id is None:
        st.error("Geçersiz kategori kimliği.")
        return

    try:
        kategori_guncelle(kategori_id=kategori.id, ad=ad_norm, renk=yeni_renk)
    except Exception as hata:
        st.error(f"Kategori güncellenemedi: {hata}")
        return

    st.success("Kategori güncellendi.")
    st.session_state["kategoriler_duzenlenen_id"] = None
    st.rerun()


def _yeni_kategori_formu(tip: str) -> None:
    baslik = (
        "Yeni Gelir Kategorisi Ekle" if tip == "gelir" else "Yeni Gider Kategorisi Ekle"
    )
    with st.expander(baslik):
        with st.form(f"kategori_yeni_form_{tip}", clear_on_submit=True):
            ad = st.text_input(
                "Ad",
                max_chars=40,
                placeholder="Örn. Market",
                key=f"kategori_yeni_ad_{tip}",
            )
            renk = st.color_picker(
                "Renk",
                value="#3498db",
                key=f"kategori_yeni_renk_{tip}",
            )
            gonder = st.form_submit_button(
                "Ekle", type="primary", use_container_width=True
            )

        if not gonder:
            return

        try:
            ad_norm = validators.kategori_adini_dogrula(ad)
        except ValueError as hata:
            st.error(str(hata))
            return
        except Exception as hata:
            st.error(f"Doğrulama hatası: {hata}")
            return

        try:
            kategori_ekle(ad=ad_norm, tip=tip, renk=renk)
        except Exception as hata:
            st.error(f"Kategori eklenemedi: {hata}")
            return

        st.success("Kategori eklendi.")
        st.rerun()


def _kategori_tablosu(
    kategoriler: list[Kategori],
    islem_sayilari: dict[int, int],
    tip: str,
) -> None:
    if not kategoriler:
        st.info("Bu tip için kayıtlı kategori yok.")
        return

    satirlar = []
    for kategori in kategoriler:
        satirlar.append(
            {
                "ID": kategori.id,
                "Ad": kategori.ad,
                "Renk": kategori.renk,
                "İşlem Sayısı": islem_sayilari.get(int(kategori.id or -1), 0),
            }
        )
    df = pd.DataFrame(satirlar)
    st.dataframe(
        df,
        hide_index=True,
        use_container_width=True,
        column_config={
            "ID": st.column_config.NumberColumn("ID", width="small"),
            "Ad": st.column_config.TextColumn("Ad"),
            "Renk": st.column_config.TextColumn("Renk (HEX)"),
            "İşlem Sayısı": st.column_config.NumberColumn("İşlem Sayısı"),
        },
        key=f"kategori_tablo_{tip}",
    )

    id_secenek = [k.id for k in kategoriler if k.id is not None]
    if not id_secenek:
        return

    secili_id = st.selectbox(
        "Kategori seç (ID)",
        options=id_secenek,
        key=f"kategori_secim_{tip}",
    )

    sut1, sut2 = st.columns(2)
    if sut1.button(
        "Düzenle",
        use_container_width=True,
        key=f"kategori_duzenle_btn_{tip}",
    ):
        st.session_state["kategoriler_duzenlenen_id"] = secili_id
        st.session_state["kategoriler_silinecek_id"] = None
    if sut2.button(
        "Sil",
        use_container_width=True,
        key=f"kategori_sil_btn_{tip}",
    ):
        st.session_state["kategoriler_silinecek_id"] = secili_id
        st.session_state["kategoriler_duzenlenen_id"] = None

    duzenlenen_id = st.session_state.get("kategoriler_duzenlenen_id")
    silinecek_id = st.session_state.get("kategoriler_silinecek_id")

    if duzenlenen_id is not None:
        eslesen = next((k for k in kategoriler if k.id == duzenlenen_id), None)
        if eslesen is not None:
            _kategori_duzenleme_formu(eslesen)

    if silinecek_id is not None:
        eslesen = next((k for k in kategoriler if k.id == silinecek_id), None)
        if eslesen is not None:
            _kategori_silme_akisi(eslesen)


def render() -> None:
    st.title("Kategoriler")
    st.caption("Gelir ve gider kategorilerinizi ekleyin, düzenleyin veya kaldırın.")

    gelir_kategorileri = _kategori_listesi("gelir")
    gider_kategorileri = _kategori_listesi("gider")
    islem_sayilari = _kategori_islem_sayilari()

    gelir_tab, gider_tab = st.tabs(["Gelir Kategorileri", "Gider Kategorileri"])

    with gelir_tab:
        _kategori_tablosu(gelir_kategorileri, islem_sayilari, "gelir")
        _yeni_kategori_formu("gelir")

    with gider_tab:
        _kategori_tablosu(gider_kategorileri, islem_sayilari, "gider")
        _yeni_kategori_formu("gider")
