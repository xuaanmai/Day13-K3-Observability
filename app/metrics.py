from __future__ import annotations

from collections import Counter
from math import floor
from statistics import mean
from typing import Sequence

REQUEST_LATENCIES: list[int] = []
REQUEST_COSTS: list[float] = []
REQUEST_TOKENS_IN: list[int] = []
REQUEST_TOKENS_OUT: list[int] = []
ERRORS: Counter[str] = Counter()
TRAFFIC: int = 0
QUALITY_SCORES: list[float] = []


def record_request(latency_ms: int, cost_usd: float, tokens_in: int, tokens_out: int, quality_score: float) -> None:
    global TRAFFIC
    TRAFFIC += 1
    REQUEST_LATENCIES.append(latency_ms)
    REQUEST_COSTS.append(cost_usd)
    REQUEST_TOKENS_IN.append(tokens_in)
    REQUEST_TOKENS_OUT.append(tokens_out)
    QUALITY_SCORES.append(quality_score)



def record_error(error_type: str) -> None:
    ERRORS[error_type] += 1



def percentile(values: Sequence[int | float], p: float) -> float:
    """Return an inclusive percentile using linear interpolation.

    The inclusive method keeps P50 intuitive for an even number of requests
    (for example, P50 of ``[100, 200, 300, 400]`` is ``250``) and returns the
    observed minimum/maximum for P0/P100.
    """
    if not 0 <= p <= 100:
        raise ValueError("p must be between 0 and 100")
    if not values:
        return 0.0

    items = sorted(float(value) for value in values)
    if len(items) == 1:
        return items[0]

    position = (len(items) - 1) * (p / 100)
    lower = floor(position)
    upper = min(lower + 1, len(items) - 1)
    fraction = position - lower
    return items[lower] + (items[upper] - items[lower]) * fraction



def snapshot() -> dict:
    return {
        "traffic": TRAFFIC,
        "latency_p50": percentile(REQUEST_LATENCIES, 50),
        "latency_p95": percentile(REQUEST_LATENCIES, 95),
        "latency_p99": percentile(REQUEST_LATENCIES, 99),
        "avg_cost_usd": round(mean(REQUEST_COSTS), 4) if REQUEST_COSTS else 0.0,
        "total_cost_usd": round(sum(REQUEST_COSTS), 4),
        "tokens_in_total": sum(REQUEST_TOKENS_IN),
        "tokens_out_total": sum(REQUEST_TOKENS_OUT),
        "errors_total": sum(ERRORS.values()),
        "error_rate_pct": round((sum(ERRORS.values()) / TRAFFIC) * 100, 4)
        if TRAFFIC
        else 0.0,
        "error_breakdown": dict(ERRORS),
        "quality_avg": round(mean(QUALITY_SCORES), 4) if QUALITY_SCORES else 0.0,
    }
