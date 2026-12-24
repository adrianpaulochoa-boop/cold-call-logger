# dashboard.py — supervisor analytics (calendar day filter + Total Calls Made)
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from storage import load_df, load_daily_totals

BAR_COLOR = "#D6E4F0"
BOGOTA_TZ = ZoneInfo("America/Bogota")

def _bar_from_counts(counts: pd.Series, title: str):
    fig = go.Figure(
        go.Bar(
            x=counts.values, y=counts.index, orientation="h",
            marker_color=BAR_COLOR, text=counts.values,
            textposition="outside", textfont=dict(color="#FFFFFF"),
        )
    )
    fig.update_layout(
        title=dict(text=title, font=dict(color="#FFFFFF", size=14)),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#FFFFFF"),
        margin=dict(l=10, r=40, t=40, b=10), height=350,
        showlegend=False,
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(autorange="reversed"),
    )
    return fig

def _df_dates(frame: pd.DataFrame) -> pd.Series:
    if frame.empty or "Date & Time" not in frame.columns:
        return pd.Series(dtype=str)
    return pd.to_datetime(frame["Date & Time"], errors="coerce").dt.strftime("%Y-%m-%d")

def _compute_total_calls(daily_df: pd.DataFrame, caller_filter: str) -> int:
    """Max per (caller, day), then sum.
    - Single caller + single day  → that caller's max for the day
    - All callers + single day    → sum of both callers' maxes for that day
    - All days                    → cumulative across days
    """
    if daily_df.empty:
        return 0
    d = daily_df.copy()
    d["Total Calls Made"] = pd.to_numeric(d["Total Calls Made"], errors="coerce").fillna(0)
    d["Date"] = d["Date"].astype(str)
    if caller_filter != "All":
        d = d[d["Caller"] == caller_filter]
        if d.empty:
            return 0
    return int(d.groupby(["Caller", "Date"])["Total Calls Made"].max().sum())

def render():
    st.title("📊 Supervisor Dashboard")

    df = load_df()
    daily = load_daily_totals()

    if df.empty and daily.empty:
        st.info("No records yet. Log a call from the **Logger** page.")
        return

    # ─── Collect available callers ─────────────────
    df_callers = set(df["Caller"].dropna().unique().tolist()) if not df.empty else set()
    daily_callers = set(daily["Caller"].dropna().unique().tolist()) if not daily.empty else set()
    callers = sorted([c for c in (df_callers | daily_callers) if c])

    # ─── Filters ────────────────────────────────────
    fcol1, fcol2 = st.columns([1, 1])
    with fcol1:
        caller_filter = st.selectbox("Filter by caller", ["All"] + callers, index=0)
    with fcol2:
        use_day_filter = st.checkbox("Filter by specific day", value=False)

    day_filter_iso = None
    if use_day_filter:
        # Initialize the calendar state to today on first use
        if "dashboard_day_filter" not in st.session_state:
            st.session_state["dashboard_day_filter"] = datetime.now(BOGOTA_TZ).date()

        # Quick-pick buttons — placed BEFORE the widget so their
        # session_state writes take effect on the same rerun
        qcol1, qcol2, _ = st.columns([1, 1, 3])
        if qcol1.button("Today", use_container_width=True):
            st.session_state["dashboard_day_filter"] = datetime.now(BOGOTA_TZ).date()
        if qcol2.button("Yesterday", use_container_width=True):
            st.session_state["dashboard_day_filter"] = (
                datetime.now(BOGOTA_TZ) - timedelta(days=1)
            ).date()

        # The calendar itself
        day_filter_date = st.date_input("📅 Select day", key="dashboard_day_filter")
        day_filter_iso = day_filter_date.isoformat()

    # ─── Apply filters ─────────────────────────────
    df_f = df.copy()
    daily_f = daily.copy()
    if day_filter_iso is not None:
        if not df_f.empty:
            df_f = df_f[_df_dates(df_f) == day_filter_iso]
        if not daily_f.empty:
            daily_f = daily_f[daily_f["Date"].astype(str) == day_filter_iso]
    if not df_f.empty and caller_filter != "All":
        df_f = df_f[df_f["Caller"] == caller_filter]
    if not daily_f.empty and caller_filter != "All":
        daily_f = daily_f[daily_f["Caller"] == caller_filter]

    # ─── Active filter caption ─────────────────────
    if day_filter_iso:
        day_display = datetime.fromisoformat(day_filter_iso).strftime("%a, %b %d, %Y")
    else:
        day_display = "all"
    st.caption(f"Active filters — caller **{caller_filter}** · day **{day_display}**")

    # ─── KPI calculations ───────────────────────────
    total_calls = _compute_total_calls(daily_f, caller_filter)
    contacted_yes = int((df_f["Contacted?"] == "Yes").sum()) if not df_f.empty else 0
    sales = int((df_f["Outcome"] == "Sale").sum()) if not df_f.empty else 0
    contact_rate = (contacted_yes / total_calls * 100) if total_calls > 0 else None

    # ─── KPI cards ──────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Contacts logged", len(df_f))
    c2.metric("Contacted = Yes", contacted_yes)
    c3.metric("Sales", sales)
    c4.metric(
        "Total Calls Made",
        total_calls,
        delta=(f"{contact_rate:.1f}% contact rate" if contact_rate is not None else "no calls logged"),
        delta_color="off",
    )

    st.divider()

    # ─── Recent calls ───────────────────────────────
    st.subheader("Recent calls")
    if df_f.empty:
        st.info("No contact logs match the current filter.")
    else:
        preview_cols = [
            "Date & Time", "Caller", "Contacted?",
            "Outcome", "Main Objection", "Problems encountered",
        ]
        preview_cols = [c for c in preview_cols if c in df_f.columns]
        table = df_f[preview_cols].sort_values("Date & Time", ascending=False)
        st.dataframe(table, use_container_width=True, hide_index=True)

    st.divider()

    # ─── Charts ─────────────────────────────────────
    col_a, col_b = st.columns(2)

    with col_a:
        if df_f.empty:
            st.info("No problems logged yet for this filter.")
        else:
            exploded = df_f["Problems encountered"].fillna("").astype(str).str.split("; ").explode()
            exploded = exploded[exploded != ""]
            if exploded.empty:
                st.info("No problems logged yet for this filter.")
            else:
                st.plotly_chart(
                    _bar_from_counts(exploded.value_counts(), "Problems encountered"),
                    use_container_width=True,
                )

    with col_b:
        if df_f.empty:
            st.info("No objections logged yet for this filter.")
        else:
            obj = df_f["Main Objection"].fillna("").astype(str)
            obj = obj[obj != ""]
            if obj.empty:
                st.info("No objections logged yet for this filter.")
            else:
                st.plotly_chart(
                    _bar_from_counts(obj.value_counts(), "Main Objection"),
                    use_container_width=True,
                )
                    _bar_from_counts(obj.value_counts(), "Main Objection"),
                    use_container_width=True,
                )
