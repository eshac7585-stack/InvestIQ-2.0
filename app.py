"""InvestIQ 2.0 — educational investment, financial awareness and security platform."""
from __future__ import annotations
import hashlib, hmac
from pathlib import Path
import streamlit as st
from config.settings import APP_NAME,APP_TAGLINE,DEMO_USERS
from services.investment_engine import load_dataset
from database.db_manager import initialize,ensure_user
from modules import dashboard,investments,recommendations,calculators,portfolio,watchlist,rbi_schemes,security_centre,official_updates,reports,settings

st.set_page_config(page_title=APP_NAME,page_icon="💜",layout="wide",initial_sidebar_state="expanded")

CSS_TEXT = (Path(__file__).resolve().parent / "css" / "style.css").read_text(encoding="utf-8")
st.markdown(f"<style>{CSS_TEXT}</style>", unsafe_allow_html=True)

@st.cache_data(show_spinner="Loading the original investment workbook...")
def get_dataset():
    return load_dataset()

try:
    df=get_dataset()
    initialize()
except Exception as exc:
    st.error("InvestIQ could not initialize. Please check the project files and dependencies.")
    st.exception(exc)
    st.stop()


def verify_login(username: str,password: str) -> bool:
    stored=DEMO_USERS.get(username.strip().casefold())
    if not stored:return False
    candidate=hashlib.sha256(password.encode("utf-8")).hexdigest()
    return hmac.compare_digest(stored,candidate)

def login_screen():
    left,right=st.columns([1.15,1])
    with left:
        st.markdown('<div class="hero" style="margin-top:3rem;min-height:360px"><div class="hero-kicker">FINANCIAL INTELLIGENCE PLATFORM</div><h1>Invest smarter.<br>Stay safer.</h1><p>Explore investment options, understand government savings products, review suspicious links and follow official financial updates — all in one place.</p><div style="margin-top:28px;font-size:13px;color:#F4DDF2;font-weight:700">EXPLORE · ANALYZE · PROTECT · INVEST</div></div>',unsafe_allow_html=True)
    with right:
        st.markdown("<div style='height:45px'></div>",unsafe_allow_html=True)
        with st.container(border=True):
            st.image(str(Path(__file__).resolve().parent / "assets" / "logo.png"), width=92)
            st.markdown("<div style='text-align:center'><h2 style='margin:0'>Welcome to InvestIQ</h2><p style='color:#766D83'>Sign in to continue to your workspace</p></div>",unsafe_allow_html=True)
            with st.form("login_form"):
                username=st.text_input("Username",placeholder="Enter username")
                show_password=st.checkbox("Show password")
                password=st.text_input("Password",type="default" if show_password else "password",placeholder="Enter password")
                submitted=st.form_submit_button("Sign in",type="primary",use_container_width=True)
            if submitted:
                if verify_login(username,password):
                    st.session_state.authenticated=True; st.session_state.username=username.strip().casefold(); st.session_state.page="Dashboard"; st.session_state.nav_page="Dashboard"; ensure_user(st.session_state.username); st.rerun()
                else:st.error("Invalid username or password.")
            st.caption("Local demo accounts: investor / investiq123 · admin / admin123")
            st.caption("These are classroom-demo credentials, not production authentication.")

if not st.session_state.get("authenticated",False):
    login_screen(); st.stop()

pages={
 "Dashboard":dashboard.render,
 "Investment Explorer":investments.render,
 "Smart Recommendations":recommendations.render,
 "Calculators":calculators.render,
 "Virtual Portfolio":portfolio.render,
 "My Watchlist":watchlist.render,
 "RBI Scheme Centre":rbi_schemes.render,
 "Financial Security Centre":security_centre.render,
 "Official Intelligence":official_updates.render,
 "Reports Centre":reports.render,
 "Settings & About":settings.render,
}

if "nav_page" not in st.session_state:
    st.session_state.nav_page = "Dashboard"

with st.sidebar:
    st.image(str(Path(__file__).resolve().parent / "assets" / "logo.png"), width=58)
    st.markdown("<div style='padding:0 5px 18px'><div style='font-size:25px;font-weight:900;color:#7041C5;font-family:Manrope'>InvestIQ <span style='font-size:12px;color:#E85C9A'>2.0</span></div><div style='font-size:11px;color:#81768F;letter-spacing:1px'>FINANCIAL INTELLIGENCE</div></div>",unsafe_allow_html=True)
    st.markdown("**MAIN MENU**")
    selected=st.radio("Navigation",list(pages),key="nav_page",label_visibility="collapsed")
    st.session_state.page=selected
    st.divider()
    st.caption(f"Signed in as **{st.session_state.username}**")
    if st.button("Sign out",use_container_width=True):
        for key in ["authenticated","username","page","nav_page","last_url_result","recommendations","risk_profile"]:st.session_state.pop(key,None)
        st.rerun()
    st.markdown("<div style='font-size:11px;color:#8B8298;padding-top:12px'>Educational use only<br>Rates and rules require official verification.</div>",unsafe_allow_html=True)

ctx={"df":df,"username":st.session_state.username}
pages[selected](ctx)

st.markdown("<div style='text-align:center;color:#92899F;font-size:11px;padding:26px 0 6px;border-top:1px solid #E8DFF5;margin-top:40px'>INVESTIQ 2.0 · EXPLORE. ANALYZE. PROTECT. INVEST. · Educational use only</div>",unsafe_allow_html=True)
