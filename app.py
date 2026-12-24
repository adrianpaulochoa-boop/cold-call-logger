# app.py — router between Logger and Dashboard
import streamlit as st
import logger

st.set_page_config(
    page_title="Cold Call Logger",
    page_icon="📞",
    layout="wide",
)

page = st.sidebar.radio("Navigate", ["Logger", "Dashboard"])

if page == "Logger":
    logger.render()
else:
    st.title("📊 Supervisor Dashboard")
    st.info("Coming in Step 2 — KPIs, recent calls table, and grouped charts.")
