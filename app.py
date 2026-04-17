from __future__ import annotations

import streamlit as st

st.set_page_config(page_title="Cüzdanım", page_icon="💰", layout="wide")

from src.database import init_db  

init_db()

from views import (  
    butce,
    dashboard,
    islem_ekle,
    islem_listesi,
    kategoriler,
    raporlar,
)

pages = [
    st.Page(dashboard.render, title="Ana Sayfa", url_path="dashboard", default=True),
    st.Page(islem_ekle.render, title="İşlem Ekle", url_path="islem-ekle"),
    st.Page(islem_listesi.render, title="İşlemler", url_path="islemler"),
    st.Page(kategoriler.render, title="Kategoriler", url_path="kategoriler"),
    st.Page(raporlar.render, title="Raporlar", url_path="raporlar"),
    st.Page(butce.render, title="Bütçe", url_path="butce"),
]

navigation = st.navigation(pages)
navigation.run()
