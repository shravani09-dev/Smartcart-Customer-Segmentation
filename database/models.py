
from sqlalchemy import (
    Column,
    Integer,
    BigInteger,
    Float,
    String,
    Date,
    DateTime,
    ForeignKey,
    func,
    JSON
)

from database.connection import Base


class CustomerDB(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, unique=True, index=True)

    year_birth = Column(Integer)
    education = Column(String)
    marital_status = Column(String)
    income = Column(Float)

    kidhome = Column(Integer)
    teenhome = Column(Integer)
    dt_customer = Column(Date)
    recency = Column(Integer)

    mnt_wines = Column(Integer)
    mnt_fruits = Column(Integer)
    mnt_meat_products = Column(Integer)
    mnt_fish_products = Column(Integer)
    mnt_sweet_products = Column(Integer)
    mnt_gold_prods = Column(Integer)

    num_deals_purchases = Column(Integer)
    num_web_purchases = Column(Integer)
    num_catalog_purchases = Column(Integer)
    num_store_purchases = Column(Integer)
    num_web_visits_month = Column(Integer)

    complain = Column(Integer)
    response = Column(Integer)

    predicted_cluster = Column(Integer)


class SegmentationResultDB(Base):
    __tablename__ = "segmentation_results"

    id = Column(Integer, primary_key=True, index=True)
    total_customers = Column(Integer)
    total_segments = Column(Integer)
    created_at = Column(DateTime, server_default=func.now())


class UploadedCustomerDB(Base):
    __tablename__ = "uploaded_customers"

    id = Column(Integer, primary_key=True, index=True)
    upload_id = Column(BigInteger, index=True)
    customer_id = Column(Integer, nullable=True)
    predicted_cluster = Column(Integer)
    customer_data = Column(JSON)
    created_at = Column(DateTime, server_default=func.now())