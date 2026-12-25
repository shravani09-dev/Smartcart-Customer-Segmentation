
import streamlit as st
import pandas as pd
import requests
import sys
from pathlib import Path
from api_client import (
    segment_uploaded_customers,
    get_uploaded_customers
)

FRONTEND_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(FRONTEND_DIR))



st.set_page_config(
    page_title="Customer Data Management",
    page_icon="📁",
    layout="wide"
)

st.title("📁 Customer Data Management")
st.caption(
    "Upload, validate and preview customer datasets before using them in SmartCart."
)

st.divider()

# Required dataset columns
REQUIRED_COLUMNS = [
    "Year_Birth", "Education", "Marital_Status", "Income",
    "Kidhome", "Teenhome", "Dt_Customer", "Recency",
    "MntWines", "MntFruits", "MntMeatProducts",
    "MntFishProducts", "MntSweetProducts", "MntGoldProds",
    "NumDealsPurchases", "NumWebPurchases",
    "NumCatalogPurchases", "NumStorePurchases",
    "NumWebVisitsMonth", "Complain", "Response"
]

NUMERIC_COLUMNS = [
    "Year_Birth", "Income", "Kidhome", "Teenhome", "Recency",
    "MntWines", "MntFruits", "MntMeatProducts",
    "MntFishProducts", "MntSweetProducts", "MntGoldProds",
    "NumDealsPurchases", "NumWebPurchases",
    "NumCatalogPurchases", "NumStorePurchases",
    "NumWebVisitsMonth", "Complain", "Response"
]

INTEGER_COLUMNS = [
    col for col in NUMERIC_COLUMNS
    if col != "Income"
]

NON_NEGATIVE_COLUMNS = [
    col for col in NUMERIC_COLUMNS
    if col not in ["Year_Birth"]
]

VALID_EDUCATION = [
    "Basic", "2n Cycle", "Graduation", "Master", "PhD"
]

VALID_MARITAL_STATUS = [
    "Single", "Together", "Married", "Divorced",
    "Widow", "Alone", "YOLO", "Absurd"
]


def validate_dataset(data):

    errors = []
    warnings = []

    data = data.copy()

    # 1. Check empty dataset
    if data.empty:
        errors.append("The uploaded CSV contains no customer records.")
        return errors, warnings

    # 2. Check required columns
    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in data.columns
    ]

    if missing_columns:
        errors.append(
            f"Missing required columns: {missing_columns}"
        )
        return errors, warnings

    # 3. Check duplicate records
    duplicate_count = int(data.duplicated().sum())

    if duplicate_count > 0:
        warnings.append(
            f"{duplicate_count} duplicate rows found."
        )

    # 4. Check duplicate customer IDs
    if "ID" in data.columns:
        if data["ID"].duplicated().any():
            errors.append(
                "Duplicate customer IDs found."
            )

    # 5. Check numeric values
    for column in NUMERIC_COLUMNS:

        original = data[column]
        converted = pd.to_numeric(original, errors="coerce")

        invalid_values = (
            original.notna() & converted.isna()
        )

        if invalid_values.any():
            errors.append(
                f"{column}: contains non-numeric values."
            )
            continue

        if column != "Income" and converted.isna().any():
            errors.append(
                f"{column}: contains missing values."
            )

        if column in NON_NEGATIVE_COLUMNS:
            if (converted.dropna() < 0).any():
                errors.append(
                    f"{column}: contains negative values."
                )

        if column in INTEGER_COLUMNS:
            non_integer = (
                converted.notna()
                & (converted % 1 != 0)
            )

            if non_integer.any():
                errors.append(
                    f"{column}: must contain whole numbers."
                )

    # 6. Check missing Income
    missing_income = int(data["Income"].isna().sum())

    if missing_income > 0:
        warnings.append(
            f"{missing_income} missing Income values found. "
            "The existing ML preprocessing pipeline can impute these."
        )

    # 7. Check categorical values
    for column, valid_values in {
        "Education": VALID_EDUCATION,
        "Marital_Status": VALID_MARITAL_STATUS
    }.items():

        invalid_categories = (
            data[column].notna()
            & ~data[column].isin(valid_values)
        )

        if invalid_categories.any():
            values = data.loc[
                invalid_categories, column
            ].unique().tolist()

            errors.append(
                f"{column}: invalid categories found: {values}"
            )

        if data[column].isna().any():
            errors.append(
                f"{column}: contains missing values."
            )

    # 8. Check enrollment dates
    parsed_dates = pd.to_datetime(
        data["Dt_Customer"],
        dayfirst=True,
        errors="coerce"
    )

    if parsed_dates.isna().any():
        errors.append(
            "Dt_Customer contains missing or invalid dates."
        )

    # 9. Check birth years
    birth_years = pd.to_numeric(
        data["Year_Birth"],
        errors="coerce"
    )

    invalid_birth_years = data[
    (birth_years < 1900) | (birth_years > 2026)
    ]

    if not invalid_birth_years.empty:
        warnings.append(
            f"{len(invalid_birth_years)} unusual birth-year records found."
        )

        st.write("Records with unusual birth years:")
        st.dataframe(
            invalid_birth_years[["ID", "Year_Birth"]],
            use_container_width=True
        )

    # 10. Check binary columns
    for column in ["Complain", "Response"]:

        values = pd.to_numeric(
            data[column], errors="coerce"
        )

        if not values.dropna().isin([0, 1]).all():
            errors.append(
                f"{column}: values must be either 0 or 1."
            )

    return errors, warnings


# Upload section
st.subheader("Upload Customer Dataset")

uploaded_file = st.file_uploader(
    "Choose a CSV file",
    type=["csv"]
)

if uploaded_file is not None:

    try:
        customer_data = pd.read_csv(uploaded_file)

        st.subheader("Dataset Overview")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Records",
            customer_data.shape[0]
        )

        col2.metric(
            "Total Columns",
            customer_data.shape[1]
        )

        col3.metric(
            "Missing Values",
            int(customer_data.isna().sum().sum())
        )

        st.divider()

        st.subheader("Data Preview")

        st.dataframe(
            customer_data.head(10),
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("Dataset Validation")

        errors, warnings = validate_dataset(customer_data)

        if errors:
            st.error(
                f"Validation failed: {len(errors)} issue(s) found."
            )

            for error in errors:
                st.write(f"❌ {error}")

        else:
            st.success(
                "All required validation checks passed!"
            )

        if warnings:
            st.warning(
                f"{len(warnings)} warning(s) found."
            )

            for warning in warnings:
                st.write(f"⚠️ {warning}")

        if not errors:

            st.divider()

            st.subheader("Column Information")

            column_info = pd.DataFrame({
                "Column": customer_data.columns,
                "Data Type": customer_data.dtypes.astype(str).values,
                "Missing Values": customer_data.isna().sum().values
            })

            st.dataframe(
                column_info,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "Download Uploaded Dataset",
                data=customer_data.to_csv(index=False).encode("utf-8"),
                file_name="validated_customer_data.csv",
                mime="text/csv"
            )

            st.divider()

            st.subheader("Run Customer Segmentation")

            st.write(
                "Use the trained SmartCart model to assign "
                "customer segments to this uploaded dataset."
            )

            if st.button("Run Customer Segmentation"):

                try:
                    with st.spinner("Processing customer dataset..."):

                        prediction_data = customer_data[
                            ["ID"] + REQUIRED_COLUMNS
                            if "ID" in customer_data.columns
                            else REQUIRED_COLUMNS
                        ].copy()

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

                        result = segment_uploaded_customers(customers)

                    st.success("Customer segmentation completed!")

                    # Store the latest upload ID
                    st.session_state["last_upload_id"] = str(result["upload_id"])

                    st.subheader("Database Storage")

                    col1, col2 = st.columns(2)

                    col1.metric(
                        "Records Saved to PostgreSQL",
                        result["saved_records"]
                    )

                    col2.metric(
                        "Upload ID",
                        str(result["upload_id"])
                    )

                    st.info("Save this Upload ID to retrieve this dataset later.")
                    st.code(str(result["upload_id"]))

                    st.metric(
                        "Customers Processed",
                        result["total_customers"]
                    )

                    st.metric(
                        "Segments Found",
                        result["total_segments"]
                    )

                    st.subheader("Customer Predictions")

                    predictions = pd.DataFrame(result["predictions"])

                    st.dataframe(
                        predictions,
                        use_container_width=True,
                        hide_index=True
                    )

                    st.subheader("New Cluster Profiles")

                    profiles = pd.DataFrame(result["cluster_profiles"])

                    st.dataframe(
                        profiles,
                        use_container_width=True,
                        hide_index=True
                    )

                    st.download_button(
                        "Download Segmentation Results",
                        data=predictions.to_csv(index=False).encode("utf-8"),
                        file_name="smartcart_uploaded_segments.csv",
                        mime="text/csv"
                    )

                except requests.exceptions.RequestException as e:
                    st.error(f"Segmentation API error: {e}")

                except Exception as e:
                    st.error(f"Segmentation failed: {e}")

    except Exception as e:
        st.error(f"Unable to read CSV file: {e}")

else:
    st.info("Upload a CSV file to begin dataset validation.")


# ==========================================
# UPLOAD HISTORY
# ==========================================

st.divider()

st.header("📚 Upload History")

st.write(
    "Retrieve previously uploaded customer datasets "
    "from the SmartCart PostgreSQL database."
)

# Use the latest upload ID as the default value
default_upload_id = st.session_state.get(
    "last_upload_id", ""
)

upload_id_input = st.text_input(
    "Enter Upload ID",
    value=default_upload_id,
    placeholder="Enter your upload ID here"
)

if st.button("Retrieve Previous Upload"):

    if not upload_id_input.strip().isdigit():

        st.error("Please enter a valid numeric Upload ID.")

    else:

        try:
            with st.spinner("Retrieving uploaded customers..."):

                history = get_uploaded_customers(
                    int(upload_id_input)
                )

            st.success("Upload retrieved successfully!")

            st.metric(
                "Customers in This Upload",
                history["total_customers"]
            )

            # Convert stored customer data into a DataFrame
            history_rows = []

            for record in history["customers"]:

                row = record["customer_data"].copy()

                row["customer_id"] = record["customer_id"]
                row["predicted_cluster"] = record["predicted_cluster"]
                row["created_at"] = record["created_at"]

                history_rows.append(row)

            history_df = pd.DataFrame(history_rows)

            st.subheader("Retrieved Customer Records")

            st.dataframe(
                history_df,
                use_container_width=True,
                hide_index=True
            )

            # Download retrieved records
            st.download_button(
                "Download Retrieved Dataset",
                data=history_df.to_csv(index=False).encode("utf-8"),
                file_name=f"smartcart_upload_{upload_id_input}.csv",
                mime="text/csv"
            )

        except requests.exceptions.HTTPError as e:

            if e.response is not None and e.response.status_code == 404:
                st.error("No upload found with this ID.")
            else:
                st.error(f"API error: {e}")

        except requests.exceptions.RequestException as e:

            st.error(f"Unable to connect to SmartCart API: {e}")

        except Exception as e:

            st.error(f"Unable to retrieve upload: {e}")
