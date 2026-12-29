# app.py — open router between Logger and Dashboard (no auth)
import streamlit as st
import styles
import logger
import dashboard

st.set_page_config(
    page_title="Cold Call Logger",
    page_icon="📞",
    layout="wide",
)

styles.inject()

page = st.sidebar.radio("Navigate", ["Logger", "Dashboard"])

if page == "Logger":
    logger.render()
else:
    dashboard.render()
