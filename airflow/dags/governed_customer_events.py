from __future__ import annotations

from datetime import datetime
from airflow import DAG
from airflow.decorators import task

from app.governance import validate

with DAG("governed_customer_events", start_date=datetime(2026, 1, 1), schedule="@hourly", catchup=False, tags=["governance", "kafka", "spark"]) as dag:
    @task
    def validate_contract() -> dict[str, object]:
        sample = {"event_id": "00000000-0000-0000-0000-000000000001", "event_type": "customer.updated", "occurred_at": "2026-08-29T00:00:00Z", "customer_id": "contract-check", "consent": True}
        result = validate(sample)
        if not result.accepted:
            raise ValueError(f"Data contract validation failed: {result.issues}")
        return {"quality_score": result.score, "classifications": result.classifications}

    @task
    def submit_spark_ingestion(_: dict[str, object]) -> str:
        return "spark governed ingestion submitted"

    validate_contract() >> submit_spark_ingestion()
