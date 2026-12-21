from __future__ import annotations
import streamlit as st

def page_header(title: str, subtitle: str, back: bool=True):
    if back:
        left,_=st.columns([1,5])
        with left:
            if st.button("← Dashboard",key=f"back_{title}",use_container_width=True):
                st.session_state.page="Dashboard"; st.session_state.nav_page="Dashboard"; st.rerun()
    st.markdown(f'<div class="page-kicker">INVESTIQ 2.0</div><h1 class="page-title">{title}</h1><p class="page-subtitle">{subtitle}</p>',unsafe_allow_html=True)

def money(value: float) -> str:
    return f"₹{value:,.2f}"

def safe_text(value) -> str:
    if value is None: return "Not available in the supplied data"
    try:
        import pandas as pd
        if pd.isna(value): return "Not available in the supplied data"
    except Exception: pass
    text=str(value).strip()
    return text if text else "Not available in the supplied data"
