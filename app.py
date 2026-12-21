
from pathlib import Path

import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / "outputs"

RISK_PATH = OUTPUT_DIR / "species_risk_report.csv"
TREND_CHART = OUTPUT_DIR / "population_trend_lpd.png"
RISK_CHART = OUTPUT_DIR / "species_risk_chart.png"
PIE_CHART = OUTPUT_DIR / "species_risk_pie_chart.png"


st.set_page_config(
    page_title="Wildlife Conservation Dashboard",
    page_icon="🐘",
    layout="wide"
)


@st.cache_data
def load_risk_data():
    if not RISK_PATH.exists():
        return None

    return pd.read_csv(RISK_PATH)


st.title("🐘 Wildlife Population & Conservation Dashboard")

st.write(
    "An interactive dashboard for analysing historical "
    "wildlife population trends and identifying species "
    "that may require conservation attention."
)

st.divider()

data = load_risk_data()

if data is None:
    st.error(
        "Risk report not found. Please run identify_risk.py first."
    )
    st.stop()


# Dashboard metrics.
total_species = len(data)

high_decline = (data["Risk Flag"] == "High Decline").sum()

moderate_decline = (
    data["Risk Flag"] == "Moderate Decline"
).sum()

increasing = (data["Risk Flag"] == "Increasing").sum()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Species Analysed", total_species)
col2.metric("High Decline", int(high_decline))
col3.metric("Moderate Decline", int(moderate_decline))
col4.metric("Increasing", int(increasing))

st.divider()


# Risk visualization.
st.header("Conservation Risk Analysis")

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("Risk Category Distribution")

    if RISK_CHART.exists():
        st.image(
            str(RISK_CHART),
            use_container_width=True
        )

with chart_col2:
    st.subheader("Risk Percentage Distribution")

    if PIE_CHART.exists():
        st.image(
            str(PIE_CHART),
            use_container_width=True
        )


st.divider()


# Historical population trends.
st.header("Historical Wildlife Population Trends")

if TREND_CHART.exists():
    st.image(
        str(TREND_CHART),
        use_container_width=True
    )
else:
    st.info("Population trend chart not found.")


st.divider()


# Species search.
st.header("Search Wildlife Species")

search = st.text_input(
    "Enter an animal species name"
)

if search:
    filtered_data = data[
        data["Species"].str.contains(
            search,
            case=False,
            na=False
        )
    ]

    st.dataframe(
        filtered_data,
        use_container_width=True,
        hide_index=True
    )

else:
    st.write("Showing the first 20 species.")

    st.dataframe(
        data.head(20),
        use_container_width=True,
        hide_index=True
    )


st.divider()


# Full report.
st.header("Complete Species Risk Report")

st.dataframe(
    data,
    use_container_width=True,
    hide_index=True
)

csv_data = data.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Species Risk Report",
    data=csv_data,
    file_name="species_risk_report.csv",
    mime="text/csv"
)


st.divider()

st.caption(
    "Note: Risk flags represent preliminary population-decline "
    "indicators. They are not official IUCN conservation "
    "classifications or confirmed endangered statuses."
)

st.caption(
    "Dataset source: Living Planet Database. "
    "Use and distribution must follow its data-use policy."
)
