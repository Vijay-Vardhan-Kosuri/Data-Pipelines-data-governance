"""
Data lineage tracking module 021.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Mapping, Optional, Sequence


@dataclass(frozen=True)
class LineageEdge021:
    source_id: str
    target_id: str
    relation: str
    system: str
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    metadata: Mapping[str, Any] = field(default_factory=dict)


@dataclass
class LineageGraph021:
    nodes: dict[str, dict[str, Any]] = field(default_factory=dict)
    edges: list[LineageEdge021] = field(default_factory=list)

    def add_node(self, node_id: str, **attrs: Any) -> None:
        self.nodes[node_id] = {"id": node_id, **attrs}

    def add_edge(self, source_id: str, target_id: str, relation: str, system: str, **meta: Any) -> None:
        if source_id not in self.nodes:
            self.add_node(source_id)
        if target_id not in self.nodes:
            self.add_node(target_id)
        self.edges.append(LineageEdge021(source_id, target_id, relation, system, metadata=meta))

    def upstream(self, node_id: str) -> list[str]:
        return [e.source_id for e in self.edges if e.target_id == node_id]

    def downstream(self, node_id: str) -> list[str]:
        return [e.target_id for e in self.edges if e.source_id == node_id]

    def path_exists(self, source_id: str, target_id: str) -> bool:
        seen = set()
        stack = [source_id]
        while stack:
            current = stack.pop()
            if current == target_id:
                return True
            if current in seen:
                continue
            seen.add(current)
            stack.extend(self.downstream(current))
        return False

    def to_dict(self) -> dict[str, Any]:
        return {
            "nodes": list(self.nodes.values()),
            "edges": [
                {
                    "source_id": e.source_id,
                    "target_id": e.target_id,
                    "relation": e.relation,
                    "system": e.system,
                    "created_at": e.created_at,
                    "metadata": dict(e.metadata),
                }
                for e in self.edges
            ],
        }


def record_ingestion_lineage_021(
    graph: LineageGraph021,
    event_id: str,
    topic: str,
    job_name: str,
) -> LineageGraph021:
    graph.add_node(f"topic:{topic}", type="kafka_topic")
    graph.add_node(f"event:{event_id}", type="event")
    graph.add_node(f"job:{job_name}", type="spark_job")
    graph.add_edge(f"topic:{topic}", f"event:{event_id}", "produces", "kafka")
    graph.add_edge(f"event:{event_id}", f"job:{job_name}", "processed_by", "spark")
    return graph
