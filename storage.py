# storage.py — Google Sheets backend with read caching
import gspread
import pandas as pd
import streamlit as st
from datetime import datetime
from google.oauth2.service_account import Credentials

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

COLS = [
    "Date & Time", "Caller", "Lead ID / Phone", "Contacted?",
    "Main Objection", "Response Used", "Outcome",
    "What worked", "What did not work", "Change for next block",
    "Problems encountered", "Other problem details",
    "Other objection details", "Other response details",
]

DAILY_COLS = ["Date", "Caller", "Total Calls Made", "Last Updated"]

def _get_spreadsheet():
    creds = Credentials.from_service_account_info(
        st.secrets["gcp_service_account"], scopes=SCOPES,
    )
    return gspread.authorize(creds).open_by_key(st.secrets["sheet_id"]["id"])

def _ensure_header_once(sheet, expected, key):
    """Run the header migration only once per session."""
    if st.session_state.get(key):
        return
    try:
        header = sheet.row_values(1)
        missing = [c for c in expected if c not in header]
        if missing:
            start_col = len(header) + 1
            for i, col_name in enumerate(missing):
                sheet.update_cell(1, start_col + i, col_name)
            st.info(f"Auto-added columns to sheet: {', '.join(missing)}")
        st.session_state[key] = True
    except Exception:
        pass

def _get_sheet():
    sheet = _get_spreadsheet().sheet1
    _ensure_header_once(sheet, COLS, "header_migrated_call_log")
    return sheet

def _get_daily_sheet():
    ss = _get_spreadsheet()
    try:
        ws = ss.worksheet("Daily Totals")
    except gspread.WorksheetNotFound:
        ws = ss.add_worksheet(title="Daily Totals", rows=1000, cols=4)
        ws.append_row(DAILY_COLS)
    _ensure_header_once(ws, DAILY_COLS, "header_migrated_daily")
    return ws

# ─── Contact logs (cached) ───────────────────────────
@st.cache_data(ttl=30)
def _load_df_cached():
    records = _get_sheet().get_all_records()
    if not records:
        return pd.DataFrame(columns=COLS)
    return pd.DataFrame(records)

def load_df() -> pd.DataFrame:
    try:
        return _load_df_cached()
    except Exception as e:
        st.error(f"Could not read from Google Sheets: {e}")
        return pd.DataFrame(columns=COLS)

def save_record(record: dict):
    try:
        _get_sheet().append_row([str(record.get(c, "")) for c in COLS])
        _load_df_cached.clear()  # clear cache so next read sees the new row
    except Exception as e:
        st.error(f"Could not write to Google Sheets: {e}")

# ─── Daily totals (cached) ───────────────────────────
@st.cache_data(ttl=30)
def _load_daily_cached():
    records = _get_daily_sheet().get_all_records()
    if not records:
        return pd.DataFrame(columns=DAILY_COLS)
    return pd.DataFrame(records)

def load_daily_totals() -> pd.DataFrame:
    try:
        return _load_daily_cached()
    except Exception as e:
        st.error(f"Could not read daily totals: {e}")
        return pd.DataFrame(columns=DAILY_COLS)

def save_daily_total(date_str: str, caller: str, total: int) -> str:
    try:
        sheet = _get_daily_sheet()
        records = sheet.get_all_records()
        now = datetime.now().isoformat(timespec="seconds")
        for idx, r in enumerate(records, start=2):
            if str(r.get("Date")) == str(date_str) and r.get("Caller") == caller:
                existing = int(r.get("Total Calls Made") or 0)
                if int(total) > existing:
                    sheet.update(f"C{idx}:D{idx}", [[int(total), now]])
                    _load_daily_cached.clear()
                    return "updated"
                return "unchanged"
        sheet.append_row([date_str, caller, int(total), now])
        _load_daily_cached.clear()
        return "created"
    except Exception as e:
        st.error(f"Could not save daily total: {e}")
        return "error"
