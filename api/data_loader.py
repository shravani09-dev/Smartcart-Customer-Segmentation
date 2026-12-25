import pandas as pd
from pathlib import Path

DATA_DIR = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "processed"
)


def load_customer_segments():
    return pd.read_csv(DATA_DIR / "customer_segments.csv")


def load_cluster_profiles():
    return pd.read_csv(DATA_DIR / "cluster_profiles.csv")


def load_response_rates():
    return pd.read_csv(DATA_DIR / "cluster_response_rates.csv")


def load_complaint_rates():
    return pd.read_csv(DATA_DIR / "cluster_complaint_rates.csv")


if __name__ == "__main__":
    customers = load_customer_segments()
    profiles = load_cluster_profiles()

    print("CUSTOMERS:")
    print(customers.head())

    print("\nCLUSTER PROFILES:")
    print(profiles)