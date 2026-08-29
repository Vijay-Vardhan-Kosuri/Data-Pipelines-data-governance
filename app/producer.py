"""CLI producer for governed customer events."""
from __future__ import annotations

import json
import os
from uuid import uuid4

from confluent_kafka import Producer

from app.governance import govern


def publish_sample_event() -> None:
    event = govern({"event_id": str(uuid4()), "event_type": "customer.updated", "occurred_at": "2026-08-29T08:30:00Z", "customer_id": "cust_1024", "consent": True, "email": "customer@example.com"}, actor="sample-producer")
    producer = Producer({"bootstrap.servers": os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")})
    producer.produce("customer-events-governed", key=event["customer_id"], value=json.dumps(event))
    producer.flush(10)


if __name__ == "__main__":
    publish_sample_event()
