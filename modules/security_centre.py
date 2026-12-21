import streamlit as st
from services.security_engine import analyze_url,OFFICIAL_SOURCES
from services.security_tools import analyze_message,decode_qr_image,inspect_domain
from database.db_manager import save_scan,list_scans,delete_scan
from modules.common import page_header

def _show_result(result):
    a,b,c=st.columns(3); a.metric("Risk score",f"{result.get('risk_score',0)}/100"); b.metric("Assessment",result.get("level","UNKNOWN")); c.metric("Trusted official domain","Matched" if result.get("official_verified") else "Not verified")
    if result.get("level")=="LOW RISK":st.success("No major configured warning indicators were identified. This is not a safety guarantee.")
    elif result.get("level")=="SUSPICIOUS":st.warning("Some warning indicators were found. Verify independently before interacting.")
    else:st.error("High-risk indicators were found or the destination could not be verified. Do not enter sensitive information.")
    st.write(result.get("official_status_text","")); st.write(result.get("comparison_status","")); st.write("**Final destination:**",result.get("final_url","Not determined"))
    with st.expander("Technical checks and explanations"):
        checks=result.get("checks",[])
        if checks:st.dataframe([{"Check":x[0],"Result":x[1],"Status":x[2]} for x in checks],use_container_width=True,hide_index=True)
        for item in result.get("risk_factors",[]):st.markdown(f"- **{item.get('label')}** ({item.get('points',0):+}): {item.get('reason','')}")
        for reason in result.get("reasons",[]):st.write("• "+reason)

def render(ctx):
    user=ctx["username"]; page_header("Financial Security Centre","Review suspicious websites, QR destinations and message wording. These checks provide indicators, not guarantees.")
    st.warning("Never paste passwords, OTPs, PINs, CVVs, full account numbers or private personal information. SMS/email message content is analyzed in memory and is not stored by default.")
    tabs=st.tabs(["URL scanner","QR scanner","SMS analyzer","Email analyzer","Domain intelligence","Fraud awareness","Reporting help","Scan history","Trusted sources"])
    with tabs[0]:
        with st.form("url_scan_form"):
            url=st.text_input("Website URL",placeholder="https://www.rbi.org.in/")
            run=st.form_submit_button("Analyze URL",type="primary")
        if run:
            if not url.strip():st.warning("Enter a URL first.")
            else:
                with st.spinner("Checking URL structure, DNS and redirects..."):
                    try:result=analyze_url(url.strip()); st.session_state.last_url_result=result; save_scan(user,"URL",url.strip(),result.get("risk_score"),result)
                    except Exception as exc:result=None; st.error(f"The URL could not be fully analyzed: {type(exc).__name__}. Check your connection and try again.")
                if result:_show_result(result)
        elif st.session_state.get("last_url_result"):_show_result(st.session_state.last_url_result)
    with tabs[1]:
        upload=st.file_uploader("Upload a QR code image",type=["png","jpg","jpeg","webp"])
        if upload and st.button("Decode and inspect QR destination"):
            try:
                values=decode_qr_image(upload)
                if not values:st.warning("No QR code could be decoded from this image.")
                for value in values:
                    st.code(value)
                    if value.startswith(("http://","https://")):
                        st.info("The decoded destination will not be opened automatically.")
                        result=analyze_url(value); _show_result(result); save_scan(user,"QR URL",value,result.get("risk_score"),result)
                    else:st.warning("This QR payload is not an HTTP/HTTPS URL. Treat unknown payment or text payloads cautiously.")
            except RuntimeError as exc:st.error(str(exc))
    for tab,kind in [(tabs[2],"sms"),(tabs[3],"email")]:
        with tab:
            content=st.text_area("Paste message text",height=180,key=f"{kind}_body",placeholder="Paste suspicious wording only. Remove all personal or account information first.")
            if st.button(f"Analyze {kind.upper()} wording",key=f"{kind}_analyze"):
                result=analyze_message(content,kind)
                if not content.strip():st.warning(result["summary"])
                else:
                    st.metric("Heuristic risk score",f"{result['risk_score']}/100"); st.write(result["level"]); st.write(result["summary"])
                    for item in result["indicators"]:st.markdown(f"- **{item['label']}:** {', '.join(item['matched_terms'])}")
                    st.caption("Message text is not saved. The scan history does not contain the message body.")
                    save_scan(user,kind.upper(),f"{kind.upper()} message (content not stored)",result["risk_score"],result)
    with tabs[4]:
        domain=st.text_input("Domain or website URL",key="domain_lookup",placeholder="rbi.org.in")
        if st.button("Inspect domain",key="domain_inspect"):
            try:
                result=inspect_domain(domain); st.write("**Domain:**",result["domain"]); st.write("**DNS:**",result["dns_status"]); st.write("**IP addresses:**",", ".join(result["ip_addresses"]) or "Unavailable"); st.link_button("Open RDAP registration lookup",result["rdap_url"]); st.caption(result["note"])
            except Exception as exc:st.error(str(exc))
    with tabs[5]:
        st.subheader("Common financial fraud patterns")
        topics={
            "UPI collect-request fraud":"A collect request asks you to approve a payment. Receiving money does not require entering a UPI PIN. Review the payee and amount before approving any request.",
            "Fake KYC / account-block messages":"Scammers use urgency and fake links to obtain credentials. Contact the bank using the number on its official website or app; do not use the message link.",
            "Digital arrest impersonation":"Law enforcement agencies do not conduct arrests or demand money through video calls. End the call and contact the relevant official agency independently.",
            "OTP / PIN theft":"Never disclose OTPs, UPI PINs, card PINs, CVVs or passwords to anyone, including callers claiming to be bank staff.",
            "Fake investment / guaranteed-return offers":"Treat guaranteed high returns, pressure to transfer funds and unregistered trading apps as warning signs. Verify intermediary registration through the regulator's official website.",
            "Remote-access app scams":"Do not install screen-sharing or remote-control apps at the request of an unknown caller, especially during banking activity.",
            "Bank / regulator impersonation":"Check the exact official domain and use contact details independently obtained from the institution's official website."
        }
        for title,body in topics.items():
            with st.expander(title):st.write(body)
    with tabs[6]:
        st.subheader("Where to report suspected fraud in India")
        st.markdown("""- **Financial cyber fraud helpline:** Call **1930** as soon as possible after a suspected financial cybercrime.
- **National Cyber Crime Reporting Portal:** https://cybercrime.gov.in/
- **Your bank / payment provider:** Report the transaction through the official app, website or phone number. Ask about blocking or disputing the transaction.
- **RBI complaint mechanism:** For eligible complaints against regulated entities, review the RBI Complaint Management System at https://cms.rbi.org.in/.
- **SEBI complaints:** For securities-market intermediary complaints, review https://scores.sebi.gov.in/.""")
        st.warning("If money has been transferred, contact your bank/payment provider and the 1930 helpline immediately. Keep transaction references and screenshots, but do not share OTPs or passwords.")
    with tabs[7]:
        history=list_scans(user)
        if not history:st.info("No saved scan history yet.")
        else:
            st.dataframe([{"ID":x["id"],"Type":x["scan_type"],"Target":x["target"],"Risk score":x["risk_score"],"Date":x["created_at"]} for x in history],use_container_width=True,hide_index=True)
            ids=[x["id"] for x in history]; selected=st.selectbox("Select history item to delete",ids)
            if st.button("Delete selected history item"):
                delete_scan(selected,user); st.rerun()
            if st.button("Delete all my scan history"):
                for item in history:delete_scan(item["id"],user)
                st.rerun()
    with tabs[8]:
        st.dataframe([{"Organization":x.get("organization"),"Category":x.get("category"),"Trusted domain":x.get("official_domain"),"Official URL":x.get("official_url")} for x in OFFICIAL_SOURCES],use_container_width=True,hide_index=True)
