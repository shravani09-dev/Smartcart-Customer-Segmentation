
import pandas as pd
from sklearn.cluster import KMeans
import joblib
from pathlib import Path

from ml.preprocessing import (
    load_data,
    clean_data,
    feature_engineering,
    prepare_features,
    scale_features
)


def main():

    # 1. Load dataset
    data = load_data("data/smartcart_customers.csv")

    # 2. Store preprocessing values for future predictions
    income_median = data["Income"].median()

    data = clean_data(
        data,
        income_median=income_median
    )

    reference_date = data["Dt_Customer"].max()
    reference_year = 2026

    data = feature_engineering(
        data,
        reference_date=reference_date,
        reference_year=reference_year
    )

    # 3. Prepare features
    processed_data, encoder = prepare_features(data)

    # 4. Exclude campaign response and complaint features
    clustering_data = processed_data.drop(
        columns=["Complain", "Response"]
    )

    # 5. Scale features
    X_scaled, scaler = scale_features(clustering_data)

    # 6. Train final K-Means model
    kmeans_model = KMeans(
        n_clusters=4,
        random_state=42,
        n_init=50
    )

    labels = kmeans_model.fit_predict(X_scaled)

    # 7. Save model and preprocessing artifacts

    model_dir = Path("models")
    model_dir.mkdir(exist_ok=True)

    artifacts = {
        "kmeans_model": kmeans_model,
        "encoder": encoder,
        "scaler": scaler,
        "income_median": income_median,
        "reference_date": reference_date,
        "reference_year": reference_year,
        "feature_columns": clustering_data.columns.tolist()
    }

    joblib.dump(
        artifacts,
        model_dir / "smartcart_model.pkl"
    )

    print("\nModel and preprocessing artifacts saved successfully!")

    # 7. Add cluster labels
    profile_data = processed_data.copy()
    profile_data["Cluster"] = labels

    # Save training results
    output_dir = Path(__file__).resolve().parent.parent / "data" / "processed"
    output_dir.mkdir(parents=True, exist_ok=True)

    # 1. Customer records with assigned clusters
    customer_segments = data.loc[processed_data.index].copy()
    customer_segments["Cluster"] = labels

    customer_segments.to_csv(
        output_dir / "customer_segments.csv",
        index=False
    )

    # 2. Cluster profiles
    cluster_profiles = profile_data.groupby("Cluster").mean(numeric_only=True)

    cluster_profiles.to_csv(
        output_dir / "cluster_profiles.csv"
    )

    # 3. Campaign response rates
    response_rates = (
        profile_data.groupby("Cluster")["Response"]
        .mean()
        .mul(100)
        .reset_index(name="Response_Rate")
    )

    response_rates.to_csv(
        output_dir / "cluster_response_rates.csv",
        index=False
    )

    # 4. Complaint rates
    complaint_rates = (
        profile_data.groupby("Cluster")["Complain"]
        .mean()
        .mul(100)
        .reset_index(name="Complaint_Rate")
    )

    complaint_rates.to_csv(
        output_dir / "cluster_complaint_rates.csv",
        index=False
    )

    print("\nAll segmentation results saved successfully!")


    # 8. Define profiling features
    profile_features = [
        "Income",
        "Age",
        "Total_Spending",
        "Customer_Tenure",
        "NumWebPurchases",
        "NumStorePurchases",
        "NumCatalogPurchases",
        "NumDealsPurchases"
    ]

    # 9. Cluster sizes
    print("\nFINAL K-MEANS CLUSTER SIZES")
    print(
        profile_data["Cluster"]
        .value_counts()
        .sort_index()
    )

    # 10. Cluster profiles
    print("\nFINAL CLUSTER PROFILES")
    print(
        profile_data.groupby("Cluster")[profile_features]
        .mean()
        .round(2)
    )

    # 11. Campaign response rate
    print("\nCAMPAIGN RESPONSE RATE BY CLUSTER")
    print(
        profile_data.groupby("Cluster")["Response"]
        .mean()
        .mul(100)
        .round(2)
    )

    # 12. Complaint rate
    print("\nCOMPLAINT RATE BY CLUSTER")
    print(
        profile_data.groupby("Cluster")["Complain"]
        .mean()
        .mul(100)
        .round(2)
    )


if __name__ == "__main__":
    main()
