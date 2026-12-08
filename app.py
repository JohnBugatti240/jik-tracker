import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="JIK Daily Plan - EHS to QC", layout="wide")
st.title("JIK Team Tracker | Daily Plan - EHS to Closing QC")
st.caption("EHS CLOSED -> POST QC STATUS: TO BE EXECUTED -> REVIEWING -> CLOSED | ISDP Account Included")

# Exact columns from your Excel
COLS = ["TL Name","Contact","ISDP Account","Skills (MW/WL)","Team Status","Region","DU ID","Customer Site Name","Scope","Distance To Site(KM)","Estimated arrival time","EHS CLOSED","REMARKS","POST QC STATUS"]

EHS_VALUES = ["EHS CLOSED", "PENDING"]
POSTQC_VALUES = ["TO BE EXECUTED", "REVIEWING", "CLOSED"]

if "data" not in st.session_state:
    st.session_state.data = pd.DataFrame([
        {"TL Name": "Habib", "Contact": "055XXXX", "ISDP Account": "JIK-09", "Skills (MW/WL)": "MW", "Team Status": "ONSITE", "Region": "OTI", "DU ID": "OTI-001", "Customer Site Name": "ASHANKONYA ASAKYIRE", "Scope": "RRU REL", "Distance To Site(KM)": "ONSITE", "Estimated arrival time": "ETA Before 9AM", "EHS CLOSED": "EHS CLOSED", "REMARKS": "", "POST QC STATUS": "TO BE EXECUTED"},
        {"TL Name": "Kofi", "Contact": "055XXXX", "ISDP Account": "JIK-09", "Skills (MW/WL)": "MW", "Team Status": "ONSITE", "Region": "OTI", "DU ID": "OTI-002", "Customer Site Name": "DAMBAI REGIONAL CC", "Scope": "RRU REL", "Distance To Site(KM)": "ONSITE", "Estimated arrival time": "ETA Before 9AM", "EHS CLOSED": "EHS CLOSED", "REMARKS": "", "POST QC STATUS": "REVIEWING"},
        {"TL Name": "Daniel", "Contact": "055XXXX", "ISDP Account": "JIK-19", "Skills (MW/WL)": "WL", "Team Status": "ONSITE", "Region": "North Region", "DU ID": "NR-001", "Customer Site Name": "SAYAYILLA", "Scope": "RRU REL", "Distance To Site(KM)": "ONSITE", "Estimated arrival time": "ETA Before 9AM", "EHS CLOSED": "EHS CLOSED", "REMARKS": "", "POST QC STATUS": "TO BE EXECUTED"},
        {"TL Name": "Twea", "Contact": "055XXXX", "ISDP Account": "JIK-05", "Skills (MW/WL)": "MW", "Team Status": "ONSITE", "Region": "SAVANNAH", "DU ID": "SAV-001", "Customer Site Name": "FITTO CUT", "Scope": "RRU REL", "Distance To Site(KM)": "ONSITE", "Estimated arrival time": "ETA Before 10PM", "EHS CLOSED": "EHS CLOSED", "REMARKS": "", "POST QC STATUS": "REVIEWING"},
        {"TL Name": "Samuel", "Contact": "055XXXX", "ISDP Account": "JIK-17", "Skills (MW/WL)": "WL", "Team Status": "ONSITE", "Region": "OTI", "DU ID": "OTI-003", "Customer Site Name": "KPETI", "Scope": "RRU REL", "Distance To Site(KM)": "ONSITE", "Estimated arrival time": "ETA Before 9AM", "EHS CLOSED": "EHS CLOSED", "REMARKS": "Team enroute / Network issue", "POST QC STATUS": "REVIEWING"},
        {"TL Name": "Jaliphet", "Contact": "055XXXX", "ISDP Account": "JIK-08", "Skills (MW/WL)": "MW", "Team Status": "Intransit", "Region": "SAVANNAH", "DU ID": "SAV-002", "Customer Site Name": "SHIMISHE", "Scope": "RRU REL", "Distance To Site(KM)": "Intransit", "Estimated arrival time": "PENDING", "EHS CLOSED": "PENDING", "REMARKS": "ETA @4PM", "POST QC STATUS": "TO BE EXECUTED"},
    ])

df = st.session_state.data

# Upload - keep exact columns
st.sidebar.header("Upload Daily Plan")
uploaded = st.sidebar.file_uploader("Upload JIK TODAY PLAN.xlsx", type=["xlsx", "csv"])
if uploaded:
    try:
        df = pd.read_excel(uploaded, sheet_name=0)
    except:
        df = pd.read_csv(uploaded)
    # Clean header spaces only, keep names
    df.columns = [str(c).strip() for c in df.columns]
    st.session_state.data = df
    st.sidebar.success(f"Loaded {len(df)} rows")

# Ensure missing columns exist so app never crashes with KeyError
for c in COLS:
    if c not in df.columns:
        df[c] = ""

# Filters
st.sidebar.header("Filters")
ehs_filter = st.sidebar.multiselect("EHS CLOSED", EHS_VALUES, default=EHS_VALUES)
postqc_filter = st.sidebar.multiselect("POST QC STATUS", POSTQC_VALUES, default=POSTQC_VALUES)
region_filter = st.sidebar.multiselect("Region", sorted(df['Region'].dropna().astype(str).unique().tolist()) if 'Region' in df.columns else [])
isdp_filter = st.sidebar.multiselect("ISDP Account", sorted(df['ISDP Account'].dropna().astype(str).unique().tolist()) if 'ISDP Account' in df.columns else [])

filtered = df.copy()
if ehs_filter:
    filtered = filtered[filtered['EHS CLOSED'].astype(str).str.strip().str.upper().isin(ehs_filter)]
if postqc_filter:
    filtered = filtered[filtered['POST QC STATUS'].astype(str).str.strip().str.upper().isin(postqc_filter)]
if region_filter:
    filtered = filtered[filtered['Region'].isin(region_filter)]
if isdp_filter:
    filtered = filtered[filtered['ISDP Account'].isin(isdp_filter)]

tab1, tab2, tab3, tab4 = st.tabs(["📊 Today's Progress", "📍 Location / ETA", "👔 Huawei Daily Report", "📤 ISDP Export"])

with tab1:
    total = len(filtered)
    ehs_closed = len(filtered[filtered['EHS CLOSED'].astype(str).str.strip().str.upper() == 'EHS CLOSED'])
    ehs_pending = len(filtered[filtered['EHS CLOSED'].astype(str).str.strip().str.upper() == 'PENDING'])
    to_exec = len(filtered[filtered['POST QC STATUS'].astype(str).str.strip().str.upper() == 'TO BE EXECUTED'])
    reviewing = len(filtered[filtered['POST QC STATUS'].astype(str).str.strip().str.upper() == 'REVIEWING'])
    qc_closed = len(filtered[filtered['POST QC STATUS'].astype(str).str.strip().str.upper() == 'CLOSED'])
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Teams Today", total)
    c2.metric("EHS CLOSED", ehs_closed)
    c3.metric("TO BE EXECUTED", to_exec)
    c4.metric("REVIEWING", reviewing)
    c5.metric("QC CLOSED ✅", qc_closed)

    st.subheader("POST QC STATUS Breakdown")
    st.bar_chart(filtered['POST QC STATUS'].astype(str).str.strip().str.upper().value_counts())

    st.subheader("Today's Plan - All Columns")
    st.dataframe(filtered[COLS], use_container_width=True)

    st.subheader("✏️ Update Status Quickly - EHS / POST QC / REMARKS")
    if len(filtered) > 0:
        idx = st.selectbox("Select Row", filtered.index.tolist(), format_func=lambda i: f"{filtered.loc[i, 'ISDP Account']} - {filtered.loc[i, 'Customer Site Name']} - {filtered.loc[i, 'TL Name']}")
        col1, col2, col3 = st.columns(3)
        with col1:
            curr_ehs = str(filtered.loc[idx, 'EHS CLOSED']).strip().upper()
            new_ehs = st.selectbox("EHS CLOSED", EHS_VALUES, index=EHS_VALUES.index(curr_ehs) if curr_ehs in EHS_VALUES else 0)
        with col2:
            curr_post = str(filtered.loc[idx, 'POST QC STATUS']).strip().upper()
            new_post = st.selectbox("POST QC STATUS", POSTQC_VALUES, index=POSTQC_VALUES.index(curr_post) if curr_post in POSTQC_VALUES else 0)
        with col3:
            new_team_status = st.selectbox("Team Status", ["ONSITE","Intransit","PENDING","ONHOLD"], index=0)
        new_remark = st.text_input("REMARKS", value=str(filtered.loc[idx, 'REMARKS']))
        new_eta = st.text_input("Estimated arrival time", value=str(filtered.loc[idx, 'Estimated arrival time']))
        if st.button("Save Update"):
            st.session_state.data.loc[idx, 'EHS CLOSED'] = new_ehs
            st.session_state.data.loc[idx, 'POST QC STATUS'] = new_post
            st.session_state.data.loc[idx, 'REMARKS'] = new_remark
            st.session_state.data.loc[idx, 'Estimated arrival time'] = new_eta
            st.session_state.data.loc[idx, 'Team Status'] = new_team_status
            st.success("Updated!")
            st.rerun()

    st.subheader("🔄 Move Team to Next Site (When POST QC = CLOSED)")
    if len(filtered) > 0:
        team_to_move = st.selectbox("ISDP Account to Move", sorted(filtered['ISDP Account'].astype(str).unique().tolist()))
        next_site = st.text_input("Next Customer Site Name")
        next_du = st.text_input("Next DU ID")
        next_region = st.text_input("Next Region")
        if st.button("Move Team to Next Site"):
            new_row = {"TL Name": "", "Contact": "", "ISDP Account": team_to_move, "Skills (MW/WL)": "", "Team Status": "Intransit", "Region": next_region, "DU ID": next_du, "Customer Site Name": next_site, "Scope": "", "Distance To Site(KM)": "Intransit", "Estimated arrival time": "PENDING", "EHS CLOSED": "PENDING", "REMARKS": "Moved after QC CLOSED", "POST QC STATUS": "TO BE EXECUTED"}
            st.session_state.data = pd.concat([st.session_state.data, pd.DataFrame([new_row])], ignore_index=True)
            st.success(f"{team_to_move} moved to {next_site}")
            st.rerun()

with tab2:
    st.header("Where is each team now? Location / ETA")
    st.dataframe(filtered[["TL Name","Contact","ISDP Account","Team Status","Region","Customer Site Name","Distance To Site(KM)","Estimated arrival time","EHS CLOSED","REMARKS","POST QC STATUS"]], use_container_width=True)

with tab3:
    st.header(f"Huawei Daily Report - {datetime.now().strftime('%Y-%m-%d')}")
    st.write(f"**Total:** {total} | **EHS CLOSED:** {ehs_closed} | **EHS PENDING:** {ehs_pending} | **TO BE EXECUTED:** {to_exec} | **REVIEWING:** {reviewing} | **QC CLOSED:** {qc_closed}")
    st.write("**Teams with ETA / Remarks:**")
    st.dataframe(filtered[filtered['REMARKS'].astype(str).str.len() > 2], use_container_width=True)
    st.write("Copy for Huawei WhatsApp:")
    st.code(f"JIK Update {datetime.now().strftime('%d %b')}: {total} Teams | EHS Closed: {ehs_closed} | Post QC To Be Executed: {to_exec} | Reviewing: {reviewing} | QC Closed: {qc_closed}")

with tab4:
    st.header("ISDP Export")
    st.write("Download this file and upload to ISDP - same columns as your Excel.")
    csv = filtered[COLS].to_csv(index=False).encode('utf-8')
    st.download_button("Download ISDP Export (CSV)", csv, f"JIK_ISDP_{datetime.now().strftime('%Y-%m-%d')}.csv", "text/csv")
    st.dataframe(filtered[["ISDP Account","DU ID","Customer Site Name","EHS CLOSED","POST QC STATUS","REMARKS"]], use_container_width=True)