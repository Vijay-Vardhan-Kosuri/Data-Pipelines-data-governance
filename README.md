# GovernFlow Data Pipeline

Enterprise data-governance reference implementation for event-driven pipelines.
Ingests customer events through Kafka, validates and classifies records in Python,
processes them with Spark, orchestrates lifecycle stages with Airflow, and
persists governed data in PostgreSQL and a warehouse schema.

## Architecture

```text
Producer → Kafka topic → Spark governed ingestion → PostgreSQL operational store → warehouse analytics schema
                     ↑                              ↑
                 Airflow orchestration ───── governance metadata, quality results, audit events
```

## Technologies

- Python 3.12: validation, classification, producer, and governance services
- SQL/PostgreSQL: metadata registry, audit log, quality results, and warehouse tables
- Kafka: event ingestion and dead-letter routing
- Spark: scalable governed-event transformation
- Airflow: scheduled quality checks and Spark orchestration

## Installation

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate
pip install -r requirements.txt
```

Or with the lockfile:

```bash
pip install -r requirements.lock
```

## Configuration

```bash
cp env.example .env
# edit .env with your local values
```

## Build

```bash
docker compose build
python -m compileall app airflow spark
```

## Run

```bash
docker compose up --build
```

- Airflow UI: http://localhost:8080 (user `airflow` / password `airflow`)
- Trigger DAG `governed_customer_events`
- Inspect `governance.quality_result` in PostgreSQL

## Tests

```bash
python -m unittest discover -s tests -v
```

## Project layout

```text
app/           # governance services, catalog, quality rules, lineage, producers
airflow/dags/  # orchestration DAGs
spark/jobs/    # Spark ingestion jobs
sql/           # schema and warehouse DDL
tests/         # unit tests
```

## Governance controls

- Schema and required-field validation
- PII field tagging and tokenization
- Consent enforcement
- Quality scoring and policy evaluation
- Lineage tracking and catalog registration
