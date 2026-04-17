from __future__ import annotations

from datetime import date
from typing import Any, Optional

import pandas as pd
import streamlit as st

from src import utils, validators
from src.models import Kategori
from src.repository import (
    islem_getir,
    islem_guncelle,
    islem_sil,
    islemleri_listele,
    kategorileri_listele,
)


def _ayin_ilk_gunu(bugun: date) -> date:
    return bugun.replace(day=1)


def _tum_kategoriler() -> list[Kategori]:
    try:
        return list(kategorileri_listele() or [])
    except Exception as hata:
        st.error(f"Kategoriler yüklenemedi: {hata}")
        return []


def _tip_kodu(etiket: str) -> Optional[str]:
    if etiket == "Gelir":
        return "gelir"
    if etiket == "Gider":
        return "gider"
    return None


def _tip_etiketi(kod: str) -> str:
    return "Gelir" if kod == "gelir" else "Gider"


def _tarih_parse(ham: Any) -> date:
    if isinstance(ham, date):
        return ham
    return date.fromisoformat(str(ham))


def _filtreli_listele(
    baslangic: date,
    bitis: date,
    tip_kodu: Optional[str],
    kategori_id: Optional[int],
    arama: str,
) -> list[dict]:
    try:
        sonuc = (
            islemleri_listele(
                baslangic=baslangic,
                bitis=bitis,
                tip=tip_kodu,
                kategori_id=kategori_id,
                arama=arama.strip() if arama else None,
            )
            or []
        )
    except Exception as hata:
        st.error(f"İşlemler yüklenemedi: {hata}")
        return []
    return list(sonuc)


def _islem_duzenleme_paneli(
    islem: dict,
    kategoriler: list[Kategori],
) -> None:
    st.subheader("İşlemi Düzenle")

    mevcut_tip = islem.get("tip", "gider")
    ayni_tip_kategoriler = [k for k in kategoriler if k.tip == mevcut_tip]
    if not ayni_tip_kategoriler:
        ayni_tip_kategoriler = kategoriler

    kategori_idx = 0
    for i, k in enumerate(ayni_tip_kategoriler):
        if k.id == islem.get("kategori_id"):
            kategori_idx = i
            break

    islem_id = int(islem["id"])

    with st.form(f"islem_listesi_duzenle_form_{islem_id}"):
        yeni_tarih = st.date_input(
            "Tarih",
            value=_tarih_parse(islem.get("tarih")),
            max_value=date.today(),
            format="DD.MM.YYYY",
            key=f"islem_listesi_duzenle_tarih_{islem_id}",
        )
        yeni_tutar = st.number_input(
            "Tutar (₺)",
            min_value=0.01,
            value=float(islem.get("tutar") or 0) or 0.01,
            step=1.0,
            format="%.2f",
            key=f"islem_listesi_duzenle_tutar_{islem_id}",
        )
        yeni_tip_etiket = st.radio(
            "Tip",
            options=["Gelir", "Gider"],
            index=0 if mevcut_tip == "gelir" else 1,
            horizontal=True,
            key=f"islem_listesi_duzenle_tip_{islem_id}",
        )
        yeni_kategori = st.selectbox(
            "Kategori",
            options=ayni_tip_kategoriler,
            format_func=lambda k: k.ad,
            index=min(kategori_idx, max(len(ayni_tip_kategoriler) - 1, 0)),
            key=f"islem_listesi_duzenle_kategori_{islem_id}",
        )
        yeni_aciklama = st.text_area(
            "Açıklama (isteğe bağlı)",
            value=islem.get("aciklama") or "",
            max_chars=200,
            key=f"islem_listesi_duzenle_aciklama_{islem_id}",
        )
        sutun1, sutun2 = st.columns(2)
        kaydet = sutun1.form_submit_button(
            "Güncelle", type="primary", use_container_width=True
        )
        vazgec = sutun2.form_submit_button("Vazgeç", use_container_width=True)

    if vazgec:
        st.session_state["islem_listesi_duzenlenen_id"] = None
        st.rerun()
        return

    if not kaydet:
        return

    yeni_tip_kod = _tip_kodu(yeni_tip_etiket) or mevcut_tip

    try:
        tutar_norm = validators.tutari_dogrula(yeni_tutar)
        tarih_norm = validators.tarihi_dogrula(yeni_tarih)
        tip_norm = validators.tipi_dogrula(yeni_tip_kod)
        aciklama_norm = validators.aciklamayi_dogrula(yeni_aciklama)
    except ValueError as hata:
        st.error(str(hata))
        return
    except Exception as hata:
        st.error(f"Doğrulama hatası: {hata}")
        return

    if yeni_kategori is None or yeni_kategori.id is None:
        st.error("Kategori seçimi zorunludur.")
        return

    try:
        islem_guncelle(
            islem_id=islem_id,
            tarih=tarih_norm,
            tutar=tutar_norm,
            tip=tip_norm,
            kategori_id=yeni_kategori.id,
            aciklama=aciklama_norm,
        )
    except Exception as hata:
        st.error(f"Güncelleme başarısız: {hata}")
        return

    st.success("İşlem güncellendi.")
    st.session_state["islem_listesi_duzenlenen_id"] = None
    st.rerun()


def _islem_silme_paneli(islem: dict) -> None:
    st.subheader("İşlemi Sil")
    islem_id = int(islem["id"])
    tarih_obj = _tarih_parse(islem.get("tarih"))
    tarih_metni = tarih_obj.strftime("%d.%m.%Y")
    st.warning(
        f"{tarih_metni} tarihli {utils.para_formatla(float(islem.get('tutar') or 0))} "
        "tutarındaki işlemi silmek üzeresiniz. Bu işlem geri alınamaz."
    )
    onay = st.checkbox(
        "Silmek istediğime eminim.",
        key=f"islem_listesi_sil_onay_{islem_id}",
    )
    sutun1, sutun2 = st.columns(2)
    sil_butonu = sutun1.button(
        "Sil",
        type="primary",
        disabled=not onay,
        use_container_width=True,
        key=f"islem_listesi_sil_butonu_{islem_id}",
    )
    vazgec = sutun2.button(
        "Vazgeç",
        use_container_width=True,
        key=f"islem_listesi_sil_vazgec_{islem_id}",
    )

    if vazgec:
        st.session_state["islem_listesi_silinecek_id"] = None
        st.rerun()
        return

    if not sil_butonu:
        return

    try:
        islem_sil(islem_id=islem_id)
    except Exception as hata:
        st.error(f"İşlem silinemedi: {hata}")
        return

    st.success("İşlem silindi.")
    st.session_state["islem_listesi_silinecek_id"] = None
    st.rerun()


def render() -> None:
    st.title("İşlemler")
    st.caption("Tüm gelir ve gider kayıtlarınızı filtreleyin, düzenleyin veya silin.")

    kategoriler = _tum_kategoriler()
    kategori_harita_id: dict[int, Kategori] = {
        k.id: k for k in kategoriler if k.id is not None
    }

    bugun = date.today()
    ayin_basi = _ayin_ilk_gunu(bugun)

    sut1, sut2, sut3, sut4, sut5 = st.columns([1, 1, 1, 1, 2])

    baslangic_degeri = sut1.date_input(
        "Başlangıç",
        value=ayin_basi,
        format="DD.MM.YYYY",
        key="islem_listesi_baslangic",
    )
    bitis_degeri = sut2.date_input(
        "Bitiş",
        value=bugun,
        format="DD.MM.YYYY",
        key="islem_listesi_bitis",
    )
    tip_secim = sut3.selectbox(
        "Tip",
        options=["Tümü", "Gelir", "Gider"],
        key="islem_listesi_filtre_tip",
    )

    kategori_adlari = ["Tümü"] + [k.ad for k in kategoriler]
    kategori_secim_adi = sut4.selectbox(
        "Kategori",
        options=kategori_adlari,
        key="islem_listesi_filtre_kategori_adi",
    )
    arama_metni = sut5.text_input(
        "Ara (açıklama)",
        placeholder="örn. market",
        key="islem_listesi_arama",
    )

    tip_kod = _tip_kodu(tip_secim)
    kategori_id: Optional[int] = None
    if kategori_secim_adi != "Tümü":
        eslesen = next((k for k in kategoriler if k.ad == kategori_secim_adi), None)
        kategori_id = eslesen.id if eslesen else None

    islemler = _filtreli_listele(
        baslangic=baslangic_degeri,
        bitis=bitis_degeri,
        tip_kodu=tip_kod,
        kategori_id=kategori_id,
        arama=arama_metni,
    )

    if not islemler:
        st.info("Filtrelere uygun işlem bulunamadı.")
    else:
        satirlar = []
        for islem in islemler:
            kategori_adi = (
                islem.get("kategori_ad")
                or (
                    kategori_harita_id.get(islem.get("kategori_id"))
                    and kategori_harita_id[islem["kategori_id"]].ad
                )
                or "—"
            )
            satirlar.append(
                {
                    "ID": islem.get("id"),
                    "Tarih": _tarih_parse(islem.get("tarih")),
                    "Tip": _tip_etiketi(islem.get("tip", "gider")),
                    "Kategori": kategori_adi,
                    "Tutar": utils.para_formatla(float(islem.get("tutar") or 0)),
                    "Açıklama": islem.get("aciklama") or "",
                }
            )
        df = pd.DataFrame(satirlar)
        st.dataframe(
            df,
            hide_index=True,
            use_container_width=True,
            column_config={
                "ID": st.column_config.NumberColumn("ID", width="small"),
                "Tarih": st.column_config.DateColumn("Tarih", format="DD.MM.YYYY"),
                "Tip": st.column_config.TextColumn("Tip"),
                "Kategori": st.column_config.TextColumn("Kategori"),
                "Tutar": st.column_config.TextColumn("Tutar"),
                "Açıklama": st.column_config.TextColumn("Açıklama"),
            },
            key="islem_listesi_tablo",
        )

    st.divider()
    st.subheader("Seçili İşlemi Düzenle veya Sil")

    if not islemler:
        st.caption("Önce filtrelere uygun bir işlem bulmalısınız.")
        return

    id_secenekleri = [
        int(islem["id"]) for islem in islemler if islem.get("id") is not None
    ]
    if not id_secenekleri:
        return

    secili_id = st.selectbox(
        "İşlem seç (ID)",
        options=id_secenekleri,
        key="islem_listesi_secili_id",
    )

    sutun1, sutun2 = st.columns(2)
    if sutun1.button(
        "Düzenle",
        use_container_width=True,
        key="islem_listesi_duzenle_btn",
    ):
        st.session_state["islem_listesi_duzenlenen_id"] = secili_id
        st.session_state["islem_listesi_silinecek_id"] = None
    if sutun2.button(
        "Sil",
        use_container_width=True,
        key="islem_listesi_sil_btn",
    ):
        st.session_state["islem_listesi_silinecek_id"] = secili_id
        st.session_state["islem_listesi_duzenlenen_id"] = None

    duzenlenen_id = st.session_state.get("islem_listesi_duzenlenen_id")
    silinecek_id = st.session_state.get("islem_listesi_silinecek_id")

    if duzenlenen_id is not None:
        try:
            islem = islem_getir(islem_id=int(duzenlenen_id))
        except Exception as hata:
            st.error(f"İşlem getirilemedi: {hata}")
            islem = None
        if islem is None:
            st.warning("Seçili işlem bulunamadı.")
            st.session_state["islem_listesi_duzenlenen_id"] = None
        else:
            _islem_duzenleme_paneli(islem, kategoriler)

    if silinecek_id is not None:
        try:
            islem = islem_getir(islem_id=int(silinecek_id))
        except Exception as hata:
            st.error(f"İşlem getirilemedi: {hata}")
            islem = None
        if islem is None:
            st.warning("Seçili işlem bulunamadı.")
            st.session_state["islem_listesi_silinecek_id"] = None
        else:
            _islem_silme_paneli(islem)
