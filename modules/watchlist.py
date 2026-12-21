import streamlit as st
from database.db_manager import get_watchlist,remove_watchlist
from modules.common import page_header

def render(ctx):
    page_header("My Watchlist","Your saved investment ideas, stored locally in SQLite.")
    user=ctx["username"]; items=get_watchlist(user)
    if not items: st.info("Your watchlist is empty. Add options from the Investment Explorer."); return
    for item in items:
        c1,c2=st.columns([5,1]); c1.markdown(f"<div class='list-card'>{item}</div>",unsafe_allow_html=True)
        if c2.button("Remove",key=f"remove_watch_{item}"):
            remove_watchlist(user,item); st.rerun()
