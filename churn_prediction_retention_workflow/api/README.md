# Customer Churn Prediction API

## 1. Project Overview

The Customer Churn Prediction API provides endpoints for model training, customer churn scoring, campaign creation, and campaign uplift evaluation.

The API is built using Flask and uses MySQL with SQLAlchemy for database operations. Flask-Migrate and Alembic manage database schema migrations.

## 2. Technologies Used

- Python
- Flask
- Flask-Migrate
- Flask-SQLAlchemy
- SQLAlchemy
- MySQL
- PyMySQL
- Pandas
- Scikit-learn
- Python-dotenv

## 3. Project Setup

Clone the repository and navigate to the project directory.

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Ensure that MySQL is installed and the project database exists.

## 4. Environment Configuration

Create a `.env` file in the project root directory.

Configure the following environment variables:

```env
DATABASE_URL=mysql+pymysql://USERNAME:URL_ENCODED_PASSWORD@localhost:3306/DATABASE_NAME
SECRET_KEY=YOUR_SECRET_KEY
```

Replace the example values with your own database credentials and a securely generated secret key.

Keep the `.env` file private. It must not be committed to Git.

## 5. Database Migrations

This project uses Flask-Migrate to manage database schema changes.

Initialize migrations (only once when setting up a new project):

```bash
python -m flask --app api.app db init
```

Generate a migration after changing database models:

```bash
python -m flask --app api.app db migrate -m "Describe schema changes"
```

Apply migrations:

```bash
python -m flask --app api.app db upgrade
```

Check the current migration:

```bash
python -m flask --app api.app db current
```

Check whether model changes require a migration:

```bash
python -m flask --app api.app db check
```

**Existing database:** The initial migration has already been recorded for the existing database using `db stamp head`. Do not stamp it again unnecessarily. For a new empty database, use `db upgrade` to create the tables.

## 6. Running the API

From the project root directory, start the Flask development server:

```bash
python -m flask --app api.app run
```

The API will be available at:

`http://127.0.0.1:5000`

## 7. API Endpoints

### 7.1 Home

- Method: GET
- Endpoint: `/`
- Description: Checks whether the API is running.

### 7.2 Health Check

- Method: GET
- Endpoint: `/api/v1/health`
- Description: Returns the API health status.

### 7.3 Create Training Run

- Method: POST
- Endpoint: `/api/v1/training-runs`
- Description: Starts an asynchronous model training run.

Example request:

```json
{
  "train_end": "2026-06-30",
  "valid_months": 2,
  "test_months": 2
}
```

Successful response: HTTP 202.

### 7.4 Latest Model Metrics

- Method: GET
- Endpoint: `/api/v1/models/latest/metrics`
- Description: Retrieves the latest model performance metrics.

### 7.5 Get Customer Churn Score

- Method: GET
- Endpoint: `/api/v1/customers/<customer_id>/score`
- Description: Retrieves the churn probability and prediction reasons for a customer.

### 7.6 Create Campaign

- Method: POST
- Endpoint: `/api/v1/campaigns`
- Description: Creates treatment and control groups for a retention campaign.

Example request:

```json
{
    "campaign_id": "CAMPAIGN_DEMO_03",
    "entered_at": "2026-12-22",
    "control_pct": 20,
    "min_probability": 0.15,
    "bands": ["Gold", "Platinum"],
    "seed": 42
}
```

Successful response: HTTP 201.

### 7.7 Get Campaign Uplift

- Method: GET
- Endpoint: `/api/v1/campaigns/<campaign_id>/uplift`
- Description: Evaluates campaign retention uplift and value saved.

## 8. HTTP Status Codes

| Status Code | Description |
|---|---|
| 200 | Request successful |
| 201 | Resource created |
| 202 | Training request accepted |
| 400 | Invalid request |
| 404 | Resource not found |
| 409 | Conflict |
| 422 | Validation error |
| 500 | Internal server error |

## 9. Postman Collection

The Postman collection is available at:

`postman/Customer_Churn_API.postman_collection.json`

Import this JSON file into Postman to access the API requests.

The collection includes requests for the home endpoint, health check, training runs, model metrics, customer scores, campaign creation, and campaign uplift.

Set the collection variables before testing the requests.

## 10. Database Tables

The application uses the following database tables:

- `snapshot_feature` – Stores customer snapshot features.
- `score` – Stores customer churn prediction scores.
- `journey_assignment` – Stores treatment and control campaign assignments.
- `model_registry` – Stores model versions and performance metrics.

## 11. Security Notes

- Database credentials must be stored in `.env`.
- The Flask secret key must remain private.
- Do not commit `.env` or expose database credentials.
- Use secure configuration values outside development environments.