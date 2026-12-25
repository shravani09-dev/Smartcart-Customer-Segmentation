from database.connection import engine, Base
from database import models

Base.metadata.create_all(bind=engine)

print("SmartCart database tables created successfully!")