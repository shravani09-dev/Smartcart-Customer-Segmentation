
import streamlit as st
import pandas as pd
import requests
import sys
from pathlib import Path

# Make api_client.py accessible
FRONTEND_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(FRONTEND_DIR))

from api_client import get_segments, get_recommendations

st.set_page_config(
    page_title="Business Recommendations",
    page_icon="💡",
    layout="wide"
)

st.title("💡 Business Recommendations")
st.caption(
    "Explore customer segments and discover targeted marketing strategies."
)

st.divider()

SEGMENT_NAMES = {
    0: "Younger Low-Spend Customers",
    1: "High-Value Customers",
    2: "Deal-Oriented Customers",
    3: "Lower-Spend Customers"
}

try:
    # Fetch segment statistics
    segment_data = get_segments()
    segments = pd.DataFrame(segment_data["segments"])

    st.subheader("Customer Segment Overview")

    # Display segment cards
    columns = st.columns(4)

    for i, (_, segment) in enumerate(segments.iterrows()):

        cluster_id = int(segment["Cluster"])

        with columns[i]:
            st.metric(
                f"Cluster {cluster_id}",
                SEGMENT_NAMES.get(cluster_id, "Unknown Segment")
            )

            st.write(
                f"**Average Income:** {segment['Income']:,.0f}"
            )

            st.write(
                f"**Average Spending:** {segment['Total_Spending']:,.0f}"
            )

            st.write(
                f"**Campaign Response:** {segment['Response_Rate']:.2f}%"
            )

    st.divider()

    st.subheader("Explore Marketing Strategies")

    selected_cluster = st.selectbox(
        "Select Customer Segment",
        options=sorted(segments["Cluster"].astype(int).tolist()),
        format_func=lambda x: (
            f"Cluster {x} - {SEGMENT_NAMES.get(x, 'Unknown Segment')}"
        )
    )

    # Fetch recommendations for selected segment
    recommendation_data = get_recommendations(selected_cluster)
    recommendations = recommendation_data["recommendations"]

    st.subheader(
    recommendations["segment_name"]
    )

    st.markdown("### Recommended Marketing Strategies")

    for index, strategy in enumerate(
        recommendations["strategies"], start=1
    ):
        st.info(f"**Strategy {index}:** {strategy}")

    st.divider()

    st.subheader("Segment Performance Comparison")

    comparison = segments[
        ["Cluster", "Income", "Total_Spending",
         "Response_Rate", "Complaint_Rate"]
    ].copy()

    comparison["Segment"] = comparison["Cluster"].apply(
        lambda x: SEGMENT_NAMES.get(int(x), "Unknown Segment")
    )

    st.dataframe(
        comparison[
            ["Cluster", "Segment", "Income",
             "Total_Spending", "Response_Rate", "Complaint_Rate"]
        ],
        use_container_width=True,
        hide_index=True
    )

except requests.exceptions.RequestException as e:
    st.error("Unable to connect to the SmartCart API.")

    if e.response is not None:
        try:
            st.error(e.response.json().get("detail", str(e)))
        except ValueError:
            st.error(str(e))
    else:
        st.error(str(e))

except Exception as e:
    st.exception(e)