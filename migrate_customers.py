
import pandas as pd
from pathlib import Path

from database.connection import SessionLocal
from database.models import CustomerDB

DATA_PATH = (
    Path(__file__).resolve().parent
    / "data"
    / "processed"
    / "customer_segments.csv"
)

data = pd.read_csv(DATA_PATH)

db = SessionLocal()

try:
    existing_ids = {
        row[0]
        for row in db.query(CustomerDB.customer_id).all()
    }

    records = []

    integer_columns = [
        "Year_Birth", "Kidhome", "Teenhome", "Recency",
        "MntWines", "MntFruits", "MntMeatProducts",
        "MntFishProducts", "MntSweetProducts", "MntGoldProds",
        "NumDealsPurchases", "NumWebPurchases",
        "NumCatalogPurchases", "NumStorePurchases",
        "NumWebVisitsMonth", "Complain", "Response", "Cluster"
    ]

    for _, row in data.iterrows():
        customer_id = int(row["ID"])

        if customer_id in existing_ids:
            continue

        record = CustomerDB(
            customer_id=customer_id,
            year_birth=int(row["Year_Birth"]),
            education=row["Education"],
            marital_status=row["Marital_Status"],
            income=None if pd.isna(row["Income"]) else float(row["Income"]),
            kidhome=int(row["Kidhome"]),
            teenhome=int(row["Teenhome"]),
            dt_customer=pd.to_datetime(
                row["Dt_Customer"], dayfirst=True
            ).date(),
            recency=int(row["Recency"]),
            mnt_wines=int(row["MntWines"]),
            mnt_fruits=int(row["MntFruits"]),
            mnt_meat_products=int(row["MntMeatProducts"]),
            mnt_fish_products=int(row["MntFishProducts"]),
            mnt_sweet_products=int(row["MntSweetProducts"]),
            mnt_gold_prods=int(row["MntGoldProds"]),
            num_deals_purchases=int(row["NumDealsPurchases"]),
            num_web_purchases=int(row["NumWebPurchases"]),
            num_catalog_purchases=int(row["NumCatalogPurchases"]),
            num_store_purchases=int(row["NumStorePurchases"]),
            num_web_visits_month=int(row["NumWebVisitsMonth"]),
            complain=int(row["Complain"]),
            response=int(row["Response"]),
            predicted_cluster=int(row["Cluster"])
        )

        records.append(record)

    db.add_all(records)
    db.commit()

    print("Customer migration completed!")
    print(f"New records inserted: {len(records)}")
    print(f"Total records in CSV: {len(data)}")

except Exception as e:
    db.rollback()
    print("Migration failed:", e)

finally:
    db.close()
