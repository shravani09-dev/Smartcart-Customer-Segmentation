# SmartCart – AI-Powered Customer Segmentation and Analytics

SmartCart is an end-to-end machine learning application that segments retail customers based on demographic information, purchasing behaviour, and spending patterns.

It combines unsupervised machine learning, a REST API, PostgreSQL database integration, and an interactive analytics dashboard to help businesses understand customer groups and make data-driven marketing decisions.

## Key Features

- **Customer Data Management:** Upload CSV datasets, validate data, preview records, and retrieve previous uploads.
- **Customer Segmentation:** Apply a trained K-Means clustering model to identify customer groups.
- **Customer Analytics:** Explore customer distributions, spending patterns, and segment profiles.
- **Customer Prediction:** Predict the segment of individual customers or batches of customers.
- **Business Recommendations:** Generate segment-specific marketing suggestions.
- **Database Integration:** Store customer records and uploaded datasets in PostgreSQL.
- **REST API:** Access prediction, segmentation, customer, and recommendation functionality through FastAPI.
- **Docker Support:** Run PostgreSQL, FastAPI, and Streamlit using Docker Compose.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn, K-Means |
| Visualization | Plotly |
| Backend | FastAPI, Uvicorn |
| Frontend | Streamlit |
| Database | PostgreSQL, SQLAlchemy |
| Model Persistence | Joblib |
| Containerization | Docker, Docker Compose |

## Machine Learning Approach

The project uses K-Means clustering to segment customers based on demographic and purchasing features.

### Model Configuration

- **Algorithm:** K-Means
- **Number of clusters:** 4
- **Random state:** 42
- **Initializations:** 50
- **Model selection:** Business interpretability and clustering evaluation

### Model Evaluation

- **Silhouette Score:** Approximately 0.169
- **Stability:** Approximately 0.983 Adjusted Rand Index across repeated initializations on the same dataset.

The stability evaluation measures consistency across repeated initializations on the same dataset; it does not establish stability under changes in the input data.

The silhouette score indicates modest cluster separation. The four-cluster solution was retained because its profiles were useful for business interpretation, rather than because it achieved the highest mathematical separation.

### Customer Segments

| Cluster | Segment Description |
|---|---|
| 0 | Younger Low-Spend Customers |
| 1 | High-Value Customers |
| 2 | Deal-Oriented Customers |
| 3 | Lower-Spend Customers |

These are descriptive labels derived from the observed cluster profiles.

## System Architecture

The application consists of three main services:

1. **Streamlit:** Provides the interactive user interface.
2. **FastAPI:** Handles prediction requests, segmentation, customer retrieval, and recommendations.
3. **PostgreSQL:** Stores customer records and uploaded datasets.

Docker Compose connects these services through an internal network.

## Project Structure

```text
SmartCart/
│
├── api/
│   ├── Dockerfile
│   ├── __init__.py
│   ├── main.py
│   └── data_loader.py
│
├── frontend/
│   ├── Dockerfile
│   ├── app.py
│   ├── api_client.py
│   └── pages/
│       ├── 1_Customer_Analytics.py
│       ├── 2_Predict_Customer.py
│       ├── 3_Business_Recommendation.py
│       └── 4_Data_Management.py
│
├── ml/
│   ├── evaluation.py
│   ├── preprocessing.py
│   ├── train.py
│   ├── predict.py
│   └── recommendations.py
│
├── database/
│   ├── __init__.py
│   ├── connection.py
│   ├── models.py
│   └── crud.py
│
├── models/
│   └── smartcart_model.pkl
│
├── data/
│   ├── smartcart_customers.csv
│   └── processed/
│
├── scripts/
│   └── test_database_connection.py
│
├── Smartcart_Customer_Segmentation.ipynb
├── create_tables.py
├── migrate_customers.py
├── .env.example
├── .gitignore
├── .dockerignore
├── requirements.txt
├── docker-compose.yml
└── README.md
```

## Running the Application with Docker

### Prerequisites

- Docker Desktop
- Docker Compose

### 1. Clone the repository

```bash
git clone https://github.com/shravani09-dev/Smartcart-Customer-Segmentation.git
cd Smartcart-Customer-Segmentation
```

### 2. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a template.

Configure your own database credentials:

```env
POSTGRES_USER=smartcart
POSTGRES_PASSWORD=your_secure_password
POSTGRES_DB=smartcart
DATABASE_URL=postgresql://smartcart:your_secure_password@db:5432/smartcart
```

Use a strong password and never commit your actual `.env` file.

### 3. Create the Docker volume

```bash
docker volume create smartcart_data
```

### 4. Start the application

```bash
docker compose up --build -d
```

### 5. Initialize the database

After starting Docker Compose, initialize the database tables and migrate the original customer records.

```bash
docker compose exec api python create_tables.py
docker compose exec api python migrate_customers.py
```

These commands are intended for initial database setup. The migration script skips existing customer records.

Uploaded datasets are stored automatically through the application.

### 6. Access the application

| Service | URL |
|---|---|
| Streamlit Dashboard | http://localhost:8501 |
| FastAPI | http://localhost:8000 |
| API Documentation | http://localhost:8000/docs |

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API health check |
| GET | `/customers` | Retrieve customers |
| GET | `/customers/{customer_id}` | Retrieve a customer |
| POST | `/predict` | Predict one customer |
| POST | `/predict/batch` | Predict multiple customers |
| POST | `/segment-upload` | Segment and save uploaded customers |
| GET | `/uploads/{upload_id}` | Retrieve an uploaded dataset |
| GET | `/segments` | Retrieve segment profiles |
| GET | `/recommendations/{cluster_id}` | Retrieve business recommendations |

Interactive API documentation is available through FastAPI Swagger UI.

## Future Improvements

- Automated model retraining and model versioning.
- Model performance monitoring and drift detection.
- Authentication and role-based access control.
- Cloud deployment and CI/CD integration.
- Improved segmentation evaluation and business validation.

## Disclaimer

Customer recommendations are heuristic suggestions based on observed segment characteristics. They have not been experimentally validated for marketing effectiveness.

## Author

**Shravani Dhenge**

GitHub: [shravan09-dev](https://github.com/shravani09-dev)

---

*SmartCart demonstrates an end-to-end machine learning workflow, from data processing and unsupervised learning to API development, database integration, and containerized deployment.*