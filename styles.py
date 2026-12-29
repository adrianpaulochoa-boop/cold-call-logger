# styles.py — global CSS injection and reusable style helpers
import streamlit as st

CSS = """
<style>
/* ─── Primary buttons — dark text on white background ─── */
.stButton > button[kind="primary"],
.stButton > button[kind="primaryFormSubmit"] {
    background-color: #FFFFFF !important;
    color: #0A1A2F !important;
    border: 1px solid #FFFFFF !important;
    font-weight: 600;
}
.stButton > button[kind="primary"]:hover,
.stButton > button[kind="primaryFormSubmit"]:hover {
    background-color: #D6E4F0 !important;
    color: #0A1A2F !important;
    border-color: #D6E4F0 !important;
}

/* ─── Secondary buttons — outlined, readable on navy ─── */
.stButton > button[kind="secondary"] {
    background-color: transparent !important;
    color: #FFFFFF !important;
    border: 1px solid #FFFFFF !important;
}
.stButton > button[kind="secondary"]:hover {
    background-color: #12263F !important;
    color: #FFFFFF !important;
    border-color: #FFFFFF !important;
}

/* ─── Date input text stays white ─── */
[data-testid="stDateInput"] input {
    color: #FFFFFF !important;
}
</style>
"""


def inject():
    """Inject global CSS. Call once at the top of app.py."""
    st.markdown(CSS, unsafe_allow_html=True)
