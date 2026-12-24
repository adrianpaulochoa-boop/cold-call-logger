# storage.py — Google Sheets backend
import gspread
import pandas as pd
import streamlit as st
from google.oauth2.service_account import Credentials

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

COLS = [
    "Date & Time",
    "Caller",
    "Lead ID / Phone",
    "Contacted?",
    "Main Objection",
    "Response Used",
    "Outcome",
    "What worked",
    "What did not work",
    "Change for next block",
    "Problems encountered",
    "Other problem details",
]

def _get_sheet():
    creds = Credentials.from_service_account_info(
        st.secrets["gcp_service_account"],
        scopes=SCOPES,
    )
    client = gspread.authorize(creds)
    return client.open_by_key(st.secrets["sheet_id"]["id"]).sheet1

def load_df() -> pd.DataFrame:
    try:
        sheet = _get_sheet()
        records = sheet.get_all_records()
        if not records:
            return pd.DataFrame(columns=COLS)
        return pd.DataFrame(records)
    except Exception as e:
        st.error(f"Could not read from Google Sheets: {e}")
        return pd.DataFrame(columns=COLS)

def save_record(record: dict):
    try:
        sheet = _get_sheet()
        row = [str(record.get(c, "")) for c in COLS]
        sheet.append_row(row)
    except Exception as e:
        st.error(f"Could not write to Google Sheets: {e}")
