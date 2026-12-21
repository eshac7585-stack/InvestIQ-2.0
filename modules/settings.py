import streamlit as st
from modules.common import page_header
from config.settings import APP_NAME,COLORS

def render(ctx):
    page_header("Settings & About","Application information, data boundaries and local preferences.")
    st.subheader(APP_NAME)
    st.write("Explore. Analyze. Protect. Invest.")
    st.markdown("**Theme palette**")
    cols=st.columns(len(COLORS))
    for col,(name,value) in zip(cols,COLORS.items()):
        with col:
            st.markdown(f"<div style='background:{value};height:46px;border-radius:10px;border:1px solid #ddd'></div><small>{name}<br>{value}</small>",unsafe_allow_html=True)
    st.divider()
    st.markdown("### Important project boundaries")
    st.markdown("- Investment matching is rule-based and educational, not personalized financial advice.\n- Calculator outputs are estimates based on user-entered assumptions.\n- Scheme rates and rules must be checked against current official notifications.\n- Security checks identify indicators; they cannot prove a website or message is safe or fraudulent.\n- Official updates are fetched on demand; background monitoring requires a separate deployed worker.\n- Demo credentials are for local classroom use only and must be replaced before public deployment.")
    st.caption("Local database: database/investiq.sqlite3. Back up this file before moving or deleting the project.")
