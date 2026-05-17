from __future__ import annotations


def compute_slo(total_requests: int, failed_requests: int) -> dict:
    if total_requests <= 0:
        return {"availability": 0.0, "target": 99.9, "met": False}
    availability = (total_requests - failed_requests) / total_requests * 100
    return {"availability": round(availability, 3), "target": 99.9, "met": availability >= 99.9}
