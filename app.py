import streamlit as st
import plotly.express as px
from config import APP_TITLE
from sample_data import SAMPLE_FRAMES
from database import init_db, get_frames, get_alerts, search_frames, clear_db
from agent import process_frames
from llm_service import mission_summary, ask_agent

st.set_page_config(page_title=APP_TITLE,page_icon="🛡️",layout="wide")
st.markdown("""
<style>
.stApp {background:linear-gradient(135deg,#081526,#102a40);color:#f4f7fb}
[data-testid="stSidebar"] {background:#0b1b2c}
.metric {background:#142d45;border:1px solid #29445e;padding:14px;border-radius:12px}
</style>""",unsafe_allow_html=True)
init_db()
st.title("🛡️ Drone Security Analyst")
st.caption("Agentic property monitoring prototype · Simulated video descriptions + drone telemetry")

with st.sidebar:
    st.header("Mission Control")
    st.write("Run the synthetic drone mission to populate the frame index.")
    if st.button("▶ Process Demo Mission",use_container_width=True):
        clear_db()
        processed, raised = process_frames(SAMPLE_FRAMES)
        st.success(f"Indexed {len(processed)} frames; raised {len(raised)} alerts.")
    if st.button("Reset Mission",use_container_width=True):
        clear_db(); st.rerun()
    st.divider()
    st.caption("Rule: a person described as standing/still/remaining between 22:00 and 05:00 near the monitored property triggers a high-severity review alert.")
    st.caption("Input is simulated text, not live video inference.")

frames=get_frames(); alerts=get_alerts()
n=len(frames); na=len(alerts)
people=int(frames["objects"].fillna("").str.contains("person").sum()) if n else 0
vehicles=int(frames["objects"].fillna("").str.contains("truck|van|car").sum()) if n else 0
cols=st.columns(4)
for col,label,value in zip(cols,["Frames Indexed","Security Alerts","People Observations","Vehicle Observations"],[n,na,people,vehicles]):
    col.markdown(f'<div class="metric"><small>{label}</small><h2>{value}</h2></div>',unsafe_allow_html=True)

overview,index,alert_tab,qa,design=st.tabs(["Overview","Frame Index","Alerts","Ask the Agent","Architecture"])
with overview:
    st.subheader("Mission activity")
    if frames.empty: st.info("Click Process Demo Mission in the sidebar to start.")
    else:
        a,b=st.columns([1.3,1])
        with a:
            chart=frames.copy(); chart["timestamp"]=__import__("pandas").to_datetime(chart["timestamp"])
            fig=px.scatter(chart,x="timestamp",y="location",color="severity",hover_data=["description","objects","event_type"],title="Frame event timeline")
            fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig,use_container_width=True)
        with b:
            if st.button("Generate AI mission summary"):
                st.session_state["summary"]=mission_summary(frames.to_dict("records"))
            st.info(st.session_state.get("summary","Generate a one-sentence summary of the mission."))
            counts={}
            for value in frames["objects"].fillna(""):
                for obj in value.split(","):
                    obj=obj.strip()
                    if obj: counts[obj]=counts.get(obj,0)+1
            if counts:
                fig2=px.pie(names=list(counts),values=list(counts.values()),hole=.45,title="Object observations")
                fig2.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig2,use_container_width=True)
    st.markdown("**Latest indexed records**"); st.dataframe(frames.tail(5),use_container_width=True,hide_index=True)

with index:
    st.subheader("Frame-by-frame searchable index")
    c1,c2,c3=st.columns(3)
    keyword=c1.text_input("Object / keyword",placeholder="truck, person, van")
    start=c2.text_input("From timestamp",placeholder="2026-12-23 00:00:00")
    end=c3.text_input("To timestamp",placeholder="2026-12-24 23:59:59")
    found=search_frames(keyword,start or None,end or None)
    st.caption(f"{len(found)} matching frames"); st.dataframe(found,use_container_width=True,hide_index=True)
    if not found.empty:
        chosen=st.selectbox("Inspect frame",found["frame_id"].tolist())
        row=found[found.frame_id==chosen].iloc[0]
        st.write(f'**{row["timestamp"]} · {row["location"]}**')
        st.write(row["description"])
        st.caption(f'Objects: {row["objects"]} · Event: {row["event_type"]} · Severity: {row["severity"]}')

with alert_tab:
    st.subheader("Security and safety alerts")
    if alerts.empty: st.success("No alerts recorded.")
    else:
        for _,a in alerts.iterrows(): st.error(f'🚨 {a["severity"]} · {a["timestamp"]} · {a["location"]}\n\n{a["message"]}')
        st.dataframe(alerts,use_container_width=True,hide_index=True)

with qa:
    st.subheader("Ask the Drone Security Analyst")
    q=st.text_input("Ask a question",placeholder="What vehicles were seen? Were there night-time alerts?")
    if st.button("Ask Agent",type="primary") and q:
        st.session_state["answer"]=ask_agent(q,frames.to_dict("records"),alerts.to_dict("records"))
    if "answer" in st.session_state: st.info(st.session_state["answer"])
    st.caption("Try: What objects were detected? · Show truck events. · Were there any alerts?")

with design:
    st.subheader("System design")
    st.markdown("""
**Pipeline:** Simulated video frame + telemetry → object extraction → event classification → rule-based alert engine → SQLite frame/alert store → dashboard and natural-language investigation.

**Assumptions:** Each frame is timestamped and includes location, altitude and coordinates. A person near a monitored property between 22:00 and 05:00 with a loitering indicator triggers a review alert. The LLM summarises and answers from stored records; deterministic rules trigger alerts.

**Production extensions:** Real RTSP/video ingestion, vision detection and multi-frame tracking, geofencing, event queues, object storage, PostgreSQL/time-series storage, semantic retrieval, alert deduplication, access control and human acknowledgement.
""")
    st.code("Drone feed → Ingestion → Frame/telemetry sync → Detection → Event + alert engine → Index → Dashboard",language="text")
st.divider()
st.caption("Synthetic-data prototype for a hiring assignment · Not connected to a real drone")
