# dashboard.py — supervisor analytics (calendar day filter, KPIs, notes, charts)
from datetime import datetime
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
            x=counts.values,
            y=counts.index,
            orientation="h",
            marker_color=BAR_COLOR,
            text=counts.values,
            textposition="outside",
            textfont=dict(color="#FFFFFF"),
        )
    )
    fig.update_layout(
        title=dict(text=title, font=dict(color="#FFFFFF", size=14)),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#FFFFFF"),
        margin=dict(l=10, r=40, t=40, b=10),
        height=350,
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
    if daily_df.empty:
        return 0
    d = daily_df.copy()
    d["Total Calls Made"] = pd.to_numeric(
        d["Total Calls Made"], errors="coerce"
    ).fillna(0)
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

    # ─── Collect callers ───────────────────────────
    df_callers = set(df["Caller"].dropna().unique().tolist()) if not df.empty else set()
    daily_callers = (
        set(daily["Caller"].dropna().unique().tolist()) if not daily.empty else set()
    )
    callers = sorted([c for c in (df_callers | daily_callers) if c])

    # ─── Filters ───────────────────────────────────
    fcol1, fcol2 = st.columns([1, 1])
    with fcol1:
        caller_filter = st.selectbox("Filter by caller", ["All"] + callers, index=0)
    with fcol2:
        day_filter_date = st.date_input(
            "📅 Select day",
            value=datetime.now(BOGOTA_TZ).date(),
            key="dashboard_day_filter",
        )
    day_filter_iso = day_filter_date.isoformat()

    # ─── Apply filters ─────────────────────────────
    df_f = df.copy()
    daily_f = daily.copy()
    if not df_f.empty:
        df_f = df_f[_df_dates(df_f) == day_filter_iso]
    if not daily_f.empty:
        daily_f = daily_f[daily_f["Date"].astype(str) == day_filter_iso]
    if not df_f.empty and caller_filter != "All":
        df_f = df_f[df_f["Caller"] == caller_filter]
    if not daily_f.empty and caller_filter != "All":
        daily_f = daily_f[daily_f["Caller"] == caller_filter]

    # ─── Active filter confirmation ────────────────
    day_display = day_filter_date.strftime("%a, %b %d, %Y")
    n_contacts = len(df_f)
    n_objections = (
        int(
            df_f["Main Objection"].fillna("").astype(str).str.strip().ne("").sum()
        )
        if not df_f.empty
        else 0
    )
    n_problems = 0
    if not df_f.empty:
        exploded_c = (
            df_f["Problems encountered"]
            .fillna("")
            .astype(str)
            .str.split("; ")
            .explode()
        )
        n_problems = int((exploded_c.fillna("").astype(str).str.strip() != "").sum())

    st.caption(
        f"Showing **{day_display}** · caller **{caller_filter}** · "
        f"**{n_contacts}** contact log(s) · **{n_objections}** objection(s) · "
        f"**{n_problems}** problem tick(s)"
    )

    # ─── KPI calculations ──────────────────────────
    total_calls = _compute_total_calls(daily_f, caller_filter)

    if not df_f.empty:
        contacted_yes = int(
            df_f["Contacted?"].astype(str).str.strip().str.lower().eq("yes").sum()
        )
        sales = int(
            df_f["Outcome"]
            .astype(str)
            .str.strip()
            .str.lower()
            .eq("order placed")
            .sum()
        )
    else:
        contacted_yes = 0
        sales = 0

    contact_rate = (contacted_yes / total_calls * 100) if total_calls > 0 else None

    # ─── KPI cards ─────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Contacts logged", n_contacts)
    c2.metric("Contacted = Yes", contacted_yes)
    c3.metric("Sales", sales)
    c4.metric(
        "Total Calls Made",
        total_calls,
        delta=(
            f"{contact_rate:.1f}% contact rate"
            if contact_rate is not None
            else "no calls logged"
        ),
        delta_color="off",
    )

    st.divider()

    # ─── Recent calls ──────────────────────────────
    st.subheader(f"Recent calls — {day_display}")
    if df_f.empty:
        st.info("No contact logs match the current filter.")
    else:
        preview_cols = [
            "Date & Time",
            "Caller",
            "Contacted?",
            "Outcome",
            "Main Objection",
            "Problems encountered",
        ]
        preview_cols = [c for c in preview_cols if c in df_f.columns]
        table = df_f[preview_cols].sort_values("Date & Time", ascending=False)
        st.dataframe(table, use_container_width=True, hide_index=True)

    # ─── Qualitative notes (only shown when present) ───
    QUAL_COLS = [
        "What worked",
        "What did not work",
        "Change for next block",
        "Other problem details",
        "Other objection details",
        "Other response details",
    ]

    def _norm(s):
        return str(s).strip().lower()

    col_map = {_norm(c): c for c in df_f.columns}
    present_qual = []
    if not df_f.empty:
        for want in QUAL_COLS:
            actual = col_map.get(_norm(want))
            if actual is None:
                continue
            series = df_f[actual].fillna("").astype(str)
            if (series.str.strip() != "").any():
                present_qual.append(actual)

    if present_qual:
        st.divider()
        st.subheader(f"Qualitative notes — {day_display}")
        st.caption(
            f"Only entries that actually have notes are shown. "
            f"Filtered by caller **{caller_filter}** and day **{day_display}**."
        )

        notes_cols = ["Date & Time", "Caller", "Outcome"] + present_qual
        notes_cols = [c for c in notes_cols if c in df_f.columns]
        notes_df = df_f[notes_cols].copy()

        mask = pd.Series(False, index=notes_df.index)
        for c in present_qual:
            mask = mask | (notes_df[c].fillna("").astype(str).str.strip() != "")
        notes_df = notes_df[mask].sort_values("Date & Time", ascending=False)

        col_config = {
            c: st.column_config.TextColumn(c, width="medium") for c in present_qual
        }
        st.dataframe(
            notes_df,
            use_container_width=True,
            hide_index=True,
            column_config=col_config,
        )

        # ─── Outcome breakdown (diagnostic) ────────────
    if not df_f.empty and "Outcome" in df_f.columns:
        outcome_counts = (
            df_f["Outcome"]
            .fillna("")
            .astype(str)
            .str.strip()
            .value_counts()
            .to_dict()
        )
        st.caption(
            "Outcomes in current view: "
            + " · ".join(f"**{k or '(blank)'}**: {v}" for k, v in outcome_counts.items())
        )
    else:
        st.caption("Outcomes in current view: *(no rows match the current filter)*")
        
    st.divider()

    # ─── Charts ─────────────────────────────────────
    col_a, col_b = st.columns(2)

    with col_a:
        if df_f.empty:
            st.info("No problems logged yet for this filter.")
        else:
            exploded = (
                df_f["Problems encountered"]
                .fillna("")
                .astype(str)
                .str.split("; ")
                .explode()
            )
            exploded = exploded.astype(str).str.strip()
            exploded = exploded[exploded != ""]
            if exploded.empty:
                st.info("No problems logged yet for this filter.")
            else:
                st.plotly_chart(
                    _bar_from_counts(
                        exploded.value_counts(), f"Problems — {day_display}"
                    ),
                    use_container_width=True,
                )

    with col_b:
        if df_f.empty:
            st.info("No objections logged yet for this filter.")
        else:
            obj = df_f["Main Objection"].fillna("").astype(str).str.strip()
            obj = obj[obj != ""]
            if obj.empty:
                st.info("No objections logged yet for this filter.")
            else:
                st.plotly_chart(
                    _bar_from_counts(
                        obj.value_counts(), f"Objections — {day_display}"
                    ),
                    use_container_width=True,
                )
