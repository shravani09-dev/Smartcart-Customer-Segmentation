
from fastapi import FastAPI, Request, HTTPException
from pydantic import BaseModel
from typing import Optional
from ml.predict import predict_customer, load_model_artifacts
from contextlib import asynccontextmanager
import pandas as pd
from ml.recommendations import get_cluster_recommendations
from api.data_loader import (
    load_customer_segments,
    load_cluster_profiles,
    load_response_rates,
    load_complaint_rates
)
from sqlalchemy.orm import Session
from fastapi import Depends
from database.connection import get_db
from database.crud import get_customer, get_customers,save_uploaded_customers,get_uploaded_customers
from datetime import datetime



@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load ML artifacts when the application starts
    app.state.artifacts = load_model_artifacts()

    print("SmartCart ML model loaded successfully!")

    yield

    # Application shutdown
    print("SmartCart API is shutting down...")


app = FastAPI(
    title="SmartCart API",
    description="API for SmartCart Customer Segmentation",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
def home():
    return {
        "message": "Welcome to SmartCart API!"
    }


@app.get("/customers/{customer_id}")
def read_customer(
    customer_id: int,
    db: Session = Depends(get_db)
):
    customer = get_customer(db, customer_id)

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return {
        column.name: getattr(customer, column.name)
        for column in customer.__table__.columns
    }


@app.get("/uploads/{upload_id}")
def read_uploaded_customers(
    upload_id: int,
    db: Session = Depends(get_db)
):
    records = get_uploaded_customers(db, upload_id)

    if not records:
        raise HTTPException(
            status_code=404,
            detail="Upload not found"
        )

    return {
        "upload_id": upload_id,
        "total_customers": len(records),
        "customers": [
            {
                "customer_id": record.customer_id,
                "predicted_cluster": record.predicted_cluster,
                "customer_data": record.customer_data,
                "created_at": (
                    record.created_at.isoformat()
                    if record.created_at else None
                )
            }
            for record in records
        ]
    }

@app.get("/customers")
def read_customers(
    cluster: Optional[int] = None,
    limit: int = 10,
    skip: int = 0,
    db: Session = Depends(get_db)
):
    if limit < 1 or limit > 1000 or skip < 0:
        raise HTTPException(
            status_code=400,
            detail="Invalid pagination parameters"
        )

    total, customers = get_customers(
        db,
        cluster=cluster,
        limit=limit,
        skip=skip
    )

    return {
        "total_customers": total,
        "returned_customers": len(customers),
        "customers": [
            {
                column.name: getattr(customer, column.name)
                for column in customer.__table__.columns
            }
            for customer in customers
        ]
    }

@app.get("/segments")
def get_segments():
    profiles = load_cluster_profiles()
    response_rates = load_response_rates()
    complaint_rates = load_complaint_rates()

    profiles = profiles.merge(
        response_rates,
        on="Cluster"
    )

    profiles = profiles.merge(
        complaint_rates,
        on="Cluster"
    )

    return {
        "total_segments": len(profiles),
        "segments": profiles.to_dict(orient="records")
    }
@app.get("/recommendations/{cluster_id}")
def get_recommendations(cluster_id: int):

    try:
        recommendations = get_cluster_recommendations(cluster_id)

        return {
            "cluster_id": cluster_id,
            "recommendations": recommendations
        }

    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )

class Customer(BaseModel):
    ID: Optional[int] = None
    Year_Birth: int
    Education: str
    Marital_Status: str
    Income: Optional[float] = None

    Kidhome: int
    Teenhome: int
    Dt_Customer: str

    Recency: int

    MntWines: int
    MntFruits: int
    MntMeatProducts: int
    MntFishProducts: int
    MntSweetProducts: int
    MntGoldProds: int

    NumDealsPurchases: int
    NumWebPurchases: int
    NumCatalogPurchases: int
    NumStorePurchases: int
    NumWebVisitsMonth: int

    Complain: int
    Response: int


@app.post("/predict")
def predict(customer: Customer, request: Request):

    try:
        customer_data = customer.model_dump()

        prediction = predict_customer(
            customer_data,
            artifacts=request.app.state.artifacts
        )

        return {
            "customer_id": customer.ID,
            "predicted_cluster": int(prediction[0])
        }

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred during prediction."
        )

@app.post("/predict/batch")
def predict_batch(customers: list[Customer], request: Request):

    if not customers:
        raise HTTPException(
            status_code=400,
            detail="Please provide at least one customer."
        )

    try:
        customer_data = pd.DataFrame(
            [customer.model_dump() for customer in customers]
        )

        predictions = predict_customer(
            customer_data,
            artifacts=request.app.state.artifacts
        )

        results = []

        for customer, prediction in zip(customers, predictions):
            results.append({
                "customer_id": customer.ID,
                "predicted_cluster": int(prediction)
            })

        return {
            "total_customers": len(results),
            "predictions": results
        }

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred during batch prediction."
        )


@app.post("/segment-upload")
def segment_uploaded_customers(
    customers: list[Customer],
    request: Request,
    db: Session = Depends(get_db)
):
    if not customers:
        raise HTTPException(
            status_code=400,
            detail="Please upload at least one customer record."
        )

    try:
        # Convert incoming records to a DataFrame
        customer_data = pd.DataFrame([
            customer.model_dump() for customer in customers
        ])

        # Predict clusters using the existing trained model
        predictions = predict_customer(
            customer_data,
            artifacts=request.app.state.artifacts
        )

        # Add predictions to customer records
        customer_data["Cluster"] = predictions

        # Calculate age
        reference_year = request.app.state.artifacts["reference_year"]

        customer_data["Age"] = (
            reference_year - customer_data["Year_Birth"]
        )

        # Calculate total spending
        spending_columns = [
            "MntWines",
            "MntFruits",
            "MntMeatProducts",
            "MntFishProducts",
            "MntSweetProducts",
            "MntGoldProds"
        ]

        customer_data["Total_Spending"] = (
            customer_data[spending_columns].sum(axis=1)
        )

        # Fill missing income for reporting
        customer_data["Income"] = customer_data["Income"].fillna(
            request.app.state.artifacts["income_median"]
        )

        # Generate cluster profiles
        profiles = (
            customer_data.groupby("Cluster")
            .agg(
                Customer_Count=("Cluster", "size"),
                Average_Income=("Income", "mean"),
                Average_Age=("Age", "mean"),
                Average_Spending=("Total_Spending", "mean"),
                Response_Rate=("Response", "mean"),
                Complaint_Rate=("Complain", "mean")
            )
            .reset_index()
        )

        profiles["Response_Rate"] *= 100
        profiles["Complaint_Rate"] *= 100

        # Generate a unique upload ID
        upload_id = int(datetime.now().timestamp() * 1_000_000)

        # Prepare database records
        db_data = customer_data.astype(object).where(
            pd.notna(customer_data), None
        )

        uploaded_records = db_data.to_dict(orient="records")

        # Save uploaded customers in PostgreSQL
        saved_count = save_uploaded_customers(
            db=db,
            upload_id=upload_id,
            customers=uploaded_records
        )

        return {
            "upload_id": upload_id,
            "saved_records": saved_count,
            "total_customers": len(customer_data),
            "total_segments": len(profiles),
            "predictions": [
                {
                    "customer_id": customer.ID,
                    "predicted_cluster": int(cluster)
                }
                for customer, cluster in zip(customers, predictions)
            ],
            "cluster_profiles": profiles.to_dict(
                orient="records"
            )
        }

    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to segment and save the uploaded customer dataset."
        )


@app.post("/customer")
def create_customer(customer: Customer):
    return {
        "message": "Customer data received successfully",
        "customer_data": customer
    }


@app.get("/filter-customers")
def filter_customers(cluster_id: int):
    return {
        "message": "Filtering customers",
        "cluster_id": cluster_id
    }
