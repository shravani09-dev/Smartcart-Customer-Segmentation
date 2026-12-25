import streamlit as st
import pandas as pd
import requests
import sys
from pathlib import Path


# --------------------------------------------------
# Page Configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Business Recommendations",
    page_icon="💡",
    layout="wide"
)


# --------------------------------------------------
# Import API Client
# --------------------------------------------------

FRONTEND_DIR = Path(__file__).resolve().parent.parent

if str(FRONTEND_DIR) not in sys.path:
    sys.path.append(str(FRONTEND_DIR))

from api_client import get_segments, get_recommendations


# --------------------------------------------------
# Page Header
# --------------------------------------------------

st.title("💡 Business Recommendations")

st.caption(
    "Explore customer segments and discover targeted "
    "marketing strategies."
)

st.divider()


# --------------------------------------------------
# Customer Segment Names
# --------------------------------------------------

SEGMENT_NAMES = {
    0: "Younger Low-Spend Customers",
    1: "High-Value Customers",
    2: "Deal-Oriented Customers",
    3: "Lower-Spend Customers"
}


# --------------------------------------------------
# Main Application
# --------------------------------------------------

try:

    # Fetch customer segment statistics
    segment_data = get_segments()

    segments = pd.DataFrame(
        segment_data["segments"]
    )

    if segments.empty:
        st.warning("No customer segment data available.")

    else:

        # ------------------------------------------
        # Customer Segment Overview
        # ------------------------------------------

        st.subheader("Customer Segment Overview")

        columns = st.columns(4)

        for i, (_, segment) in enumerate(
            segments.iterrows()
        ):

            cluster_id = int(segment["Cluster"])

            segment_name = SEGMENT_NAMES.get(
                cluster_id,
                "Unknown Segment"
            )

            with columns[i % 4]:

                with st.container(border=True):

                    st.caption(
                        f"CLUSTER {cluster_id}"
                    )

                    st.markdown(
                        f"**{segment_name}**"
                    )

                    st.divider()

                    st.caption("Average Income")

                    st.markdown(
                        f"**{segment['Income']:,.0f}**"
                    )

                    st.caption("Average Spending")

                    st.markdown(
                        f"**{segment['Total_Spending']:,.0f}**"
                    )

                    st.caption("Campaign Response")

                    st.markdown(
                        f"**{segment['Response_Rate']:.2f}%**"
                    )

        st.divider()


        # ------------------------------------------
        # Marketing Strategies
        # ------------------------------------------

        st.subheader("Explore Marketing Strategies")

        available_clusters = sorted(
            segments["Cluster"].astype(int).tolist()
        )

        selected_cluster = st.selectbox(
            "Select Customer Segment",
            options=available_clusters,
            format_func=lambda x: (
                f"Cluster {x} - "
                f"{SEGMENT_NAMES.get(x, 'Unknown Segment')}"
            )
        )

        # Fetch recommendations
        recommendation_data = get_recommendations(
            selected_cluster
        )

        recommendations = recommendation_data[
            "recommendations"
        ]

        segment_name = recommendations.get(
            "segment_name",
            SEGMENT_NAMES.get(
                selected_cluster,
                "Unknown Segment"
            )
        )

        st.markdown(
            f"### Marketing Strategies for {segment_name}"
        )

        strategies = recommendations.get(
            "strategies",
            []
        )

        if strategies:

            for index, strategy in enumerate(
                strategies,
                start=1
            ):

                st.info(
                    f"**Strategy {index}:** {strategy}"
                )

        else:

            st.warning(
                "No marketing strategies available "
                "for this customer segment."
            )

        st.divider()


        # ------------------------------------------
        # Segment Performance Comparison
        # ------------------------------------------

        st.subheader("Segment Performance Comparison")

        comparison = segments[
            [
                "Cluster",
                "Income",
                "Total_Spending",
                "Response_Rate",
                "Complaint_Rate"
            ]
        ].copy()

        comparison["Segment"] = comparison[
            "Cluster"
        ].apply(
            lambda x: SEGMENT_NAMES.get(
                int(x),
                "Unknown Segment"
            )
        )

        comparison = comparison[
            [
                "Cluster",
                "Segment",
                "Income",
                "Total_Spending",
                "Response_Rate",
                "Complaint_Rate"
            ]
        ]

        comparison = comparison.rename(
            columns={
                "Income": "Average Income",
                "Total_Spending": "Average Spending",
                "Response_Rate": "Campaign Response (%)",
                "Complaint_Rate": "Complaint Rate (%)"
            }
        )

        st.dataframe(
            comparison,
            use_container_width=True,
            hide_index=True
        )


# --------------------------------------------------
# Error Handling
# --------------------------------------------------

except requests.exceptions.RequestException as e:

    st.error(
        "Unable to connect to the SmartCart API."
    )

    if e.response is not None:

        try:
            error_detail = e.response.json().get(
                "detail",
                str(e)
            )

        except ValueError:
            error_detail = str(e)

        st.error(error_detail)

    else:
        st.error(str(e))


except Exception as e:

    st.error(
        "An unexpected error occurred while loading "
        "Business Recommendations."
    )

    st.exception(e)
