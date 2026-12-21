import streamlit as st
from services.investment_engine import sip_future_value,lump_sum_future_value,goal_monthly_contribution
from modules.common import page_header,money

def render(ctx):
    page_header("Investment Calculators","Estimate SIP growth, lump-sum compounding and monthly savings needed for a goal.")
    tabs=st.tabs(["SIP calculator","Lump-sum calculator","Goal planner","Compound interest"])
    with tabs[0]:
        a,b,c=st.columns(3); monthly=a.number_input("Monthly SIP (₹)",min_value=0.0,value=2000.0,step=500.0); rate=b.number_input("Assumed annual return (%)",min_value=0.0,value=10.0,step=.5); years=c.number_input("Years",min_value=0.0,value=10.0,step=1.0)
        if st.button("Calculate SIP",key="calc_sip"):
            fv=sip_future_value(monthly,rate,years); invested=monthly*round(years*12)
            st.metric("Estimated future value",money(fv)); st.write("Invested amount:",money(invested)); st.write("Estimated gain:",money(fv-invested))
    with tabs[1]:
        a,b,c=st.columns(3); principal=a.number_input("Lump sum (₹)",min_value=0.0,value=50000.0,step=5000.0); rate=b.number_input("Assumed annual return (%)",min_value=0.0,value=7.0,step=.5,key="lump_rate"); years=c.number_input("Years",min_value=0.0,value=5.0,step=1.0,key="lump_years")
        if st.button("Calculate lump sum",key="calc_lump"):
            fv=lump_sum_future_value(principal,rate,years); st.metric("Estimated maturity value",money(fv)); st.write("Estimated gain:",money(fv-principal))
    with tabs[2]:
        a,b,c,d=st.columns(4); target=a.number_input("Target amount (₹)",min_value=1.0,value=1000000.0,step=50000.0); rate=b.number_input("Assumed annual return (%)",min_value=0.0,value=8.0,step=.5,key="goal_rate"); years=c.number_input("Years",min_value=.1,value=10.0,step=1.0,key="goal_years"); current=d.number_input("Current savings (₹)",min_value=0.0,value=0.0,step=5000.0)
        if st.button("Plan monthly contribution",key="calc_goal"):
            monthly=goal_monthly_contribution(target,rate,years,current); st.metric("Indicative monthly contribution",money(monthly))
    with tabs[3]:
        p=st.number_input("Principal (₹)",min_value=0.0,value=100000.0,step=5000.0,key="ci_p"); r=st.number_input("Annual rate (%)",min_value=0.0,value=7.0,step=.25,key="ci_r"); y=st.number_input("Duration (years)",min_value=0.0,value=5.0,step=1.0,key="ci_y"); freq=st.selectbox("Compounding frequency",[1,2,4,12],format_func=lambda n:{1:"Annually",2:"Half-yearly",4:"Quarterly",12:"Monthly"}[n])
        if st.button("Calculate compound interest",key="calc_ci"):
            fv=lump_sum_future_value(p,r,y,freq); st.metric("Estimated value",money(fv)); st.write("Estimated interest:",money(fv-p))
    st.warning("All rates are user-entered assumptions. These estimates exclude product-specific fees, taxes, market volatility and changing rates; returns are not guaranteed.")
