# logger.py — caller form (daily total + contact log with conditional Other fields)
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
        "hang-ups, and no-answers. Only the **highest** value is kept."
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
            st.session_state["daily_flash"] = (
                "success", f"✅ Saved {total} calls for {who} on {d}."
            )
        elif result == "updated":
            st.session_state["daily_flash"] = (
                "success", f"✅ Updated to {total} calls for {who} on {d}."
            )
        elif result == "unchanged":
            st.session_state["daily_flash"] = (
                "info", f"ℹ️ {who}'s stored value for {d} is already ≥ {total}."
            )
        st.rerun()

    flash = st.session_state.pop("daily_flash", None)
    if flash:
        kind, msg = flash
        if kind == "success":
            st.success(msg)
        else:
            st.info(msg)

    daily = load_daily_totals()
    if not daily.empty:
        match = daily[
            (daily["Date"].astype(str) == d.isoformat()) & (daily["Caller"] == who)
        ]
        if not match.empty:
            current = int(
                pd.to_numeric(match["Total Calls Made"], errors="coerce").fillna(0).max()
            )
            st.info(
                f"📌 Current stored value for **{who}** on **{d}**: **{current}** calls."
            )


def render():
    st.title("📞 Call Logger")

    _daily_total_section()
    st.divider()

    st.subheader("Contact log")
    st.caption(
        "Log ONLY the contacts you actually had (someone answered). "
        "Voicemails / hang-ups go in the daily total above."
    )

    # ─── Persistent across submissions (same session) ───
    if "session_date" not in st.session_state:
        st.session_state["session_date"] = datetime.now(BOGOTA_TZ).date()
    if "session_caller" not in st.session_state:
        st.session_state["session_caller"] = CALLERS[0]

    # ─── Generation counter — resets every widget except date & caller ───
    if "form_gen" not in st.session_state:
        st.session_state["form_gen"] = 0
    gen = st.session_state["form_gen"]

    now_bogota = datetime.now(BOGOTA_TZ)

    col1, col2 = st.columns(2)

    with col1:
        date = st.date_input("Date", key="session_date")
        time = st.time_input("Time", value=now_bogota.time(), key=f"c_time_{gen}")
        caller = st.selectbox("Caller", CALLERS, key="session_caller")
        lead = st.text_input("Lead ID / Phone", key=f"c_lead_{gen}")
        contacted = st.selectbox("Contacted?", CONTACTED, key=f"c_contacted_{gen}")

    with col2:
        objection = st.selectbox(
            "Main Objection", OBJECTIONS, key=f"c_objection_{gen}"
        )
        other_objection = ""
        if objection == "Other":
            other_objection = st.text_input(
                "Other objection details",
                key=f"c_other_objection_{gen}",
                placeholder="Describe the objection",
            )
        response = st.selectbox("Response Used", RESPONSES, key=f"c_response_{gen}")
        other_response = ""
        if response == "Other":
            other_response = st.text_input(
                "Other response details",
                key=f"c_other_response_{gen}",
                placeholder="Describe what you said or did",
            )
        outcome = st.selectbox("Outcome", OUTCOMES, key=f"c_outcome_{gen}")

    st.subheader("Qualitative notes")
    worked = st.text_area("What worked", placeholder="Optional", key=f"c_worked_{gen}")
    didnt = st.text_area(
        "What did not work", placeholder="Optional", key=f"c_didnt_{gen}"
    )
    change = st.text_area(
        "Change for next block", placeholder="Optional", key=f"c_change_{gen}"
    )

    st.subheader("Problems encountered")
    st.caption(
        "Check every problem you saw during this block of 20–25 calls. "
        "Leave blank if none."
    )
    problems = []
    pcols = st.columns(2)
    for i, p in enumerate(PROBLEMS):
        if pcols[i % 2].checkbox(p, key=f"prob_{p}_{gen}"):
            problems.append(p)

    other_problem_details = ""
    if "Other" in problems:
        other_problem_details = st.text_input(
            "Other problem details",
            key=f"c_other_problem_details_{gen}",
            placeholder="Describe the problem",
        )

    if st.button("Submit contact log", type="primary", key="c_submit"):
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
            "Other problem details": (
                other_problem_details if "Other" in problems else ""
            ),
            "Other objection details": (
                other_objection if objection == "Other" else ""
            ),
            "Other response details": (
                other_response if response == "Other" else ""
            ),
        }
        save_record(record)
        st.session_state["form_gen"] += 1
        st.session_state["show_saved_banner"] = True
        st.rerun()

    if st.session_state.pop("show_saved_banner", False):
        st.success("✅ Contact log saved.")

    df = load_df()
    if not df.empty:
        st.subheader("Recent entries")
        preview_cols = [
            "Date & Time", "Caller", "Contacted?", "Outcome", "Problems encountered",
        ]
        preview_cols = [c for c in preview_cols if c in df.columns]
        preview = df[preview_cols]
        st.dataframe(
            preview.tail(5).iloc[::-1],
            use_container_width=True,
            hide_index=True,
        )
