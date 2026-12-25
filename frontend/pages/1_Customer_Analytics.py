
import streamlit as st
import pandas as pd
import plotly.express as px
import sys
from pathlib import Path

FRONTEND_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(FRONTEND_DIR))

from api_client import get_customers, get_segments

st.set_page_config(
    page_title="Customer Analytics",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Customer Analytics")
st.caption("Explore customer behaviour and segment performance.")

try:
    # Fetch segment information
    segment_data = get_segments()
    segments = pd.DataFrame(segment_data["segments"])

    # Fetch all customers using pagination
    all_customers = []
    limit = 1000
    skip = 0

    while True:
        result = get_customers(limit=limit, skip=skip)
        batch = result["customers"]
        all_customers.extend(batch)

        if len(batch) < limit:
            break

        skip += limit

    customers_df = pd.DataFrame(all_customers)

    # Restore original frontend column names
    customers_df = customers_df.rename(columns={
        "customer_id": "ID",
        "predicted_cluster": "Cluster",
        "year_birth": "Year_Birth",
        "marital_status": "Marital_Status",
        "kidhome": "Kidhome",
        "teenhome": "Teenhome",
        "dt_customer": "Dt_Customer",
        "recency": "Recency",
        "mnt_wines": "MntWines",
        "mnt_fruits": "MntFruits",
        "mnt_meat_products": "MntMeatProducts",
        "mnt_fish_products": "MntFishProducts",
        "mnt_sweet_products": "MntSweetProducts",
        "mnt_gold_prods": "MntGoldProds",
        "num_deals_purchases": "NumDealsPurchases",
        "num_web_purchases": "NumWebPurchases",
        "num_catalog_purchases": "NumCatalogPurchases",
        "num_store_purchases": "NumStorePurchases",
        "num_web_visits_month": "NumWebVisitsMonth",
        "complain": "Complain",
        "response": "Response"
    })

    # Recalculate derived fields for dashboard
    customers_df["Age"] = (
        2026 - customers_df["Year_Birth"]
    )

    spending_columns = [
        "MntWines", "MntFruits", "MntMeatProducts",
        "MntFishProducts", "MntSweetProducts", "MntGoldProds"
    ]

    customers_df["Total_Spending"] = (
        customers_df[spending_columns].sum(axis=1)
    )

    # KPI metrics
    total_customers = len(customers_df)
    total_segments = segment_data["total_segments"]
    avg_spending = customers_df["Total_Spending"].mean()

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Customers", total_customers)
    col2.metric("Customer Segments", total_segments)
    col3.metric("Average Spending", f"{avg_spending:,.2f}")

    st.divider()

    # Customer distribution
    st.subheader("Customer Distribution by Segment")

    distribution = (
        customers_df["Cluster"]
        .value_counts()
        .sort_index()
        .reset_index()
    )

    distribution.columns = ["Cluster", "Customers"]

    fig = px.bar(
        distribution,
        x="Cluster",
        y="Customers",
        color="Cluster",
        title="Number of Customers in Each Segment",
        text="Customers"
    )

    st.plotly_chart(fig, use_container_width=True)

    # Segment comparison
    st.subheader("Segment Performance")

    fig = px.scatter(
        segments,
        x="Income",
        y="Total_Spending",
        size="Total_Spending",
        color="Cluster",
        hover_data=["Age", "Response_Rate"],
        title="Income vs Total Spending by Segment"
    )

    st.plotly_chart(fig, use_container_width=True)

    # Customer records
    st.subheader("Customer Records")

    selected_cluster = st.selectbox(
        "Filter by Cluster",
        ["All"] + sorted(customers_df["Cluster"].unique().tolist())
    )

    if selected_cluster != "All":
        filtered_customers = customers_df[
            customers_df["Cluster"] == selected_cluster
        ]
    else:
        filtered_customers = customers_df

    st.dataframe(
        filtered_customers,
        use_container_width=True,
        hide_index=True
    )

except Exception as e:
    st.error(f"Unable to load analytics: {e}")
    st.info("Make sure your FastAPI server is running.")
