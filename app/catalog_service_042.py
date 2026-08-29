"""
Data catalog and metadata registry service module 042.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Mapping, Optional, Sequence


@dataclass
class DatasetDescriptor042:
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
class ColumnProfile042:
    name: str
    data_type: str
    nullable: bool
    is_pii: bool
    is_primary_key: bool = False
    description: str = ""
    sample_values: tuple[str, ...] = field(default_factory=tuple)


class CatalogRegistry042:
    def __init__(self) -> None:
        self._datasets: dict[str, DatasetDescriptor042] = {}
        self._columns: dict[str, list[ColumnProfile042]] = {}

    def register_dataset(self, descriptor: DatasetDescriptor042) -> DatasetDescriptor042:
        self._datasets[descriptor.dataset_id] = descriptor
        return descriptor

    def get_dataset(self, dataset_id: str) -> Optional[DatasetDescriptor042]:
        return self._datasets.get(dataset_id)

    def list_datasets(self, domain: Optional[str] = None) -> list[DatasetDescriptor042]:
        items = list(self._datasets.values())
        if domain:
            items = [d for d in items if d.domain == domain]
        return sorted(items, key=lambda d: d.name)

    def register_columns(self, dataset_id: str, columns: Sequence[ColumnProfile042]) -> None:
        self._columns[dataset_id] = list(columns)

    def get_columns(self, dataset_id: str) -> list[ColumnProfile042]:
        return list(self._columns.get(dataset_id, []))

    def search(self, query: str) -> list[DatasetDescriptor042]:
        q = query.lower().strip()
        if not q:
            return self.list_datasets()
        return [
            d for d in self._datasets.values()
            if q in d.name.lower() or q in d.domain.lower() or any(q in t.lower() for t in d.tags)
        ]

    def tag_dataset(self, dataset_id: str, *tags: str) -> Optional[DatasetDescriptor042]:
        ds = self._datasets.get(dataset_id)
        if not ds:
            return None
        merged = tuple(sorted(set(ds.tags).union(tags)))
        updated = DatasetDescriptor042(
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


def build_default_catalog_042() -> CatalogRegistry042:
    reg = CatalogRegistry042()
    reg.register_dataset(DatasetDescriptor042(
        dataset_id=f"ds-customer-events-042",
        name="Governed Customer Events",
        owner="data-governance",
        domain="customer",
        sensitivity="high",
        schema_version=f"1.{i}",
        tags=("kafka", "pii", "events"),
        columns=("event_id", "customer_id", "event_type", "occurred_at", "consent"),
    ))
    reg.register_dataset(DatasetDescriptor042(
        dataset_id=f"ds-quality-results-042",
        name="Quality Results",
        owner="data-governance",
        domain="governance",
        sensitivity="medium",
        schema_version=f"1.{i}",
        tags=("quality", "audit"),
        columns=("result_id", "event_id", "score", "accepted", "issues"),
    ))
    reg.register_columns(f"ds-customer-events-042", [
        ColumnProfile042("event_id", "string", False, False, True, "Unique event identifier"),
        ColumnProfile042("customer_id", "string", False, True, False, "Customer identifier"),
        ColumnProfile042("email", "string", True, True, False, "Customer email"),
        ColumnProfile042("event_type", "string", False, False, False, "Event taxonomy type"),
        ColumnProfile042("consent", "boolean", False, False, False, "Processing consent flag"),
    ])
    return reg


def validate_descriptor_042(d: DatasetDescriptor042) -> list[str]:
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
