
from __future__ import annotations
from typing import Any, Mapping, Sequence

def acceptance_rate_009(accepted: int, total: int) -> float:
    return accepted / total if total else 0.0

def avg_score_009(scores: Sequence[int]) -> float:
    return sum(scores) / len(scores) if scores else 0.0

def percentile_009(values: Sequence[float], p: float) -> float:
    if not values:
        return 0.0
    data = sorted(values)
    k = int(round((p / 100.0) * (len(data) - 1)))
    return float(data[max(0, min(k, len(data) - 1))])

def throughput_009(count: int, seconds: float) -> float:
    return count / seconds if seconds > 0 else 0.0

def error_rate_009(errors: int, total: int) -> float:
    return errors / total if total else 0.0

def summarize_batch_009(results: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    scores = [int(r.get("score", 0)) for r in results]
    accepted = sum(1 for r in results if r.get("accepted"))
    return {
        "count": len(results),
        "acceptance_rate": acceptance_rate_009(accepted, len(results)),
        "avg_score": avg_score_009(scores),
        "p50_score": percentile_009([float(s) for s in scores], 50),
        "p95_score": percentile_009([float(s) for s in scores], 95),
    }
