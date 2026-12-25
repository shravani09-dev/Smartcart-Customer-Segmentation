
import streamlit as st
import requests
import sys
from pathlib import Path

# Make api_client.py accessible
FRONTEND_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(FRONTEND_DIR))

from api_client import predict_customer, predict_batch

st.set_page_config(
    page_title="Customer Prediction",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Customer Prediction")
st.caption("Predict the customer segment using the trained SmartCart ML model.")

st.divider()

st.subheader("Enter Customer Details")

# Segment names
SEGMENT_NAMES = {
    0: "Younger Low-Spend Customers",
    1: "High-Value Customers",
    2: "Deal-Oriented Customers",
    3: "Lower-Spend Customers"
}

with st.form("customer_prediction_form"):

    st.markdown("### 1. Personal Information")

    col1, col2, col3 = st.columns(3)

    with col1:
        customer_id = st.number_input(
            "Customer ID",
            min_value=0,
            value=10000,
            step=1
        )

    with col2:
        year_birth = st.number_input(
            "Year of Birth",
            min_value=1900,
            max_value=2026,
            value=1980,
            step=1
        )

    with col3:
        income = st.number_input(
            "Annual Income",
            min_value=0.0,
            value=50000.0,
            step=1000.0
        )

    col1, col2 = st.columns(2)

    with col1:
        education = st.selectbox(
            "Education",
            ["Basic", "2n Cycle", "Graduation", "Master", "PhD"]
        )

    with col2:
        marital_status = st.selectbox(
            "Marital Status",
            ["Single", "Together", "Married", "Divorced",
             "Widow", "Alone", "YOLO", "Absurd"]
        )

    st.markdown("### 2. Household Information")

    col1, col2, col3 = st.columns(3)

    with col1:
        kidhome = st.number_input(
            "Children at Home",
            min_value=0,
            value=0,
            step=1
        )

    with col2:
        teenhome = st.number_input(
            "Teenagers at Home",
            min_value=0,
            value=0,
            step=1
        )

    with col3:
        customer_date = st.date_input(
            "Customer Enrollment Date"
        )

    st.markdown("### 3. Purchase Behaviour")

    col1, col2, col3 = st.columns(3)

    with col1:
        recency = st.number_input(
            "Days Since Last Purchase",
            min_value=0,
            value=30,
            step=1
        )

        wines = st.number_input(
            "Wine Spending",
            min_value=0,
            value=100,
            step=10
        )

        fruits = st.number_input(
            "Fruit Spending",
            min_value=0,
            value=20,
            step=10
        )

        meat = st.number_input(
            "Meat Spending",
            min_value=0,
            value=100,
            step=10
        )

    with col2:
        fish = st.number_input(
            "Fish Spending",
            min_value=0,
            value=20,
            step=10
        )

        sweets = st.number_input(
            "Sweet Spending",
            min_value=0,
            value=20,
            step=10
        )

        gold = st.number_input(
            "Gold Product Spending",
            min_value=0,
            value=20,
            step=10
        )

        deals = st.number_input(
            "Deals Purchases",
            min_value=0,
            value=2,
            step=1
        )

    with col3:
        web_purchases = st.number_input(
            "Web Purchases",
            min_value=0,
            value=3,
            step=1
        )

        catalog_purchases = st.number_input(
            "Catalog Purchases",
            min_value=0,
            value=2,
            step=1
        )

        store_purchases = st.number_input(
            "Store Purchases",
            min_value=0,
            value=4,
            step=1
        )

        web_visits = st.number_input(
            "Website Visits per Month",
            min_value=0,
            value=5,
            step=1
        )

    st.markdown("### 4. Customer Feedback")

    col1, col2 = st.columns(2)

    with col1:
        complain = st.selectbox(
            "Has the customer complained?",
            [0, 1],
            format_func=lambda x: "No" if x == 0 else "Yes"
        )

    with col2:
        response = st.selectbox(
            "Responded to previous campaign?",
            [0, 1],
            format_func=lambda x: "No" if x == 0 else "Yes"
        )

    predict_button = st.form_submit_button(
        "🔍 Predict Customer Segment",
        use_container_width=True
    )


if predict_button:

    customer_data = {
        "ID": int(customer_id),
        "Year_Birth": int(year_birth),
        "Education": education,
        "Marital_Status": marital_status,
        "Income": float(income),
        "Kidhome": int(kidhome),
        "Teenhome": int(teenhome),
        "Dt_Customer": customer_date.strftime("%d-%m-%Y"),
        "Recency": int(recency),
        "MntWines": int(wines),
        "MntFruits": int(fruits),
        "MntMeatProducts": int(meat),
        "MntFishProducts": int(fish),
        "MntSweetProducts": int(sweets),
        "MntGoldProds": int(gold),
        "NumDealsPurchases": int(deals),
        "NumWebPurchases": int(web_purchases),
        "NumCatalogPurchases": int(catalog_purchases),
        "NumStorePurchases": int(store_purchases),
        "NumWebVisitsMonth": int(web_visits),
        "Complain": int(complain),
        "Response": int(response)
    }

    try:
        with st.spinner("Predicting customer segment..."):
            result = predict_customer(customer_data)

        cluster = result["predicted_cluster"]
        segment_name = SEGMENT_NAMES.get(
            cluster,
            "Unknown Segment"
        )

        st.divider()
        st.subheader("Prediction Result")

        st.success("Customer segment predicted successfully!")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Predicted Cluster", f"Cluster {cluster}")

        with col2:
            st.metric("Customer ID", result["customer_id"])

        st.info(f"**Segment Name:** {segment_name}")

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
        st.error(f"Prediction failed: {e}")



st.divider()

st.subheader("📁 Batch Customer Prediction")

st.write(
    "Upload a CSV file containing multiple customer records "
    "to predict their segments together."
)

uploaded_file = st.file_uploader(
    "Upload Customer CSV",
    type=["csv"],
    key="batch_customer_upload"
)

if uploaded_file is not None:

    import pandas as pd

    batch_data = pd.read_csv(uploaded_file)

    st.write("### Uploaded Data Preview")
    st.dataframe(batch_data.head(), use_container_width=True)

    required_columns = [
        "Year_Birth", "Education", "Marital_Status", "Income",
        "Kidhome", "Teenhome", "Dt_Customer", "Recency",
        "MntWines", "MntFruits", "MntMeatProducts",
        "MntFishProducts", "MntSweetProducts", "MntGoldProds",
        "NumDealsPurchases", "NumWebPurchases",
        "NumCatalogPurchases", "NumStorePurchases",
        "NumWebVisitsMonth", "Complain", "Response"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in batch_data.columns
    ]

    if missing_columns:
        st.error(f"Missing required columns: {missing_columns}")

    elif batch_data.empty:
        st.warning("The uploaded CSV contains no customer records.")

    else:
        if st.button("Predict All Customer Segments"):

            try:
                with st.spinner("Predicting customer segments..."):

                    # Send only the columns expected by the API
                    prediction_data = batch_data[
                        ["ID"] + required_columns
                        if "ID" in batch_data.columns
                        else required_columns
                    ]

                    # Replace NaN and infinite values with None
                    prediction_data = prediction_data.replace(
                        [float("inf"), float("-inf")],
                        None
                    )

                    prediction_data = prediction_data.astype(object).where(
                        pd.notna(prediction_data),
                        None
                    )

                    customers = prediction_data.to_dict(
                        orient="records"
                    )

                    result = predict_batch(customers)

                predictions = pd.DataFrame(
                    result["predictions"]
                )

                st.success(
                    f"Successfully predicted {result['total_customers']} customers!"
                )

                st.subheader("Batch Prediction Results")

                st.dataframe(
                    predictions,
                    use_container_width=True,
                    hide_index=True
                )

                csv = predictions.to_csv(index=False).encode("utf-8")

                st.download_button(
                    "Download Prediction Results",
                    data=csv,
                    file_name="smartcart_predictions.csv",
                    mime="text/csv"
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
                st.error(f"Batch prediction failed: {e}")
