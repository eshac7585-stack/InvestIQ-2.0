"""Pure investment calculations and explainable matching for InvestIQ."""
from __future__ import annotations
import math, re
import pandas as pd
from config.settings import DATASET_PATH
EXPECTED_COLUMNS = ["Category","Subcategory","Investment Name","Description","Suitable For","Risk Level","Return Type","Expected Return","Investment Horizon","Minimum Investment","Maximum Investment","Liquidity","Lock-in Period","Taxation","Tax Benefits","Government Backed","Regulator","Inflation Protection","Advantages","Risks","Eligibility","How to Invest","Documents Required","Best For","Important Notes","Source"]

def load_dataset(path=DATASET_PATH) -> pd.DataFrame:
    if not path.exists(): raise FileNotFoundError(f"Investment dataset not found: {path}")
    with pd.ExcelFile(path) as book:
        sheet="Investment_Dataset" if "Investment_Dataset" in book.sheet_names else book.sheet_names[0]
        frame=pd.read_excel(book,sheet_name=sheet)
    frame.columns=frame.columns.astype(str).str.strip()
    missing=[c for c in EXPECTED_COLUMNS if c not in frame.columns]
    if missing: raise ValueError("Dataset is missing expected columns: "+", ".join(missing))
    if frame.empty: raise ValueError("Investment dataset contains no records")
    frame=frame.copy().reset_index(drop=True)
    frame["_row_id"]=frame.index
    return frame

def _finite_nonnegative(value,name):
    try: n=float(value)
    except (TypeError,ValueError): raise ValueError(f"{name} must be a number")
    if not math.isfinite(n) or n<0: raise ValueError(f"{name} must be finite and non-negative")
    return n

def sip_future_value(monthly_amount,annual_rate,years):
    p=_finite_nonnegative(monthly_amount,"Monthly contribution"); r=_finite_nonnegative(annual_rate,"Annual rate"); y=_finite_nonnegative(years,"Years")
    months=int(round(y*12)); monthly=r/1200
    if months==0:return 0.0
    if monthly==0:return p*months
    return p*(((1+monthly)**months-1)/monthly)*(1+monthly)

def lump_sum_future_value(principal,annual_rate,years,compounds_per_year=1):
    p=_finite_nonnegative(principal,"Principal"); r=_finite_nonnegative(annual_rate,"Annual rate"); y=_finite_nonnegative(years,"Years")
    n=int(compounds_per_year)
    if n<1 or n>365:raise ValueError("Compounding frequency must be between 1 and 365")
    return p*(1+r/(100*n))**(n*y)

def goal_monthly_contribution(target,annual_rate,years,current_savings=0):
    goal=_finite_nonnegative(target,"Target"); r=_finite_nonnegative(annual_rate,"Annual rate"); y=_finite_nonnegative(years,"Years"); current=_finite_nonnegative(current_savings,"Current savings")
    months=int(round(y*12))
    if months<=0:raise ValueError("Years must be greater than zero")
    monthly=r/1200; remaining=max(0.0,goal-current*(1+monthly)**months)
    if monthly==0:return remaining/months
    factor=(((1+monthly)**months-1)/monthly)*(1+monthly)
    return remaining/factor

def calculate_risk_profile(answers: dict) -> tuple[int,str]:
    """Map conservative/moderate/aggressive questionnaire choices to a transparent score."""
    score=0
    weights={"loss_reaction":{"sell":0,"wait":1,"buy_more":2},"horizon":{"under_1":0,"1_to_5":1,"over_5":2},"experience":{"beginner":0,"some":1,"experienced":2},"goal":{"preserve":0,"income":1,"growth":2},"volatility":{"not_comfortable":0,"somewhat":1,"comfortable":2}}
    for key, mapping in weights.items(): score += mapping.get(str(answers.get(key,"")),0)
    if score<=3:profile="Conservative"
    elif score<=7:profile="Moderate"
    else:profile="Aggressive"
    return score,profile

def recommend_investments(data: pd.DataFrame,budget: float,risk: str,horizon: str,objective: str="Wealth creation",limit: int=10) -> pd.DataFrame:
    budget=_finite_nonnegative(budget,"Budget")
    if budget<=0:raise ValueError("Budget must be greater than zero")
    if int(limit)<1:raise ValueError("Limit must be positive")
    result=data.copy(); reasons=[]
    minimum=pd.to_numeric(result["Minimum Investment"].astype(str).str.replace(r"[^0-9.]","",regex=True),errors="coerce")
    budget_ok=minimum.isna() | (minimum<=budget)
    result=result.loc[budget_ok].copy(); minimum=minimum.loc[result.index]
    score=pd.Series(0,index=result.index,dtype=int); explain={idx:[] for idx in result.index}
    score += (minimum.notna() & (minimum<=budget)).astype(int)*2
    for idx in result.index:
        if pd.notna(minimum.loc[idx]) and minimum.loc[idx]<=budget:explain[idx].append("Minimum investment fits the entered budget")
    risk_col=result["Risk Level"].astype(str).str.casefold(); risk_terms={"conservative":["very low","low"],"moderate":["low","medium","moderate"],"aggressive":["medium","high","very high"]}.get(risk.casefold(),[risk.casefold()])
    risk_match=risk_col.apply(lambda x:any(t in x for t in risk_terms)); score += risk_match.astype(int)*3
    for idx in result.index:
        if risk_match.loc[idx]:explain[idx].append(f"Risk description aligns with {risk} preference")
    horizon_col=result["Investment Horizon"].astype(str).str.casefold(); h=horizon.casefold()
    horizon_terms={"short term":["short"],"medium term":["medium"],"long term":["long"]}.get(h,[h])
    horizon_match=horizon_col.apply(lambda x:any(t in x for t in horizon_terms)); score += horizon_match.astype(int)*2
    for idx in result.index:
        if horizon_match.loc[idx]:explain[idx].append(f"Investment horizon mentions {horizon}")
    obj_terms={"capital preservation":["capital preservation","safety","low risk","emergency"],"regular income":["income","interest","dividend","monthly"],"wealth creation":["growth","wealth","long-term","capital appreciation"],"tax-saving":["tax","80c","deduction"],"retirement planning":["retirement","pension","senior"]}.get(objective.casefold(),[objective.casefold()])
    obj_cols=[c for c in ["Suitable For","Best For","Description","Tax Benefits"] if c in result.columns]
    combined=result[obj_cols].fillna("").astype(str).agg(" ".join,axis=1).str.casefold()
    obj_match=combined.apply(lambda x:any(term in x for term in obj_terms)); score += obj_match.astype(int)*2
    for idx in result.index:
        if obj_match.loc[idx]:explain[idx].append(f"Purpose-related wording matches {objective}")
    result["Match Score"]=score
    result["Why it matches"]=["; ".join(explain[i]) if explain[i] else "Available dataset record; review suitability details" for i in result.index]
    result=result.sort_values(["Match Score","Investment Name"],ascending=[False,True],kind="stable")
    return result.head(int(limit))
