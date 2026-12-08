import streamlit as st
import pandas as pd
from datetime import datetime
import os

st.set_page_config(page_title="JIK Daily Plan - EHS to QC", layout="wide")
st.title("JIK Team Tracker | Daily Plan - EHS to Closing QC")
st.caption("EHS CLOSED -> POST QC STATUS: TO BE EXECUTED -> REVIEWING -> CLOSED")

COLS = ["TL Name","Contact","ISDP Account","Skills (MW/WL)","Team Status","Region","DU ID","Customer Site Name","Scope","Distance To Site(KM)","Estimated arrival time","EHS CLOSED","REMARKS","POST QC STATUS"]
EHS_VALUES = ["EHS CLOSED", "PENDING"]
POSTQC_VALUES = ["TO BE EXECUTED", "REVIEWING", "CLOSED"]

if "data" not in st.session_state:
    loaded = False
    # Try to auto-load your real Excel - same folder as app.py
    for fname in ["JIK TODAY PLAN.xlsx", "JIK TODAY PLAN.xls", "jik today plan.xlsx"]:
        if os.path.exists(fname):
            try:
                df0 = pd.read_excel(fname, sheet_name=0)
                df0.columns = [str(c).strip() for c in df0.columns]
                st.session_state.data = df0
                loaded = True
                break
            except:
                pass
    if not loaded:
        st.session_state.data = pd.DataFrame([
            {"TL Name": "Habib", "Contact": "", "ISDP Account": "JIK-09", "Skills (MW/WL)": "MW", "Team Status": "ONSITE", "Region": "OTI", "DU ID": "", "Customer Site Name": "ASHANKONYA ASAKYIRE", "Scope": "", "Distance To Site(KM)": "ONSITE", "Estimated arrival time": "ETA Before 9AM", "EHS CLOSED": "EHS CLOSED", "REMARKS": "", "POST QC STATUS": "TO BE EXECUTED"},
        ])

df = st.session_state.data

st.sidebar.header("Upload Daily Plan - to update")
uploaded = st.sidebar.file_uploader("Upload new JIK TODAY PLAN.xlsx", type=["xlsx", "csv"])
if uploaded:
    try:
        df = pd.read_excel(uploaded, sheet_name=0)
    except:
        df = pd.read_csv(uploaded)
    df.columns = [str(c).strip() for c in df.columns]
    st.session_state.data = df
    st.sidebar.success(f"Loaded {len(df)} rows")

for c in COLS:
    if c not in df.columns:
        df[c] = ""

st.sidebar.header("Filters")
ehs_filter = st.sidebar.multiselect("EHS CLOSED", EHS_VALUES, default=EHS_VALUES)
postqc_filter = st.sidebar.multiselect("POST QC STATUS", POSTQC_VALUES, default=POSTQC_VALUES)
filtered = df.copy()
if ehs_filter:
    filtered = filtered[filtered['EHS CLOSED'].astype(str).str.strip().str.upper().isin(ehs_filter)]
if postqc_filter:
    filtered = filtered[filtered['POST QC STATUS'].astype(str).str.strip().str.upper().isin(postqc_filter)]

tab1, tab2, tab3, tab4 = st.tabs(["📊 Today's Progress", "📍 Location / ETA", "👔 Huawei Daily Report", "📤 ISDP Export"])
with tab1:
    total = len(filtered)
    ehs_closed = len(filtered[filtered['EHS CLOSED'].astype(str).str.strip().str.upper() == 'EHS CLOSED'])
    to_exec = len(filtered[filtered['POST QC STATUS'].astype(str).str.strip().str.upper() == 'TO BE EXECUTED'])
    reviewing = len(filtered[filtered['POST QC STATUS'].astype(str).str.strip().str.upper() == 'REVIEWING'])
    qc_closed = len(filtered[filtered['POST QC STATUS'].astype(str).str.strip().str.upper() == 'CLOSED'])
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Teams Today", total)
    c2.metric("EHS CLOSED", ehs_closed)
    c3.metric("TO BE EXECUTED", to_exec)
    c4.metric("REVIEWING", reviewing)
    c5.metric("QC CLOSED ✅", qc_closed)
    st.subheader("EHS STATUS Breakdown")
    st.bar_chart(filtered['EHS CLOSED'].astype(str).str.strip().str.upper().value_counts())
    st.subheader("POST QC STATUS Breakdown")
    st.bar_chart(filtered['POST QC STATUS'].astype(str).str.strip().str.upper().value_counts())
    st.bar_chart(filtered['POST QC STATUS'].astype(str).str.strip().str.upper().value_counts())
    st.subheader("Today's Plan - All Columns")
    st.dataframe(filtered[COLS], use_container_width=True)
    st.subheader("✏️ Update Status Quickly")
    if len(filtered) > 0:
        idx = st.selectbox("Select Row", filtered.index.tolist(), format_func=lambda i: f"{filtered.loc[i, 'ISDP Account']} - {filtered.loc[i, 'Customer Site Name']} - {filtered.loc[i, 'TL Name']}")
        col1, col2 = st.columns(2)
        with col1:
            curr_ehs = str(filtered.loc[idx, 'EHS CLOSED']).strip().upper()
            new_ehs = st.selectbox("EHS CLOSED", EHS_VALUES, index=EHS_VALUES.index(curr_ehs) if curr_ehs in EHS_VALUES else 0)
        with col2:
            curr_post = str(filtered.loc[idx, 'POST QC STATUS']).strip().upper()
            new_post = st.selectbox("POST QC STATUS", POSTQC_VALUES, index=POSTQC_VALUES.index(curr_post) if curr_post in POSTQC_VALUES else 0)
        new_remark = st.text_input("REMARKS", value=str(filtered.loc[idx, 'REMARKS']))
        if st.button("Save Update"):
            st.session_state.data.loc[idx, 'EHS CLOSED'] = new_ehs
            st.session_state.data.loc[idx, 'POST QC STATUS'] = new_post
            st.session_state.data.loc[idx, 'REMARKS'] = new_remark
            st.success("Updated!")
            st.rerun()
with tab2:
    st.header("Where is each team now? Location / ETA")
    st.dataframe(filtered[["TL Name","Contact","ISDP Account","Team Status","Region","Customer Site Name","Distance To Site(KM)","Estimated arrival time","EHS CLOSED","REMARKS","POST QC STATUS"]], use_container_width=True)
with tab3:
    st.header(f"Huawei Daily Report - {datetime.now().strftime('%Y-%m-%d')}")
    st.write(f"**Total:** {total} | **EHS CLOSED:** {ehs_closed} | **TO BE EXECUTED:** {to_exec} | **REVIEWING:** {reviewing} | **QC CLOSED:** {qc_closed}")
    st.code(f"JIK Update {datetime.now().strftime('%d %b')}: {total} Teams | EHS Closed: {ehs_closed} | Post QC To Be Executed: {to_exec} | Reviewing: {reviewing} | QC Closed: {qc_closed}")
with tab4:
    st.header("ISDP Export")
    csv = filtered[COLS].to_csv(index=False).encode('utf-8')
    st.download_button("Download ISDP Export (CSV)", csv, f"JIK_ISDP_{datetime.now().strftime('%Y-%m-%d')}.csv", "text/csv")
    st.dataframe(filtered[["ISDP Account","DU ID","Customer Site Name","EHS CLOSED","POST QC STATUS","REMARKS"]], use_container_width=True)