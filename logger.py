# logger.py — caller form (daily total + contact log)
from datetime import datetime
from zoneinfo import ZoneInfo
import pandas as pd
import streamlit as st
from schema import CALLERS, CONTACTED, OBJECTIONS, RESPONSES, OUTCOMES, PROBLEMS
from storage import (
    save_record, load_df,
    save_daily_total, load_daily_totals,
)

BOGOTA_TZ = ZoneInfo("America/Bogota")

def _daily_total_section():
    st.subheader("📊 Daily Total Calls")
    st.caption(
        "Enter the TOTAL calls you made today — including voicemails, "
        "hang-ups, and no-answers. You can update this number throughout "
        "the day: only the **highest** value is kept."
    )

    now_bogota = datetime.now(BOGOTA_TZ)

    c1, c2, c3 = st.columns([1, 1, 2])
    with c1:
        d = st.date_input("Date", value=now_bogota.date(), key="daily_date")
    with c2:
        who = st.selectbox("Caller", CALLERS, key="daily_caller")
    with c3:
        total = st.number_input(
            "Total Calls Made Today",
            min_value=0, step=1, value=0, key="daily_total",
        )

    if st.button("Save daily total", type="primary", key="daily_submit"):
        result = save_daily_total(d.isoformat(), who, int(total))
        if result == "created":
            st.success(f"✅ Saved {total} calls for {who} on {d}.")
        elif result == "updated":
            st.success(f"✅ Updated to {total} calls for {who} on {d}.")
        elif result == "unchanged":
            st.info(f"ℹ️ {who}'s stored value for {d} is already ≥ {total}. Kept existing.")
        st.rerun()

    # show the currently-stored value for the selected (date, caller)
    daily = load_daily_totals()
    if not daily.empty:
        match = daily[
            (daily["Date"].astype(str) == d.isoformat()) & (daily["Caller"] == who)
        ]
        if not match.empty:
            current = int(pd.to_numeric(match["Total Calls Made"], errors="coerce").fillna(0).max())
            st.info(f"📌 Current stored value for **{who}** on **{d}**: **{current}** calls.")

def render():
    st.title("📞 Call Logger")

    _daily_total_section()
    st.divider()

    st.subheader("Contact log")
    st.caption(
        "Log ONLY the contacts you actually had (someone answered). "
        "Do NOT log voicemails or hang-ups here — those live in the daily total above."
    )

    now_bogota = datetime.now(BOGOTA_TZ)

    with st.form("call_form", clear_on_submit=True):
        col1, col2 = st.columns(2)

        with col1:
            date = st.date_input("Date", value=now_bogota.date())
            time = st.time_input("Time", value=now_bogota.time())
            caller = st.selectbox("Caller", CALLERS)
            lead = st.text_input("Lead ID / Phone")
            contacted = st.selectbox("Contacted?", CONTACTED)

        with col2:
            objection = st.selectbox("Main Objection", OBJECTIONS)
            response = st.selectbox("Response Used", RESPONSES)
            outcome = st.selectbox("Outcome", OUTCOMES)

        st.subheader("Qualitative notes")
        worked = st.text_area("What worked", placeholder="Optional")
        didnt = st.text_area("What did not work", placeholder="Optional")
        change = st.text_area("Change for next block", placeholder="Optional")

        st.subheader("Problems encountered")
        st.caption(
            "Check every problem you saw during this block of 20–25 calls. "
            "Leave blank if none."
        )
        problems = []
        pcols = st.columns(2)
        for i, p in enumerate(PROBLEMS):
            if pcols[i % 2].checkbox(p, key=f"prob_{p}"):
                problems.append(p)

        other = st.text_input(
            "Other problem details",
            placeholder="Only fill if you checked Other above",
        )

        submitted = st.form_submit_button("Submit contact log", type="primary")

    if submitted:
        record = {
            "Date & Time": f"{date} {time.strftime('%H:%M')}",
            "Caller": caller,
            "Lead ID / Phone": lead,
            "Contacted?": contacted,
            "Main Objection": objection,
            "Response Used": response,
            "Outcome": outcome,
            "What worked": worked,
            "What did not work": didnt,
            "Change for next block": change,
            "Problems encountered": "; ".join(problems),
            "Other problem details": other,
        }
        save_record(record)
        st.success("✅ Contact log saved.")

    df = load_df()
    if not df.empty:
        st.subheader("Recent entries")
        preview = df[["Date & Time", "Caller", "Contacted?", "Outcome", "Problems encountered"]]
        st.dataframe(preview.tail(5).iloc[::-1], use_container_width=True, hide_index=True)
