from __future__ import annotations

from datetime import date
from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src import analytics, utils
from src.repository import kategorileri_listele


def _ay_formatla_etiket(ay: str) -> str:
    return utils.ay_formatla(ay) or ay


def _guvenli_cagri(fn, *args, **kwargs) -> Any:
    try:
        return fn(*args, **kwargs)
    except Exception as hata:
        st.error(f"Rapor verisi hesaplanamadı: {hata}")
        return None


def _renk_haritasi() -> dict[str, str]:
    try:
        kategoriler = kategorileri_listele() or []
    except Exception:
        return {}
    return {k.ad: (k.renk or "#3498db") for k in kategoriler}


def _pasta_grafigi(ay: str) -> None:
    st.caption("Seçili ayın gider kategorilerine göre harcama dağılımı.")
    veri = _guvenli_cagri(analytics.kategori_dagilimi, ay, "gider")

    if not veri:
        st.info("Bu ay için gider verisi bulunmuyor.")
        return

    df = pd.DataFrame(veri)
    if df.empty:
        st.info("Bu ay için gider verisi bulunmuyor.")
        return

    renk_haritasi = _renk_haritasi()

    fig = px.pie(
        df,
        names="kategori_ad",
        values="toplam",
        color="kategori_ad",
        color_discrete_map=renk_haritasi,
        title="Kategori Dağılımı (Gider)",
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    st.plotly_chart(fig, use_container_width=True, key="rapor_pasta_grafigi")


def _trend_grafigi() -> None:
    st.caption("Son 12 ayın gelir ve gider karşılaştırması.")
    aylar = utils.son_n_ay_listesi(12)
    if not aylar:
        st.info("Trend için yeterli veri yok.")
        return
    baslangic_ay, bitis_ay = aylar[0], aylar[-1]
    veri = _guvenli_cagri(analytics.aylik_trend, baslangic_ay, bitis_ay)

    if not veri:
        st.info("Trend için yeterli veri yok.")
        return

    df = pd.DataFrame(veri)
    if df.empty:
        st.info("Trend için yeterli veri yok.")
        return

    df = df.sort_values("ay")
    df["ay_etiket"] = df["ay"].apply(_ay_formatla_etiket)

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=df["ay_etiket"],
            y=df["gelir"],
            name="Gelir",
            marker_color="#2ecc71",
        )
    )
    fig.add_trace(
        go.Bar(
            x=df["ay_etiket"],
            y=df["gider"],
            name="Gider",
            marker_color="#e74c3c",
        )
    )
    fig.update_layout(
        barmode="group",
        title="Aylık Gelir-Gider Trendi",
        xaxis_title="Ay",
        yaxis_title="Tutar (₺)",
    )
    st.plotly_chart(fig, use_container_width=True, key="rapor_trend_grafigi")


def _kumulatif_grafigi() -> None:
    st.caption("Zaman içinde toplam bakiyenizin değişimi.")
    bugun = date.today()
    baslangic = bugun.replace(day=1)
    try:
        baslangic = baslangic.replace(year=baslangic.year - 1)
    except ValueError:
        pass

    veri = _guvenli_cagri(analytics.kumulatif_bakiye, baslangic, bugun)

    if not veri:
        st.info("Kümülatif bakiye için veri yok.")
        return

    df = pd.DataFrame(veri)
    if df.empty:
        st.info("Kümülatif bakiye için veri yok.")
        return

    df["tarih"] = pd.to_datetime(df["tarih"])

    fig = px.line(
        df,
        x="tarih",
        y="bakiye",
        title="Kümülatif Bakiye",
        markers=False,
    )
    fig.update_layout(xaxis_title="Tarih", yaxis_title="Bakiye (₺)")
    st.plotly_chart(fig, use_container_width=True, key="rapor_kumulatif_grafigi")


def render() -> None:
    st.title("Raporlar & Analitik")
    st.caption("Harcama alışkanlıklarınızı görselleştiren grafikler.")

    aylar = utils.son_n_ay_listesi(12) or [utils.bu_ay()]
    aylar_yeni_onde = list(reversed(aylar))
    secili_ay = st.selectbox(
        "Ay",
        options=aylar_yeni_onde,
        format_func=_ay_formatla_etiket,
        index=0,
        key="rapor_secili_ay",
    )

    sol, sag = st.columns(2)
    with sol:
        _pasta_grafigi(secili_ay)
    with sag:
        _trend_grafigi()

    st.divider()
    _kumulatif_grafigi()
