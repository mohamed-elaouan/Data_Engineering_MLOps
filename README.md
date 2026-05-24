# Titanic Survival Prediction MLOps Pipeline

An end-to-end MLOps tutorial project for predicting Titanic passenger survival. The
project covers data ingestion, feature engineering, feature storage, model training,
Flask inference, drift checks, and basic production monitoring.

## Architecture

```text
GCS / Airflow DAG
      |
      v
PostgreSQL table: public.titanic
      |
      v
Data ingestion -> artifacts/raw/*.csv
      |
      v
Preprocessing + feature engineering
      |
      v
Redis feature store
      |
      v
Random Forest training -> artifacts/models/random_forest_model.pkl
      |
      v
Flask prediction app -> Prometheus metrics -> Grafana dashboard
```

Core components:

- `dags/extract_data_from_gcp.py` loads the Titanic CSV from GCS into PostgreSQL.
- `pipeline/training_pipeline.py` runs ingestion, preprocessing, Redis feature storage, and model training.
- `application.py` serves the prediction UI and exposes Prometheus metrics.
- `docker-compose.yml` starts Prometheus and Grafana for local monitoring.

## Repository Structure

```text
.
+-- application.py              # Flask prediction app and Prometheus metrics endpoint
+-- config/                     # Local database and artifact path configuration
+-- dags/                       # Airflow DAGs for data orchestration
+-- docker-compose.yml          # Prometheus + Grafana services
+-- prometheus.yml              # Prometheus scrape config for the Flask app
+-- pipeline/                   # Training pipeline entrypoint
+-- src/                        # Ingestion, processing, feature store, training utilities
+-- templates/                  # Flask HTML templates
+-- artifacts/                  # Raw data and trained model artifacts
+-- dependencies.txt            # Python dependencies for the ML app
+-- requirements.txt            # Astro/Airflow provider dependencies
```

## Prerequisites

- Python 3.10+ recommended
- Docker and Docker Compose
- Redis running locally on port `6379`
- PostgreSQL available on port `5432`
- Astronomer CLI if running the Airflow project locally
- GCP credentials and an Airflow Google connection if using the GCS ingestion DAG

## Setup

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install the project package and dependencies:

```bash
pip install -e .
```

If dependency resolution fails because of local Python or wheel compatibility, install
from `dependencies.txt` directly:

```bash
pip install -r dependencies.txt
```

For some environments, pinning NumPy below version 2 can help avoid binary
compatibility issues:

```bash
pip install "numpy>=1.26.4,<2.0" --only-binary=:all:
pip install pandas setuptools psycopg2-binary scikit-learn imbalanced-learn redis flask alibi-detect prometheus_client --only-binary=:all:
```

## Local Services

Start Redis for the feature store:

```bash
docker run -d --name redis-container -p 6379:6379 redis
```

Start Prometheus and Grafana:

```bash
docker compose up -d
```

Service URLs:

| Service | URL | Notes |
| --- | --- | --- |
| Flask app | <http://localhost:5000> | Prediction UI |
| Flask metrics | <http://localhost:5000/metrics> | Prometheus scrape endpoint |
| Redis | `localhost:6379` | Feature store |
| PostgreSQL | `localhost:5432` | Source database |
| Prometheus | <http://localhost:9090> | Metrics collection |
| Grafana | <http://localhost:3000> | Default password is configured as `admin` |
| Airflow | <http://localhost:8080> | Created by `astro dev start` |

## Training Pipeline

The training pipeline expects PostgreSQL to contain a `public.titanic` table and
Redis to be running.

Database settings are currently defined in `config/database_config.py`:

```python
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "user": "postgres",
    "password": "postgres",
    "dbname": "postgres",
}
```

Run the pipeline:

```bash
python pipeline/training_pipeline.py
```

This runs:

1. Data ingestion from PostgreSQL into `artifacts/raw/titanic_train.csv` and `artifacts/raw/titanic_test.csv`.
2. Feature engineering and imbalance handling.
3. Feature storage in Redis.
4. Random Forest training and model export to `artifacts/models/random_forest_model.pkl`.

## Flask Inference App

The Flask app loads the trained model from:

```text
artifacts/models/random_forest_model.pkl
```

Start the app:

```bash
python application.py
```

Routes:

| Route | Method | Purpose |
| --- | --- | --- |
| `/` | `GET` | Render the prediction form |
| `/predict` | `POST` | Run survival prediction |
| `/metrics` | `GET` | Expose Prometheus metrics |

The app tracks:

- `prediction_count`: number of prediction requests.
- `drift_count`: number of detected data drift events.

## Monitoring

Prometheus reads `prometheus.yml`, which currently scrapes the Flask app at:

```yaml
targets: ["host.docker.internal:5000"]
```

This target is useful when Prometheus runs in Docker and the Flask app runs on the
host machine. If the Flask app also runs in Docker, update the target to the
correct container or service name.

Grafana runs on <http://localhost:3000>. The local admin password is set in
`docker-compose.yml`:

```yaml
GF_SECURITY_ADMIN_PASSWORD: "admin"
```

## Airflow / Astro

This repository also contains an Astro project for Airflow orchestration.

Install the Astronomer CLI, then start Airflow locally:

```bash
astro dev start
```

The DAG `extract_titanic_data`:

1. Lists objects in the configured GCS bucket.
2. Downloads `Titanic-Dataset.csv` to `/tmp/Titanic-Dataset.csv`.
3. Loads the CSV into PostgreSQL as `public.titanic`.

Airflow dependencies live in `requirements.txt`:

```text
apache-airflow-providers-google
apache-airflow-providers-postgres
```

Configure Airflow connections locally through `airflow_settings.yaml` or the
Airflow UI. GCP credentials should be mounted or configured locally and must not
be committed to Git.

## Configuration Notes

- PostgreSQL connection values are currently hardcoded in `config/database_config.py`.
- Artifact paths are currently defined in `config/paths_config.py`.
- Redis defaults to `localhost:6379` in `src/feature_store.py`.
- Prometheus expects the Flask app to be reachable at `host.docker.internal:5000`.
- The model file must exist before starting `application.py`.

## Known Notes / TODO

- Keep secrets out of Git. GCP service account JSON files, `.env` files, and local
  Airflow settings should remain local-only.
- Move hardcoded runtime configuration to environment variables before treating
  this as a production-like service.
- Check `application.py` before launching the app; the current file appears to
  contain a stray trailing `j`.
- Pin dependency versions for reproducible installs.
- Consider replacing lightweight drift checks with a full model monitoring stack
  such as Evidently, NannyML, Deepchecks, Arize, or WhyLabs as the project grows.

## Quick Command Reference

```bash
# Install app dependencies
pip install -e .

# Start Redis
docker run -d --name redis-container -p 6379:6379 redis

# Train the model
python pipeline/training_pipeline.py

# Start the Flask app
python application.py

# Start Prometheus and Grafana
docker compose up -d

# Start Airflow locally
astro dev start
```
