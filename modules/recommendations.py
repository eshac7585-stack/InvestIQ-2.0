import streamlit as st
from services.investment_engine import recommend_investments,calculate_risk_profile
from database.db_manager import save_risk_assessment
from modules.common import page_header,safe_text

def render(ctx):
    df=ctx["df"]; user=ctx["username"]
    page_header("Smart Recommendations","A transparent, rule-based matching tool. Results are educational matches, not personal financial advice.")
    st.subheader("Risk profile questionnaire")
    with st.form("risk_profile_form"):
        loss=st.radio("If your investment fell 15% temporarily, what would you most likely do?",["Sell to avoid further loss","Wait and review","Consider investing more"],horizontal=False)
        horizon=st.radio("How long can you keep this money invested?",["Under 1 year","1 to 5 years","Over 5 years"],horizontal=True)
        experience=st.radio("How familiar are you with investments?",["Beginner","Some experience","Experienced"],horizontal=True)
        goal=st.radio("What matters most?",["Preserve capital","Earn regular income","Grow wealth"],horizontal=True)
        volatility=st.radio("How comfortable are you with market fluctuations?",["Not comfortable","Somewhat comfortable","Comfortable"],horizontal=True)
        submitted=st.form_submit_button("Calculate my risk profile",type="primary")
    if submitted:
        answers={"loss_reaction":{"Sell to avoid further loss":"sell","Wait and review":"wait","Consider investing more":"buy_more"}[loss],"horizon":{"Under 1 year":"under_1","1 to 5 years":"1_to_5","Over 5 years":"over_5"}[horizon],"experience":{"Beginner":"beginner","Some experience":"some","Experienced":"experienced"}[experience],"goal":{"Preserve capital":"preserve","Earn regular income":"income","Grow wealth":"growth"}[goal],"volatility":{"Not comfortable":"not_comfortable","Somewhat comfortable":"somewhat","Comfortable":"comfortable"}[volatility]}
        score,profile=calculate_risk_profile(answers); st.session_state.risk_profile=profile; save_risk_assessment(user,score,profile,answers)
        st.success(f"Your indicative profile: {profile} (score {score}/10)")
        st.caption("This is a simple educational questionnaire, not a regulated suitability assessment.")
    default_profile=st.session_state.get("risk_profile","Moderate")
    st.divider(); st.subheader("Find matching investments")
    with st.form("recommend_form"):
        budget=st.number_input("Investment budget (₹)",min_value=1.0,value=10000.0,step=1000.0)
        risk=st.selectbox("Risk appetite",["Conservative","Moderate","Aggressive"],index=["Conservative","Moderate","Aggressive"].index(default_profile))
        term=st.selectbox("Investment horizon",["Short Term","Medium Term","Long Term"])
        objective=st.selectbox("Investment objective",["Capital preservation","Regular income","Wealth creation","Tax-saving","Retirement planning"])
        count=st.slider("Number of matches",3,20,8)
        go=st.form_submit_button("Find matching options",type="primary")
    if go:
        try:
            result=recommend_investments(df,budget,risk,term,objective,count)
            st.session_state.recommendations=result
        except ValueError as exc:st.error(str(exc))
    result=st.session_state.get("recommendations")
    if result is not None and len(result):
        st.subheader("Top matches")
        st.dataframe(result[["Investment Name","Category","Risk Level","Expected Return","Investment Horizon","Minimum Investment","Match Score","Why it matches"]],use_container_width=True,hide_index=True)
        selected=st.selectbox("Read a match explanation",result["Investment Name"].astype(str).tolist())
        row=result[result["Investment Name"].astype(str)==selected].iloc[0]
        st.info(str(row["Why it matches"]))
        st.markdown(f"**Potential risks:** {safe_text(row.get('Risks'))}")
        st.markdown(f"**Liquidity / lock-in:** {safe_text(row.get('Liquidity'))} / {safe_text(row.get('Lock-in Period'))}")
        st.markdown(f"**Source:** {safe_text(row.get('Source'))}")
    elif result is not None:st.warning("No matching records were found under these filters. Try a higher budget or a different horizon.")
