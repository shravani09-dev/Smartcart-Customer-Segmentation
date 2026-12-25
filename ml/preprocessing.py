
import pandas as pd
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def load_data(file_path):
    """
    Load customer dataset from CSV.
    """
    return pd.read_csv(file_path)


def clean_data(data, income_median=None):
    """
    Handle missing values and convert date columns.

    During training, calculate the median.
    During prediction, reuse the training median.
    """
    data = data.copy()

    if income_median is None:
        income_median = data["Income"].median()

    data["Income"] = data["Income"].fillna(income_median)

    data["Dt_Customer"] = pd.to_datetime(
        data["Dt_Customer"],
        dayfirst=True
    )

    return data


def feature_engineering(data, reference_date=None, reference_year=2026):
    """
    Create new customer features.

    reference_date and reference_year should remain
    consistent between training and prediction.
    """
    data = data.copy()

    if reference_date is None:
        reference_date = data["Dt_Customer"].max()

    reference_date = pd.Timestamp(reference_date)

    # Calculate customer age
    data["Age"] = reference_year - data["Year_Birth"]

    # Calculate customer tenure
    data["Customer_Tenure"] = (
        reference_date - data["Dt_Customer"]
    ).dt.days

    # Calculate total spending
    spending_columns = [
        "MntWines",
        "MntFruits",
        "MntMeatProducts",
        "MntFishProducts",
        "MntSweetProducts",
        "MntGoldProds"
    ]

    data["Total_Spending"] = data[spending_columns].sum(axis=1)

    # Calculate total children
    data["Total_Children"] = (
        data["Kidhome"] + data["Teenhome"]
    )

    return data


def prepare_features(data, encoder=None, remove_outliers=True):
    """
    Group categorical features, remove unnecessary columns,
    optionally remove training outliers, and apply encoding.

    If an encoder is supplied, reuse it instead of fitting
    a new encoder.
    """
    data = data.copy()

    # Group marital status
    data["Living_with"] = data["Marital_Status"].replace({
        "Single": "Alone",
        "Divorced": "Alone",
        "Widow": "Alone",
        "Alone": "Alone",
        "YOLO": "Alone",
        "Absurd": "Alone",
        "Married": "Partner",
        "Together": "Partner"
    })

    # Group education
    data["Education"] = data["Education"].replace({
        "Basic": "UnderGraduate",
        "2n Cycle": "UnderGraduate",
        "Graduation": "Graduate",
        "PhD": "PostGraduate",
        "Master": "PostGraduate"
    })

    # Remove unnecessary columns
    columns_to_drop = [
        "ID", "Year_Birth", "Kidhome", "Teenhome",
        "Dt_Customer", "Marital_Status",
        "MntWines", "MntFruits", "MntMeatProducts",
        "MntFishProducts", "MntSweetProducts", "MntGoldProds"
    ]

    data = data.drop(columns=columns_to_drop)

    # Remove outliers during training only
    if remove_outliers:
        data = data[
            (data["Income"] <= 600000) &
            (data["Age"] <= 90)
        ].copy()

    categorical_columns = ["Education", "Living_with"]

    # Fit encoder during training
    if encoder is None:
        encoder = OneHotEncoder(handle_unknown="ignore")
        encoded_array = encoder.fit_transform(
            data[categorical_columns]
        ).toarray()

    # Reuse fitted encoder during prediction
    else:
        encoded_array = encoder.transform(
            data[categorical_columns]
        ).toarray()

    encoded_df = pd.DataFrame(
        encoded_array,
        columns=encoder.get_feature_names_out(categorical_columns),
        index=data.index
    )

    data = pd.concat(
        [data.drop(columns=categorical_columns), encoded_df],
        axis=1
    )

    return data, encoder


def scale_features(data, scaler=None):
    """
    Standardize features.

    Fit the scaler during training.
    Reuse the fitted scaler during prediction.
    """
    if scaler is None:
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(data)
    else:
        X_scaled = scaler.transform(data)

    X_scaled = pd.DataFrame(
        X_scaled,
        columns=data.columns,
        index=data.index
    )

    return X_scaled, scaler
