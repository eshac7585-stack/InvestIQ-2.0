import streamlit as st
from services.updates_engine import SOURCES,fetch_updates
from database.db_manager import save_notification,list_saved_notifications,remove_saved_notification,record_update,list_update_history
from modules.common import page_header

def render(ctx):
    user=ctx["username"]; page_header("Official Financial Intelligence","Fetch announcement links from regulator and government websites on demand. Open original sources for authoritative details.")
    st.info("This page checks official websites only when requested. It does not guarantee instant detection or send alerts while the app is closed. Source websites may block automated requests or change layouts.")
    categories=sorted({s["category"] for s in SOURCES}); chosen=st.multiselect("Filter official sources by topic",categories,default=categories,key="updates_categories")
    if st.button("Check selected official sources",type="primary"):
        with st.spinner("Checking official websites..."):
            results=fetch_updates(chosen,per_source=8); st.session_state.update_results=results
            for source in results:
                for item in source.get("items",[]):
                    item["newly_discovered"]=record_update(source["url"],item["url"],item["title"])
    results=st.session_state.get("update_results",[])
    if results:
        for source in results:
            with st.expander(f"{source['organization']} · {source.get('status_state','unknown').upper()} · {source['status']}",expanded=False):
                st.caption(f"Topic: {source['category']} · Last checked: {source['checked_at']}")
                st.link_button("Open official source page",source["url"])
                if source.get("items"):
                    for item in source["items"]:
                        title=item["title"].casefold()
                        topics={"Interest-rate / scheme change":("interest rate","rate change","small savings","scheme"),"Regulatory / compliance":("regulation","amendment","master circular","compliance","guideline"),"Investor protection / warning":("investor warning","fraud","scam","caution","alert"),"Tax / deadline":("tax","deadline","due date","income tax")}
                        highlights=[label for label,terms in topics.items() if any(term in title for term in terms)]
                        c1,c2=st.columns([5,1]); c1.markdown(f"**{item['title']}**")
                        if highlights:c1.caption("Keyword highlight: "+", ".join(highlights))
                        if item.get("newly_discovered"):c1.caption("Newly discovered in this check; this is not necessarily the publication date.")
                        c1.markdown(f"[Open original notice]({item['url']})")
                        if c2.button("Save",key="save_"+item["url"]):
                            save_notification(user,source["organization"],item["title"],item["url"],source["category"]); st.success("Saved")
                else:st.caption("No announcement-like links extracted. Open the official source page directly.")
    st.divider(); st.subheader("Saved notifications")
    saved=list_saved_notifications(user)
    if not saved:st.caption("No saved notifications.")
    for item in saved:
        c1,c2=st.columns([5,1]); c1.markdown(f"**{item['title']}**  \n{item['organization']} · {item.get('category','')}")
        c1.markdown(f"[Open original notification]({item['url']})")
        if c2.button("Remove",key=f"unsave_{item['id']}"):
            remove_saved_notification(item["id"],user); st.rerun()

    st.divider(); st.subheader("Update discovery history")
    history=list_update_history(limit=50)
    if history:
        st.dataframe([{"First discovered":x["first_discovered_at"],"Title":x["title"],"Source page":x["source_url"],"Original item":x["item_url"]} for x in history],use_container_width=True,hide_index=True)
    else:st.caption("No update history has been recorded yet. Run a source check to begin.")
