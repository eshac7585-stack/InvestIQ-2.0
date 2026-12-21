import streamlit as st
import pandas as pd
from data.rbi_schemes import RBI_SCHEMES
from modules.common import page_header,safe_text,money
from services.investment_engine import lump_sum_future_value

def render(ctx):
    page_header("RBI & Government Scheme Centre","Explore RBI-linked Government Securities and Government small-savings products. These are different product groups.")
    st.info("RBI Retail Direct is a platform for accessing eligible Government Securities. PPF, NSC, SCSS, Sukanya Samriddhi and similar products are Government small-savings schemes, not RBI-issued products. Rates, eligibility, tax and withdrawal rules can change; verify official notifications.")
    cats=["All"]+sorted({x["category"] for x in RBI_SCHEMES}); category=st.selectbox("Scheme category",cats)
    q=st.text_input("Search schemes",placeholder="e.g. PPF, Treasury Bills")
    records=[x for x in RBI_SCHEMES if (category=="All" or x["category"]==category) and (not q or q.casefold() in (x["name"]+" "+x["description"]).casefold())]
    st.caption(f"{len(records)} scheme / access-platform records")
    names=[x["name"] for x in records]
    if names:
        chosen=st.selectbox("Open scheme profile",names)
        item=next(x for x in records if x["name"]==chosen)
        st.markdown(f"### {item['icon']} {item['name']}  ")
        st.caption(f"{item['tag']} · {item['type']} · {item['category']}")
        for key,label in [("description","Overview"),("risk","Risk"),("liquidity","Liquidity"),("best_for","Useful for"),("how","How to access")]:st.markdown(f"**{label}:** {item[key]}")
        st.link_button("Open official information",item["official"])
    st.divider(); st.subheader("Compare up to three")
    selected=st.multiselect("Choose schemes",[x["name"] for x in RBI_SCHEMES],max_selections=3)
    if selected:
        chosen=[x for x in RBI_SCHEMES if x["name"] in selected]
        rows=[]
        for x in chosen: rows.append({"Scheme":x["name"],"Type":x["type"],"Category":x["category"],"Risk":x["risk"],"Liquidity":x["liquidity"],"Eligibility": "See official scheme rules","Current rate":"Not hard-coded — verify official notification","Official source":x["official"]})
        st.dataframe(pd.DataFrame(rows).set_index("Scheme").T,use_container_width=True)
    st.divider(); st.subheader("Preliminary eligibility guide")
    scheme=st.selectbox("Select scheme",[x["name"] for x in RBI_SCHEMES],key="elig_scheme")
    age=st.number_input("Applicant age",min_value=0,max_value=120,value=30)
    applicant=st.selectbox("Applicant type",["Individual","Parent / guardian","Senior citizen","Minor"])
    purpose=st.selectbox("Primary purpose",["General savings","Retirement","Child's future","Short-term parking","Regular income","Government securities exposure"])
    if st.button("Check indicative eligibility"):
        s=next(x for x in RBI_SCHEMES if x["name"]==scheme); n=s["name"].casefold(); note="Eligibility cannot be conclusively determined from this basic profile. Review the official scheme rules and account-opening conditions."
        if "senior citizens savings" in n: note="SCSS is designed primarily for eligible senior citizens. Age 60+ is a common eligibility route; special retirement-related exceptions and current conditions must be verified officially."
        elif "sukanya" in n: note="This scheme is for an eligible girl child and is opened by a parent/legal guardian. Verify the child's age and account limits in the current official rules."
        elif "public provident" in n: note="PPF is an individual small-savings account subject to current residency, account-holding and contribution rules. Verify current rules before opening."
        elif "retail direct" in n or "treasury" in n or "government securities" in n: note="Access depends on platform eligibility, KYC and the terms of the selected security."
        st.info(note)
        st.caption(f"Inputs recorded for a preliminary guide: age {age}, applicant type {applicant}, purpose {purpose}. This is not an official eligibility decision.")
    st.divider(); st.subheader("Scheme calculator (illustrative)")
    st.caption("Use the current rate from an official notification. The calculators below model simplified cash flows; they do not fully implement every scheme's limits, tax treatment, deposit timing, penalties or rule exceptions.")
    scheme_calc=st.selectbox("Choose a calculation model",["PPF / NSC style annual compounding","SCSS quarterly interest illustration","Post Office MIS monthly interest illustration","Treasury Bill discount-yield illustration","Recurring monthly deposit illustration"])
    a,b,c=st.columns(3); principal=a.number_input("Principal / deposit (₹)",min_value=0.0,value=50000.0,step=5000.0,key="rbi_calc_principal"); rate=b.number_input("Assumed annual rate (%)",min_value=0.0,value=7.0,step=.1,key="rbi_calc_rate"); years=c.number_input("Years",min_value=.1,value=5.0,step=.5,key="rbi_calc_years")
    if scheme_calc=="Treasury Bill discount-yield illustration":
        days=st.number_input("Days to maturity",min_value=1,max_value=364,value=91)
    if st.button("Calculate scheme illustration"):
        if scheme_calc=="SCSS quarterly interest illustration":
            payout=principal*rate/400; st.metric("Illustrative quarterly interest",money(payout)); st.write("Illustrative annual interest:",money(payout*4)); st.write("Principal repayment is not included in periodic interest.")
        elif scheme_calc=="Post Office MIS monthly interest illustration":
            payout=principal*rate/1200; st.metric("Illustrative monthly interest",money(payout)); st.write("Illustrative annual interest:",money(payout*12))
        elif scheme_calc=="Treasury Bill discount-yield illustration":
            face=principal; purchase=face/(1+(rate/100)*(days/365)); st.metric("Illustrative purchase price",money(purchase)); st.write("Illustrative maturity value:",money(face)); st.write("Illustrative discount / gain:",money(face-purchase))
        elif scheme_calc=="Recurring monthly deposit illustration":
            monthly=principal; months=int(round(years*12)); mr=rate/1200; fv=monthly*months if mr==0 else monthly*(((1+mr)**months-1)/mr)*(1+mr); st.metric("Illustrative maturity value",money(fv)); st.write("Total deposits:",money(monthly*months))
        else:
            value=lump_sum_future_value(principal,rate,years,1); st.metric("Illustrative maturity value",money(value)); st.write("Illustrative interest:",money(value-principal))
    st.divider(); st.subheader("Official documents and scheme information")
    docs=[("Department of Economic Affairs — Small Savings","https://dea.gov.in/"),("National Savings Institute","https://nsiindia.gov.in/"),("India Post — Savings Schemes","https://www.indiapost.gov.in/Financial/Pages/Content/Post-Office-Saving-Schemes.aspx"),("RBI Retail Direct","https://rbiretaildirect.org.in/"),("RBI notifications","https://www.rbi.org.in/Scripts/NotificationUser.aspx")]
    for label,url in docs:st.markdown(f"- [{label}]({url})")
    st.divider(); st.subheader("Frequently asked questions")
    faqs={"Is RBI Retail Direct itself an investment product?":"No. It is an access platform for eligible Government Securities. The selected security has its own maturity, coupon and market-price characteristics.","Are PPF, NSC and SCSS issued by RBI?":"No. They are Government small-savings products. Their rules and notified rates are published by the Government.","Can a Government Security lose value if sold early?":"Its market price can fluctuate with interest rates and liquidity. Holding to maturity and selling before maturity have different risk characteristics.","Are current interest rates guaranteed in this app?":"No. This app does not hard-code current rates. Check the latest official notification and effective date before acting.","Does this page confirm eligibility?":"No. Its preliminary guide is educational. The account-opening authority applies the current official rules and documentation requirements."}
    for question,answer in faqs.items():
        with st.expander(question):st.write(answer)
