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

/* ─── KPI metric cards — boxed with hover lift ─── */
[data-testid="stMetric"] {
    background-color: #12263F !important;
    border: 1px solid #1E3A5F !important;
    border-radius: 12px !important;
    padding: 18px 20px !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.25) !important;
}
[data-testid="stMetric"]:hover {
    background-color: #1A3450 !important;
    border-color: #D6E4F0 !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.45) !important;
}
[data-testid="stMetricLabel"] {
    font-size: 0.85rem !important;
    font-weight: 500 !important;
    opacity: 0.85 !important;
    letter-spacing: 0.02em !important;
}
[data-testid="stMetricValue"] {
    font-size: 2rem !important;
    font-weight: 700 !important;
    color: #FFFFFF !important;
}
[data-testid="stMetricDelta"] {
    font-size: 0.8rem !important;
    opacity: 0.9 !important;
}

/* ─── Sidebar navigation radio — large, boxed, hoverable ─── */
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label,
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label *,
[data-testid="stSidebar"] [data-testid="stRadio"] [data-baseweb="radio"],
[data-testid="stSidebar"] [data-testid="stRadio"] [data-baseweb="radio"] *,
[data-testid="stSidebar"] .stRadio [role="radiogroup"] label,
[data-testid="stSidebar"] .stRadio [role="radiogroup"] label * {
    font-size: 1.3rem !important;
    font-weight: 600 !important;
    line-height: 1.6 !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"],
[data-testid="stSidebar"] .stRadio [role="radiogroup"] {
    gap: 10px !important;
}

/* Resting box */
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label,
[data-testid="stSidebar"] .stRadio [role="radiogroup"] label {
    background-color: #0F2440 !important;
    border: 1px solid #1E3A5F !important;
    border-radius: 10px !important;
    padding: 12px 14px !important;
    margin: 0 !important;
    cursor: pointer !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.2) !important;
    width: 100% !important;
}

/* Hover */
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:hover,
[data-testid="stSidebar"] .stRadio [role="radiogroup"] label:hover {
    background-color: #1A3450 !important;
    border-color: #D6E4F0 !important;
    transform: translateX(3px) !important;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.4) !important;
}

/* Selected (checked) option — inset ring, no layout shift */
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked),
[data-testid="stSidebar"] .stRadio [role="radiogroup"] label:has(input:checked) {
    background-color: #1A3450 !important;
    border-color: #D6E4F0 !important;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.35), 0 0 0 1px #D6E4F0 inset !important;
}

/* "Navigate" section label */
[data-testid="stSidebar"] [data-testid="stRadio"] > label {
    font-size: 1rem !important;
    font-weight: 600 !important;
    opacity: 0.9 !important;
}
</style>
"""


def inject():
    """Inject global CSS. Call once at the top of app.py."""
    st.markdown(CSS, unsafe_allow_html=True)
