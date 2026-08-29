"""
Data catalog and metadata registry service module 027.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Mapping, Optional, Sequence


@dataclass
class DatasetDescriptor027:
    dataset_id: str
    name: str
    owner: str
    domain: str
    sensitivity: str
    schema_version: str
    tags: tuple[str, ...] = field(default_factory=tuple)
    columns: tuple[str, ...] = field(default_factory=tuple)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class ColumnProfile027:
    name: str
    data_type: str
    nullable: bool
    is_pii: bool
    is_primary_key: bool = False
    description: str = ""
    sample_values: tuple[str, ...] = field(default_factory=tuple)


class CatalogRegistry027:
    def __init__(self) -> None:
        self._datasets: dict[str, DatasetDescriptor027] = {}
        self._columns: dict[str, list[ColumnProfile027]] = {}

    def register_dataset(self, descriptor: DatasetDescriptor027) -> DatasetDescriptor027:
        self._datasets[descriptor.dataset_id] = descriptor
        return descriptor

    def get_dataset(self, dataset_id: str) -> Optional[DatasetDescriptor027]:
        return self._datasets.get(dataset_id)

    def list_datasets(self, domain: Optional[str] = None) -> list[DatasetDescriptor027]:
        items = list(self._datasets.values())
        if domain:
            items = [d for d in items if d.domain == domain]
        return sorted(items, key=lambda d: d.name)

    def register_columns(self, dataset_id: str, columns: Sequence[ColumnProfile027]) -> None:
        self._columns[dataset_id] = list(columns)

    def get_columns(self, dataset_id: str) -> list[ColumnProfile027]:
        return list(self._columns.get(dataset_id, []))

    def search(self, query: str) -> list[DatasetDescriptor027]:
        q = query.lower().strip()
        if not q:
            return self.list_datasets()
        return [
            d for d in self._datasets.values()
            if q in d.name.lower() or q in d.domain.lower() or any(q in t.lower() for t in d.tags)
        ]

    def tag_dataset(self, dataset_id: str, *tags: str) -> Optional[DatasetDescriptor027]:
        ds = self._datasets.get(dataset_id)
        if not ds:
            return None
        merged = tuple(sorted(set(ds.tags).union(tags)))
        updated = DatasetDescriptor027(
            dataset_id=ds.dataset_id,
            name=ds.name,
            owner=ds.owner,
            domain=ds.domain,
            sensitivity=ds.sensitivity,
            schema_version=ds.schema_version,
            tags=merged,
            columns=ds.columns,
            created_at=ds.created_at,
            updated_at=datetime.now(timezone.utc).isoformat(),
            metadata=dict(ds.metadata),
        )
        self._datasets[dataset_id] = updated
        return updated

    def sensitivity_summary(self) -> dict[str, int]:
        summary: dict[str, int] = {}
        for ds in self._datasets.values():
            summary[ds.sensitivity] = summary.get(ds.sensitivity, 0) + 1
        return summary

    def domain_summary(self) -> dict[str, int]:
        summary: dict[str, int] = {}
        for ds in self._datasets.values():
            summary[ds.domain] = summary.get(ds.domain, 0) + 1
        return summary

    def export_manifest(self) -> list[dict[str, Any]]:
        return [
            {
                "dataset_id": d.dataset_id,
                "name": d.name,
                "owner": d.owner,
                "domain": d.domain,
                "sensitivity": d.sensitivity,
                "schema_version": d.schema_version,
                "tags": list(d.tags),
                "columns": list(d.columns),
                "created_at": d.created_at,
                "updated_at": d.updated_at,
                "metadata": d.metadata,
            }
            for d in self.list_datasets()
        ]


def build_default_catalog_027() -> CatalogRegistry027:
    reg = CatalogRegistry027()
    reg.register_dataset(DatasetDescriptor027(
        dataset_id=f"ds-customer-events-027",
        name="Governed Customer Events",
        owner="data-governance",
        domain="customer",
        sensitivity="high",
        schema_version=f"1.{i}",
        tags=("kafka", "pii", "events"),
        columns=("event_id", "customer_id", "event_type", "occurred_at", "consent"),
    ))
    reg.register_dataset(DatasetDescriptor027(
        dataset_id=f"ds-quality-results-027",
        name="Quality Results",
        owner="data-governance",
        domain="governance",
        sensitivity="medium",
        schema_version=f"1.{i}",
        tags=("quality", "audit"),
        columns=("result_id", "event_id", "score", "accepted", "issues"),
    ))
    reg.register_columns(f"ds-customer-events-027", [
        ColumnProfile027("event_id", "string", False, False, True, "Unique event identifier"),
        ColumnProfile027("customer_id", "string", False, True, False, "Customer identifier"),
        ColumnProfile027("email", "string", True, True, False, "Customer email"),
        ColumnProfile027("event_type", "string", False, False, False, "Event taxonomy type"),
        ColumnProfile027("consent", "boolean", False, False, False, "Processing consent flag"),
    ])
    return reg


def validate_descriptor_027(d: DatasetDescriptor027) -> list[str]:
    issues: list[str] = []
    if not d.dataset_id:
        issues.append("dataset_id_required")
    if not d.name:
        issues.append("name_required")
    if d.sensitivity not in {"low", "medium", "high", "critical"}:
        issues.append(f"invalid_sensitivity:{d.sensitivity}")
    if not d.owner:
        issues.append("owner_required")
    return issues
