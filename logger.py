# logger.py — caller form
from datetime import datetime
import streamlit as st
from schema import CALLERS, CONTACTED, OBJECTIONS, RESPONSES, OUTCOMES, PROBLEMS
from storage import save_record, load_df
from datetime import datetime
from zoneinfo import ZoneInfo

def render():
    st.title("📞 Call Logger")
    st.caption("Log after every block of 20–25 calls.")

    with st.form("call_form", clear_on_submit=True):
        col1, col2 = st.columns(2)

        with col1:
            date = st.date_input("Date", value=now_bogota.date()
            BOGOTA_TZ = ZoneInfo("America/Bogota")
            now_bogota = datetime.now(BOGOTA_TZ)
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

        submitted = st.form_submit_button("Submit call log", type="primary")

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
        st.success("✅ Call log saved.")

    df = load_df()
    if not df.empty:
        st.subheader("Recent entries")
        preview = df[["Date & Time", "Caller", "Contacted?", "Outcome", "Problems encountered"]]
        st.dataframe(
            preview.tail(5).iloc[::-1],
            use_container_width=True,
            hide_index=True,
        )
