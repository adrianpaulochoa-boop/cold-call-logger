# dashboard.py — supervisor analytics
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from storage import load_df

BAR_COLOR = "#D6E4F0"   # pale slate blue — reads well on the navy canvas

def _bar_from_counts(counts: pd.Series, title: str):
    """Horizontal bar chart tuned for the dark theme."""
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

def render():
    st.title("📊 Supervisor Dashboard")

    df = load_df()
    if df.empty:
        st.info("No records yet. Log a call from the **Logger** page.")
        return

    # --- caller filter ---
    callers = sorted([c for c in df["Caller"].dropna().unique().tolist() if c])
    selected = st.selectbox("Filter by caller", ["All"] + callers, index=0)
    if selected != "All":
        df = df[df["Caller"] == selected]

    st.caption(f"{len(df)} record(s) match the current filter.")

    # --- KPI cards ---
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Contacts logged", len(df))
    c2.metric("Contacted = Yes", int((df["Contacted?"] == "Yes").sum()))
    c3.metric("Meetings booked", int((df["Outcome"] == "Meeting booked").sum()))
    c4.metric("Callbacks", int((df["Outcome"] == "Callback").sum()))

    st.divider()

    # --- recent calls table ---
    st.subheader("Recent calls")
    preview_cols = [
        "Date & Time", "Caller", "Contacted?", "Outcome",
        "Main Objection", "Problems encountered",
    ]
    preview_cols = [c for c in preview_cols if c in df.columns]
    table = df[preview_cols].sort_values("Date & Time", ascending=False)
    st.dataframe(table, use_container_width=True, hide_index=True)

    st.divider()

    # --- grouped charts ---
    col_a, col_b = st.columns(2)

    with col_a:
        problems_raw = df["Problems encountered"].fillna("").astype(str)
        exploded = problems_raw.str.split("; ").explode()
        exploded = exploded[exploded != ""]
        if exploded.empty:
            st.info("No problems logged yet for this filter.")
        else:
            st.plotly_chart(
                _bar_from_counts(exploded.value_counts(), "Problems encountered"),
                use_container_width=True,
            )

    with col_b:
        obj = df["Main Objection"].fillna("").astype(str)
        obj = obj[obj != ""]
        if obj.empty:
            st.info("No objections logged yet for this filter.")
        else:
            st.plotly_chart(
                _bar_from_counts(obj.value_counts(), "Main Objection"),
                use_container_width=True,
            )
