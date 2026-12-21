import streamlit as st
import pandas as pd
from modules.common import page_header,safe_text,money
from database.db_manager import add_watchlist

def render(ctx):
    df=ctx["df"]; user=ctx["username"]
    page_header("Investment Explorer","Search, filter, inspect and compare records from your original Excel dataset.")
    with st.expander("Filters",expanded=True):
        q=st.text_input("Search investment name or description",key="inv_q")
        c1,c2,c3=st.columns(3)
        cats=["All"]+sorted(df["Category"].dropna().astype(str).unique().tolist())
        cat=c1.selectbox("Category",cats)
        risks=["All"]+sorted(df["Risk Level"].dropna().astype(str).unique().tolist())
        risk=c2.selectbox("Risk level",risks)
        horizons=["All"]+sorted(df["Investment Horizon"].dropna().astype(str).unique().tolist())
        horizon=c3.selectbox("Investment horizon",horizons)
        c4,c5=st.columns(2)
        liquidity=c4.selectbox("Liquidity",["All"]+sorted(df["Liquidity"].dropna().astype(str).unique().tolist()))
        gov=c5.selectbox("Government-backed",["All","Yes","No"])
    view=df.copy()
    if q:
        view=view[view.astype(str).apply(lambda col:col.str.contains(q,case=False,na=False)).any(axis=1)]
    if cat!="All":view=view[view.Category.astype(str)==cat]
    if risk!="All":view=view[view["Risk Level"].astype(str)==risk]
    if horizon!="All":view=view[view["Investment Horizon"].astype(str)==horizon]
    if liquidity!="All":view=view[view.Liquidity.astype(str)==liquidity]
    if gov!="All":view=view[view["Government Backed"].astype(str).str.contains("yes|government",case=False,regex=True)==(gov=="Yes")]
    sort=st.selectbox("Sort results",["Investment Name","Category","Risk Level","Investment Horizon"])
    view=view.sort_values(sort,kind="stable")
    st.caption(f"Showing {len(view)} of {len(df)} records")
    st.dataframe(view[["Investment Name","Category","Subcategory","Risk Level","Expected Return","Investment Horizon","Minimum Investment","Liquidity","Government Backed"]],use_container_width=True,hide_index=True)
    names=view["Investment Name"].astype(str).tolist()
    if names:
        chosen=st.selectbox("View full investment profile",names)
        row=view[view["Investment Name"].astype(str)==chosen].iloc[0]
        with st.container(border=True):
            st.subheader(chosen)
            a,b,c=st.columns(3); a.metric("Risk",safe_text(row["Risk Level"])); b.metric("Expected return",safe_text(row["Expected Return"])); c.metric("Horizon",safe_text(row["Investment Horizon"]))
            for label in ["Description","Suitable For","Minimum Investment","Maximum Investment","Liquidity","Lock-in Period","Taxation","Tax Benefits","Government Backed","Regulator","Advantages","Risks","Eligibility","How to Invest","Documents Required","Important Notes","Source"]:
                st.markdown(f"**{label}:** {safe_text(row.get(label))}")
            col1,col2=st.columns(2)
            with col1:
                if st.button("☆ Add to Watchlist",key=f"watch_{int(row['_row_id'])}",use_container_width=True):
                    add_watchlist(user,chosen); st.success("Added to your watchlist.")
            with col2:
                st.caption("Source values are displayed as provided in the workbook; verify current terms before investing.")
    st.divider(); st.subheader("Compare up to three investments")
    compare_names=st.multiselect("Choose up to three options",df["Investment Name"].astype(str).tolist(),max_selections=3,key="compare_inv")
    if compare_names:
        fields=["Category","Risk Level","Expected Return","Investment Horizon","Minimum Investment","Maximum Investment","Liquidity","Lock-in Period","Taxation","Tax Benefits","Government Backed","Advantages","Risks","Source"]
        comp=df[df["Investment Name"].astype(str).isin(compare_names)].set_index("Investment Name")[fields].T
        st.dataframe(comp,use_container_width=True)
