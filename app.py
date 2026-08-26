"""
Campaign Data Reconciliation Tool
----------------------------------
Compares two campaign performance exports (e.g. an ad network's own report
vs. a measurement/attribution dashboard export) and flags rows where the
numbers diverge by more than an adjustable threshold.

This is a personal learning/portfolio project built to practice:
- pandas for data merging and aggregation (the same logic as SQL JOIN + GROUP BY)
- Streamlit for turning a Python script into a shareable web app
- reasoning about why two data sources covering "the same" campaign can
  legitimately show different numbers (timezone, attribution window,
  click vs. view-through counting, fraud filtering, etc.)

Run locally:
    pip install streamlit pandas altair
    streamlit run app.py

Deploy for free:
    Push this file (+ requirements.txt) to a public GitHub repo, then
    connect the repo at https://share.streamlit.io
"""

import pandas as pd
import streamlit as st
import altair as alt
import io

st.set_page_config(page_title="Campaign Data Reconciliation Tool", layout="wide")

# ---------------------------------------------------------------------------
# Sample data — used when the user hasn't uploaded their own files yet, so
# the app is immediately usable/demoable.
# ---------------------------------------------------------------------------
SAMPLE_NETWORK_CSV = """campaign,date,installs
Summer_Sale,2026-08-01,120
Summer_Sale,2026-08-02,134
Winter_Promo,2026-08-01,58
Winter_Promo,2026-08-02,61
Back_To_School,2026-08-01,210
Back_To_School,2026-08-02,198
"""

SAMPLE_DASHBOARD_CSV = """campaign,date,installs
Summer_Sale,2026-08-01,101
Summer_Sale,2026-08-02,129
Winter_Promo,2026-08-01,57
Winter_Promo,2026-08-02,60
Back_To_School,2026-08-01,142
Back_To_School,2026-08-02,151
"""

# ---------------------------------------------------------------------------
# Sidebar — data input
# ---------------------------------------------------------------------------
st.sidebar.header("1. Load data")
use_sample = st.sidebar.checkbox("Use sample data", value=True)

if use_sample:
    network_df = pd.read_csv(io.StringIO(SAMPLE_NETWORK_CSV))
    dashboard_df = pd.read_csv(io.StringIO(SAMPLE_DASHBOARD_CSV))
else:
    network_file = st.sidebar.file_uploader("Network's own report (CSV)", type="csv")
    dashboard_file = st.sidebar.file_uploader("Measurement dashboard export (CSV)", type="csv")
    if network_file is None or dashboard_file is None:
        st.info("Upload both CSV files in the sidebar, or check 'Use sample data' to try it out.")
        st.caption("Expected columns in each file: campaign, date, installs")
        st.stop()
    network_df = pd.read_csv(network_file)
    dashboard_df = pd.read_csv(dashboard_file)

threshold = st.sidebar.slider("Flag discrepancies above (%)", min_value=1, max_value=50, value=10)

# ---------------------------------------------------------------------------
# Reconciliation logic
# ---------------------------------------------------------------------------
st.title("Campaign Data Reconciliation Tool")
st.caption(
    "Compares two exports of the same campaigns and flags rows where the numbers "
    "diverge more than expected — a first pass before assuming either source is 'wrong'."
)

merged = pd.merge(
    network_df, dashboard_df,
    on=["campaign", "date"],
    how="outer",
    suffixes=("_network", "_dashboard")
).fillna(0)

merged["delta"] = merged["installs_network"] - merged["installs_dashboard"]
merged["pct_diff"] = (
    (merged["delta"].abs() / merged[["installs_network", "installs_dashboard"]].max(axis=1).replace(0, 1)) * 100
).round(1)
merged["flagged"] = merged["pct_diff"] > threshold

# ---------------------------------------------------------------------------
# Display
# ---------------------------------------------------------------------------
col1, col2, col3 = st.columns(3)
col1.metric("Total rows compared", len(merged))
col2.metric("Rows flagged", int(merged["flagged"].sum()))
col3.metric("Threshold", f"{threshold}%")

st.subheader("Comparison table")


def highlight_flagged(row):
    color = "background-color: #4a1f22" if row["flagged"] else ""
    return [color] * len(row)


display_df = merged[["campaign", "date", "installs_network", "installs_dashboard", "delta", "pct_diff", "flagged"]]
st.dataframe(display_df.style.apply(highlight_flagged, axis=1), use_container_width=True)

st.subheader("Discrepancy by campaign")
chart_data = merged.groupby("campaign", as_index=False)["pct_diff"].mean()
chart = alt.Chart(chart_data).mark_bar().encode(
    x=alt.X("campaign", sort="-y"),
    y=alt.Y("pct_diff", title="Avg. % difference"),
    color=alt.condition(
        alt.datum.pct_diff > threshold,
        alt.value("#f05252"),
        alt.value("#5eead4")
    )
).properties(height=320)
st.altair_chart(chart, use_container_width=True)

if merged["flagged"].any():
    st.subheader("Before escalating a flagged row, check")
    st.markdown(
        """
- **Timezone / day boundary** — are both sources reporting on the same day definition?
- **Attribution window** — click-through vs. view-through, and window length, can differ by source.
- **Counting definition** — "install" may be defined slightly differently (raw vs. deduplicated, fraud-filtered vs. raw).
- **Export timing** — was one report pulled before the other finished processing (data still settling)?
        """
    )

st.divider()
st.caption(
    "Personal project — general data-reconciliation logic for comparing two campaign reports. "
    "Not tied to any specific platform or vendor."
)
