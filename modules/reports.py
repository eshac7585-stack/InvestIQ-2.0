import streamlit as st
from services.report_engine import build_pdf_report
from database.db_manager import get_watchlist,list_portfolios,list_portfolio_items
from modules.common import page_header

def render(ctx):
    user=ctx["username"]; df=ctx["df"]
    page_header("Reports Centre","Generate a downloadable educational report from your current dataset and saved local information.")
    report_type=st.selectbox("Report type",["Investment dataset overview","My watchlist","Virtual portfolio"])
    if report_type=="Investment dataset overview":
        sections=[("Dataset summary",f"The supplied investment workbook contains {len(df)} records and {len([c for c in df.columns if not c.startswith('_')])} source columns. These are dataset dimensions, not live market statistics."),("Risk distribution",str(df["Risk Level"].fillna("Not stated").value_counts().to_dict())),("Category distribution",str(df["Category"].fillna("Not stated").value_counts().to_dict()))]
        tables=[("Investment sample",[["Investment","Category","Risk","Horizon"]]+[[str(r["Investment Name"]),str(r["Category"]),str(r["Risk Level"]),str(r["Investment Horizon"])] for _,r in df.head(25).iterrows()])]
    elif report_type=="My watchlist":
        items=get_watchlist(user); sections=[("Saved investments","\n".join(items) if items else "No investments saved." )]; tables=[]
    else:
        portfolios=list_portfolios(user)
        if not portfolios:st.info("Create a virtual portfolio before generating this report."); return
        chosen=st.selectbox("Portfolio",[x["name"] for x in portfolios]); pid=next(x["id"] for x in portfolios if x["name"]==chosen); items=list_portfolio_items(pid)
        sections=[("Portfolio",chosen),("Assumptions","Projected values use user-entered annual rates and holding periods. They are not live valuations or guaranteed returns.")]
        tables=[("Holdings",[["Investment","Amount (INR)","Assumed rate %","Years"]]+[[x["investment_name"],f"{x['amount']:,.2f}",str(x["annual_rate"]),str(x["years"])] for x in items])]
    if st.button("Generate PDF report",type="primary"):
        try:
            payload=build_pdf_report(report_type,sections,tables); st.download_button("Download InvestIQ report",payload,file_name="InvestIQ_Report.pdf",mime="application/pdf")
        except Exception as exc:st.error(f"Could not create report: {type(exc).__name__}: {exc}")
    st.caption("Reports are generated locally and include educational-use disclaimers.")
