from __future__ import annotations


def calculate_invoice(events: list[dict], per_submission_usd: float = 18.0) -> dict:
    submitted = sum(1 for e in events if e.get("type") == "submission_created")
    approved = sum(1 for e in events if e.get("type") == "approval_received")
    total = submitted * per_submission_usd
    return {
        "submitted_count": submitted,
        "approved_count": approved,
        "amount_usd": round(total, 2),
    }
