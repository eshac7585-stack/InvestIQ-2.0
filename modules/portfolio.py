import streamlit as st
import pandas as pd
from database.db_manager import create_portfolio,list_portfolios,add_portfolio_item,list_portfolio_items,remove_portfolio_item
from services.investment_engine import lump_sum_future_value
from modules.common import page_header,money

def render(ctx):
    user=ctx["username"]; df=ctx["df"]
    page_header("Virtual Portfolio","Build a hypothetical portfolio, review allocation and model estimated growth. No transactions or live market tracking occur.")
    with st.form("new_portfolio_form"):
        name=st.text_input("Portfolio name",value="My Portfolio")
        create=st.form_submit_button("Create / select portfolio")
    if create:
        pid=create_portfolio(user,name); st.session_state.active_portfolio_id=pid; st.success("Portfolio ready.")
    portfolios=list_portfolios(user)
    if not portfolios:
        st.info("Create your first virtual portfolio above."); return
    labels={f"{p['name']} (#{p['id']})":p["id"] for p in portfolios}
    selected=st.selectbox("Active portfolio",list(labels),index=next((i for i,k in enumerate(labels) if labels[k]==st.session_state.get("active_portfolio_id")),0))
    pid=labels[selected]; st.session_state.active_portfolio_id=pid
    options=df["Investment Name"].astype(str).drop_duplicates().tolist()
    with st.form("add_portfolio_item_form"):
        inv=st.selectbox("Investment option",options); a,b,c=st.columns(3)
        amount=a.number_input("Amount invested (₹)",min_value=0.0,value=10000.0,step=1000.0); rate=b.number_input("Assumed annual return (%)",min_value=0.0,value=7.0,step=.5); years=c.number_input("Projection period (years)",min_value=.1,value=5.0,step=1.0)
        add=st.form_submit_button("Add / update holding")
    if add:
        add_portfolio_item(pid,inv,amount,rate,years); st.success("Holding saved.")
    items=list_portfolio_items(pid)
    if not items: st.info("No holdings yet. Add an investment above."); return
    rows=[]
    for item in items:
        value=lump_sum_future_value(item["amount"],item["annual_rate"],item["years"])
        rows.append({**item,"projected_value":value,"gain":value-item["amount"]})
    table=pd.DataFrame(rows); total=table.amount.sum(); projected=table.projected_value.sum()
    a,b,c=st.columns(3); a.metric("Invested",money(total)); b.metric("Projected value",money(projected)); c.metric("Illustrative gain",money(projected-total))
    table["Allocation %"]=(table.amount/total*100).round(2) if total else 0
    st.dataframe(table[["investment_name","amount","annual_rate","years","projected_value","gain","Allocation %"]],use_container_width=True,hide_index=True)
    if total>0: st.plotly_chart(__import__("plotly.express",fromlist=["pie"]).pie(table,names="investment_name",values="amount",hole=.55,title="Current allocation"),use_container_width=True)
    remove=st.selectbox("Remove a holding",["Choose"]+[f"{r['investment_name']} (ID {r['id']})" for r in items])
    if remove!="Choose" and st.button("Remove selected holding"):
        item_id=int(remove.rsplit("ID ",1)[1].rstrip(")")); remove_portfolio_item(item_id); st.rerun()
    st.caption("Portfolio values are hypothetical projections using the assumptions stored with each holding. If holdings use different projection periods, their projected values are not a same-date portfolio valuation. They are not live valuations or guaranteed outcomes.")
