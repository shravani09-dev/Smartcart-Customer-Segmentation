
import joblib
import pandas as pd
from pathlib import Path

from ml.preprocessing import (
    clean_data,
    feature_engineering,
    prepare_features
)


# 1. Load saved model and preprocessing artifacts

def load_model_artifacts():

    model_path = (
        Path(__file__).resolve().parent.parent
        / "models"
        / "smartcart_model.pkl"
    )

    artifacts = joblib.load(model_path)

    return artifacts


# 2. Predict customer segment

def predict_customer(customer_data, artifacts=None):
    if artifacts is None:
        artifacts = load_model_artifacts()

    # Convert dictionary input into DataFrame
    if isinstance(customer_data, dict):
        customer_data = pd.DataFrame([customer_data])
    else:
        customer_data = customer_data.copy()

    # Clean customer data using training median
    customer_data = clean_data(
        customer_data,
        income_median=artifacts["income_median"]
    )

    # Perform feature engineering using training references
    customer_data = feature_engineering(
        customer_data,
        reference_date=artifacts["reference_date"],
        reference_year=artifacts["reference_year"]
    )

    # Encode categorical features using saved encoder
    processed_data, _ = prepare_features(
        customer_data,
        encoder=artifacts["encoder"],
        remove_outliers=False
    )

    # Exclude features not used for clustering
    clustering_data = processed_data.drop(
        columns=["Complain", "Response"],
        errors="ignore"
    )

    # Get the exact feature columns used during training
    feature_columns = artifacts["feature_columns"]

    # Identify missing features
    missing_columns = [
        col for col in feature_columns
        if col not in clustering_data.columns
    ]

    # Only missing one-hot encoded columns can safely be filled with zero
    encoded_columns = set(
        artifacts["encoder"].get_feature_names_out()
    )

    invalid_missing = [
        col for col in missing_columns
        if col not in encoded_columns
    ]

    if invalid_missing:
        raise ValueError(
            f"Missing required customer features: {invalid_missing}"
        )

    # Arrange columns in the exact training order
    clustering_data = clustering_data.reindex(
        columns=feature_columns,
        fill_value=0
    )

    # Scale using the saved scaler
    X_scaled = pd.DataFrame(
    artifacts["scaler"].transform(clustering_data),
    columns=feature_columns,
    index=clustering_data.index
)

    # Predict using the saved K-Means model
    predicted_clusters = artifacts["kmeans_model"].predict(
        X_scaled
    )

    return predicted_clusters


# 3. Test prediction with an existing customer

if __name__ == "__main__":

    from ml.preprocessing import load_data

    # Load original dataset
    data = load_data("data/smartcart_customers.csv")

    # Select 10 customers
    test_customers = data.iloc[:10].copy()

    # Get predictions through our prediction pipeline
    predictions = predict_customer(test_customers)

    # Load saved artifacts
    artifacts = load_model_artifacts()

    # Recreate the original training preprocessing
    training_data = clean_data(
        data,
        income_median=artifacts["income_median"]
    )

    training_data = feature_engineering(
        training_data,
        reference_date=artifacts["reference_date"],
        reference_year=artifacts["reference_year"]
    )

    processed_data, _ = prepare_features(
        training_data,
        encoder=artifacts["encoder"],
        remove_outliers=True
    )

    clustering_data = processed_data.drop(
        columns=["Complain", "Response"]
    )

    clustering_data = clustering_data.reindex(
        columns=artifacts["feature_columns"]
    )

    X_scaled = pd.DataFrame(
        artifacts["scaler"].transform(clustering_data),
        columns=artifacts["feature_columns"],
        index=clustering_data.index
    )

    # Get model assignments on original training customers
    training_assignments = pd.Series(
        artifacts["kmeans_model"].predict(X_scaled),
        index=X_scaled.index
    )

    # Compare predictions for customers retained in training data
    valid_indices = test_customers.index.intersection(
        training_assignments.index
    )

    results = pd.DataFrame({
        "Customer_ID": test_customers.loc[valid_indices, "ID"],
        "Predicted_Cluster": predictions[
            [list(test_customers.index).index(i) for i in valid_indices]
        ],
        "Training_Cluster": training_assignments.loc[valid_indices]
    })

    results["Match"] = (
        results["Predicted_Cluster"] == results["Training_Cluster"]
    )

    print("\nPREDICTION CONSISTENCY CHECK")
    print(results.to_string(index=False))

    print(
        "\nAll predictions match:",
        results["Match"].all()
    )
