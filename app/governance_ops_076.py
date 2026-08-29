
from __future__ import annotations
import hashlib, json, re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Iterable, Mapping, Optional, Sequence

PII = frozenset({"email","phone","first_name","last_name","ip_address","ssn"})
REQUIRED = frozenset({"event_id","event_type","occurred_at","customer_id","consent"})

@dataclass(frozen=True)
class QualityResult076:
    accepted: bool
    score: int
    issues: tuple[str, ...] = field(default_factory=tuple)
    classifications: tuple[str, ...] = field(default_factory=tuple)

def tokenize_076(value: str, salt: str = "gf-76") -> str:
    return hashlib.sha256(f"{salt}:{value}".encode()).hexdigest()

def classify_076(record: Mapping[str, Any]) -> tuple[str, ...]:
    labels = {"internal"}
    if PII.intersection(record): labels.add("pii")
    if str(record.get("event_type","")).startswith("payment."): labels.add("financial")
    if record.get("consent") is True: labels.add("consented")
    else: labels.add("restricted")
    return tuple(sorted(labels))

def validate_076(record: Mapping[str, Any]) -> QualityResult076:
    issues = []
    missing = REQUIRED.difference(record)
    if missing: issues.append("missing:" + ",".join(sorted(missing)))
    if record.get("consent") is not True: issues.append("consent_not_granted")
    score = max(0, 100 - len(issues)*15)
    return QualityResult076(score>=70 and "consent_not_granted" not in issues, score, tuple(issues), classify_076(record))

def redact_076(record: Mapping[str, Any]) -> dict[str, Any]:
    out = dict(record)
    for f in PII:
        if f in out and isinstance(out[f], str): out[f] = tokenize_076(out[f])
    return out

def batch_validate_076(records: Iterable[Mapping[str, Any]]):
    return [validate_076(r) for r in records]

def acceptance_rate_076(results: Sequence[QualityResult076]) -> float:
    return sum(1 for r in results if r.accepted)/len(results) if results else 0.0
