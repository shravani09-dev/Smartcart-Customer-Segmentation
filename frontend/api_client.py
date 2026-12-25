import requests
import os

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
)


def get_customers(cluster=None, limit=10, skip=0):
    params = {
        "limit": limit,
        "skip": skip
    }

    if cluster is not None:
        params["cluster"] = cluster

    response = requests.get(
        f"{API_URL}/customers",
        params=params
    )

    response.raise_for_status()
    return response.json()


def get_segments():
    response = requests.get(f"{API_URL}/segments")
    response.raise_for_status()
    return response.json()


def get_recommendations(cluster_id):
    response = requests.get(
        f"{API_URL}/recommendations/{cluster_id}"
    )

    response.raise_for_status()
    return response.json()


def predict_customer(customer_data):
    response = requests.post(
        f"{API_URL}/predict",
        json=customer_data
    )

    response.raise_for_status()
    return response.json()


def predict_batch(customers):
    response = requests.post(
        f"{API_URL}/predict/batch",
        json=customers
    )

    response.raise_for_status()
    return response.json()

def segment_uploaded_customers(customers):
    response = requests.post(
        f"{API_URL}/segment-upload",
        json=customers
    )
    response.raise_for_status()
    return response.json()

def get_uploaded_customers(upload_id):
    response = requests.get(
        f"{API_URL}/uploads/{upload_id}"
    )
    response.raise_for_status()
    return response.json()