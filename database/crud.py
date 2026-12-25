
from sqlalchemy.orm import Session
from database.models import CustomerDB
from database.models import UploadedCustomerDB

def get_customer(db: Session, customer_id: int):
    return (
        db.query(CustomerDB)
        .filter(CustomerDB.customer_id == customer_id)
        .first()
    )


def get_customers(
    db: Session,
    cluster: int = None,
    limit: int = 10,
    skip: int = 0
):
    query = db.query(CustomerDB)

    if cluster is not None:
        query = query.filter(
            CustomerDB.predicted_cluster == cluster
        )

    total = query.count()

    customers = (
        query.order_by(CustomerDB.customer_id)
        .offset(skip)
        .limit(limit)
        .all()
    )

    return total, customers

def save_uploaded_customers(
    db: Session,
    upload_id: int,
    customers: list
):
    records = []

    for customer in customers:
        record = UploadedCustomerDB(
            upload_id=upload_id,
            customer_id=customer.get("ID"),
            predicted_cluster=customer["Cluster"],
            customer_data=customer
        )

        records.append(record)

    db.add_all(records)
    db.commit()

    return len(records)


def get_uploaded_customers(db: Session, upload_id: int):
    return (
        db.query(UploadedCustomerDB)
        .filter(UploadedCustomerDB.upload_id == upload_id)
        .all()
    )